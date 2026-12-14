import os
import sys
import tempfile
import io

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app


@pytest.fixture()
def client():
    database = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    database.close()

    app = create_app({
        "TESTING": True,
        "DATABASE_PATH": database.name,
    })
    app.config["ALLOWED_ORIGIN"] = "http://localhost:5173"

    with app.test_client() as test_client:
        yield test_client

    os.unlink(database.name)


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_missing_endpoint(client):
    response = client.get("/api/does-not-exist")

    assert response.status_code == 404
    assert "error" in response.get_json()


def test_url_scan_requires_url(client):
    response = client.post("/api/scan/url", json={})

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_url_scan_works_with_rules_only(client):
    response = client.post("/api/scan/url", json={"url": "http://192.0.2.1/login"})

    assert response.status_code == 200
    body = response.get_json()
    assert body["prediction"] in {"Low Risk", "Suspicious", "High Risk"}
    assert 0 <= body["risk_score"] <= 100
    assert isinstance(body["indicators"], list)


def test_qr_scan_requires_file(client):
    response = client.post("/api/scan/qr")

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_qr_scan_rejects_invalid_extension(client):
    response = client.post(
        "/api/scan/qr",
        data={"file": (io.BytesIO(b"not an image"), "test.txt")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    assert "PNG" in response.get_json()["error"]


def test_qr_scan_rejects_invalid_image(client):
    response = client.post(
        "/api/scan/qr",
        data={"file": (io.BytesIO(b"not an image"), "test.png")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 400
    assert "valid image" in response.get_json()["error"]


def test_email_scan_works_with_rules_only(client):
    response = client.post("/api/scan/email", json={
        "sender": "security@example.invalid",
        "subject": "Urgent account verification",
        "content": "Enter your password at http://example.invalid",
    })

    assert response.status_code == 200
    body = response.get_json()
    assert body["sender_identity_verified"] is False
    assert 0 <= body["risk_score"] <= 100
    assert body["model_status"] == "rules_only"


def test_email_scan_requires_text(client):
    response = client.post("/api/scan/email", json={"sender": "", "subject": "", "content": ""})

    assert response.status_code == 400


def test_sms_scan_works_with_rules_only(client):
    response = client.post("/api/scan/sms", json={
        "message": "Congratulations, verify OTP and pay the fee to claim your prize.",
    })

    assert response.status_code == 200
    body = response.get_json()
    assert body["model_status"] == "rules_only"
    assert 0 <= body["risk_score"] <= 100


def register_user(client, email="student@example.com"):
    return client.post("/api/auth/register", json={
        "name": "Test Student",
        "email": email,
        "password": "Password123!",
    })


def test_registration_login_and_private_dashboard(client):
    registration = register_user(client)
    assert registration.status_code == 201

    scan = client.post("/api/scan/url", json={"url": "http://192.0.2.1/login"})
    assert scan.status_code == 200

    dashboard = client.get("/api/dashboard")
    assert dashboard.status_code == 200
    assert dashboard.get_json()["total_scans"] == 1
    assert dashboard.get_json()["url_scans"] == 1

    client.post("/api/auth/logout")
    assert client.get("/api/dashboard").status_code == 401

    login = client.post("/api/auth/login", json={
        "email": "student@example.com",
        "password": "Password123!",
    })
    assert login.status_code == 200
    assert client.get("/api/history").status_code == 200


def test_scan_history_is_scoped_to_current_user(client):
    register_user(client, "first@example.com")
    client.post("/api/scan/sms", json={"message": "Pay the fee to claim a prize"})

    client.post("/api/auth/logout")
    register_user(client, "second@example.com")

    history = client.get("/api/history")
    assert history.status_code == 200
    assert history.get_json() == []


def test_history_csv_and_delete(client):
    register_user(client)
    client.post("/api/scan/url", json={"url": "https://example.com"})
    history = client.get("/api/history")
    scan_id = history.get_json()[0]["id"]

    csv_response = client.get("/api/history/csv")
    assert csv_response.status_code == 200
    assert csv_response.mimetype == "text/csv"
    assert b"Scan ID" in csv_response.data

    delete_response = client.delete(f"/api/history/{scan_id}")
    assert delete_response.status_code == 200
    assert client.get("/api/history").get_json() == []


def test_weak_password_is_rejected(client):
    response = client.post("/api/auth/register", json={
        "name": "Test Student",
        "email": "weak@example.com",
        "password": "short",
    })

    assert response.status_code == 400
    assert "8 characters" in response.get_json()["error"]


def test_duplicate_registration_is_rejected(client):
    register_user(client, "duplicate@example.com")
    client.post("/api/auth/logout")
    response = register_user(client, "duplicate@example.com")

    assert response.status_code == 409


def test_sql_like_login_input_does_not_bypass_authentication(client):
    response = client.post("/api/auth/login", json={
        "email": "' OR 1=1 --",
        "password": "anything",
    })

    assert response.status_code in {400, 401}

