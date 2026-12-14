from pathlib import Path
from urllib.parse import urlparse

import cv2
import numpy as np
import csv
import io
import json
import re
import sqlite3

from flask import Blueprint, Response, current_app, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from services.url_service import analyze_url
from services.text_service import analyze_email, analyze_sms
from database import get_connection


api_bp = Blueprint("api", __name__, url_prefix="/api")


def current_user_id():
    return session.get("user_id")


def save_scan(scan_type, result):
    user_id = current_user_id()
    if not user_id:
        return

    with get_connection(current_app.config["DATABASE_PATH"]) as connection:
        connection.execute(
            """
            INSERT INTO scans (
                user_id, scan_type, masked_input, prediction,
                risk_score, indicators
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                scan_type,
                result.get("mask") or result.get("masked_input") or result.get("extracted_content") or "Submitted text",
                result.get("prediction", "Unknown"),
                int(result.get("risk_score", 0)),
                json.dumps(result.get("indicators", [])),
            ),
        )


def validate_email(email):
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email or "") is not None


@api_bp.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "PhishGuard AI API",
        "message": "PhishGuard API is ready",
    })


@api_bp.post("/scan/url")
def scan_url():
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "A JSON request body is required"}), 400

    url = payload.get("url")
    if not isinstance(url, str) or not url.strip():
        return jsonify({"error": "URL is required"}), 400

    try:
        result = analyze_url(url)
        save_scan("URL", result)
        return jsonify(result)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@api_bp.post("/scan/qr")
def scan_qr():
    upload = request.files.get("file")
    if upload is None or not upload.filename:
        return jsonify({"error": "A QR code image is required"}), 400

    extension = Path(upload.filename).suffix.lower()
    if extension not in {".png", ".jpg", ".jpeg"}:
        return jsonify({"error": "Only PNG, JPG and JPEG images are allowed"}), 400

    try:
        image_bytes = np.frombuffer(upload.read(), dtype=np.uint8)
        image = cv2.imdecode(image_bytes, cv2.IMREAD_COLOR)
        if image is None:
            return jsonify({"error": "The uploaded file is not a valid image"}), 400

        detector = cv2.QRCodeDetector()
        extracted, _points, _binary = detector.detectAndDecode(image)
        extracted = extracted.strip()
        if not extracted:
            return jsonify({
                "error": "No readable QR code was found in the image",
            }), 422

        candidate = extracted if "://" in extracted else "http://" + extracted
        parsed = urlparse(candidate)
        looks_like_url = bool(parsed.hostname)
        if not looks_like_url:
            result = {
                "extracted_content": extracted,
                "prediction": "Non-URL Content",
                "risk_category": "Informational",
                "risk_score": 0,
                "indicators": ["The QR code does not encode a web URL"],
                "recommendations": [
                    "Treat text, addresses and payment details carefully.",
                    "Do not assume QR content is trustworthy.",
                ],
                "model_status": "not_applicable",
            }
            save_scan("QR", result)
            return jsonify(result)

        result = analyze_url(extracted)
        result["extracted_content"] = extracted
        save_scan("QR", result)
        return jsonify(result)
    except (cv2.error, ValueError) as error:
        return jsonify({"error": "Unable to decode the uploaded QR code"}), 400


@api_bp.post("/scan/email")
def scan_email():
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "A JSON request body is required"}), 400

    sender = payload.get("sender", "")
    subject = payload.get("subject", "")
    content = payload.get("content", "")
    if not isinstance(subject, str) or not isinstance(content, str):
        return jsonify({"error": "Subject and content must be text"}), 400
    if not subject.strip() and not content.strip():
        return jsonify({"error": "Subject or email content is required"}), 400

    result = analyze_email(sender, subject, content)
    save_scan("Email", result)
    return jsonify(result)


@api_bp.post("/scan/sms")
def scan_sms():
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "A JSON request body is required"}), 400

    message = payload.get("message", "")
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "SMS message text is required"}), 400

    result = analyze_sms(message)
    save_scan("SMS", result)
    return jsonify(result)


@api_bp.post("/auth/register")
def register():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))

    if len(name) < 2:
        return jsonify({"error": "Name must contain at least 2 characters"}), 400
    if not validate_email(email):
        return jsonify({"error": "Enter a valid email address"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must contain at least 8 characters"}), 400

    try:
        with get_connection(current_app.config["DATABASE_PATH"]) as connection:
            cursor = connection.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(password)),
            )
            user_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        return jsonify({"error": "An account with this email already exists"}), 409

    session.clear()
    session["user_id"] = user_id
    session["email"] = email
    session["name"] = name
    return jsonify({"id": user_id, "name": name, "email": email}), 201


@api_bp.post("/auth/login")
def login():
    payload = request.get_json(silent=True) or {}
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    with get_connection(current_app.config["DATABASE_PATH"]) as connection:
        user = connection.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()

    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password"}), 401

    session.clear()
    session["user_id"] = user["id"]
    session["email"] = user["email"]
    session["name"] = user["name"]
    return jsonify({"id": user["id"], "name": user["name"], "email": user["email"]})


@api_bp.post("/auth/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})


@api_bp.get("/auth/me")
def me():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401
    return jsonify({
        "id": user_id,
        "name": session.get("name"),
        "email": session.get("email"),
    })


def require_user():
    user_id = current_user_id()
    if not user_id:
        return None
    return user_id


@api_bp.get("/dashboard")
def dashboard():
    user_id = require_user()
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401

    with get_connection(current_app.config["DATABASE_PATH"]) as connection:
        rows = connection.execute(
            "SELECT scan_type, prediction, risk_score, created_at FROM scans WHERE user_id = ?",
            (user_id,),
        ).fetchall()

    total = len(rows)
    return jsonify({
        "total_scans": total,
        "low_risk": sum(row["prediction"] == "Low Risk" for row in rows),
        "suspicious": sum(row["prediction"] == "Suspicious" for row in rows),
        "high_risk": sum(row["prediction"] == "High Risk" for row in rows),
        "url_scans": sum(row["scan_type"] == "URL" for row in rows),
        "email_scans": sum(row["scan_type"] == "Email" for row in rows),
        "sms_scans": sum(row["scan_type"] == "SMS" for row in rows),
        "qr_scans": sum(row["scan_type"] == "QR" for row in rows),
        "recent": [
            {
                "scan_type": row["scan_type"],
                "prediction": row["prediction"],
                "risk_score": row["risk_score"],
                "created_at": row["created_at"],
            }
            for row in sorted(rows, key=lambda item: item["created_at"], reverse=True)[:8]
        ],
        "activity": [
            {"date": date, "count": count}
            for date, count in sorted(
                {
                    row["created_at"][:10]: sum(
                        item["created_at"][:10] == row["created_at"][:10]
                        for item in rows
                    )
                    for row in rows
                }.items()
            )
        ],
    })


@api_bp.get("/history")
def history():
    user_id = require_user()
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401

    search = request.args.get("search", "").strip()
    scan_type = request.args.get("type", "").strip()
    risk = request.args.get("risk", "").strip()
    sort = request.args.get("sort", "newest")

    conditions = ["user_id = ?"]
    parameters = [user_id]
    if search:
        conditions.append("(masked_input LIKE ? OR prediction LIKE ? OR indicators LIKE ?)")
        pattern = f"%{search}%"
        parameters.extend([pattern, pattern, pattern])
    if scan_type:
        conditions.append("scan_type = ?")
        parameters.append(scan_type)
    if risk:
        conditions.append("prediction = ?")
        parameters.append(risk)

    order_by = "created_at DESC"
    if sort == "oldest":
        order_by = "created_at ASC"
    elif sort == "risk-high":
        order_by = "risk_score DESC"
    elif sort == "risk-low":
        order_by = "risk_score ASC"

    query = f"""
        SELECT id, scan_type, masked_input, prediction, risk_score, indicators, created_at
        FROM scans
        WHERE {' AND '.join(conditions)}
        ORDER BY {order_by}
    """
    with get_connection(current_app.config["DATABASE_PATH"]) as connection:
        rows = connection.execute(query, parameters).fetchall()

    return jsonify([
        {
            "id": row["id"],
            "scan_type": row["scan_type"],
            "masked_input": row["masked_input"],
            "prediction": row["prediction"],
            "risk_score": row["risk_score"],
            "indicators": json.loads(row["indicators"]) if row["indicators"] else [],
            "created_at": row["created_at"],
        }
        for row in rows
    ])


@api_bp.delete("/history/<int:scan_id>")
def delete_history(scan_id):
    user_id = require_user()
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401

    with get_connection(current_app.config["DATABASE_PATH"]) as connection:
        cursor = connection.execute(
            "DELETE FROM scans WHERE id = ? AND user_id = ?",
            (scan_id, user_id),
        )
    if cursor.rowcount == 0:
        return jsonify({"error": "Scan record not found"}), 404
    return jsonify({"message": "Scan deleted"})


@api_bp.get("/history/csv")
def history_csv():
    user_id = require_user()
    if not user_id:
        return jsonify({"error": "Authentication required"}), 401

    with get_connection(current_app.config["DATABASE_PATH"]) as connection:
        rows = connection.execute(
            """
            SELECT id, scan_type, masked_input, prediction, risk_score, indicators, created_at
            FROM scans
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,),
        ).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Scan ID", "Scan Type", "Masked Input", "Prediction", "Risk Score", "Indicators", "Date and Time"])
    for row in rows:
        writer.writerow([
            row["id"],
            row["scan_type"],
            row["masked_input"],
            row["prediction"],
            row["risk_score"],
            row["indicators"],
            row["created_at"],
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=phishguard_scan_history.csv"},
    )

