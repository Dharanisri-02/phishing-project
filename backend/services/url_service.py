import os
from pathlib import Path
from urllib.parse import urlparse

import joblib

from services.url_features import extract_url_features


FEATURE_NAMES = (
    "url_length",
    "dot_count",
    "subdomain_count",
    "has_ip_address",
    "suspicious_keyword_count",
    "has_https",
    "unusual_character_count",
    "misleading_domain_count",
    "is_shortened",
    "path_length",
    "digit_count",
    "special_character_count",
)

MODEL_PATH = Path(os.getenv("URL_MODEL_PATH", "backend/models/url_rf.joblib"))


def validate_url(raw_url):
    value = raw_url.strip()
    if "://" not in value:
        value = "http://" + value

    parsed = urlparse(value)
    if not parsed.hostname:
        raise ValueError("Enter a valid URL or domain name")
    if any(character.isspace() for character in value):
        raise ValueError("URLs must not contain whitespace")
    return value


def calculate_rule_indicators(features, normalized_url):
    indicators = []
    score = 0

    parsed = urlparse(normalized_url)
    hostname = parsed.hostname or ""

    if features["has_ip_address"]:
        indicators.append("The URL uses an IP address instead of a domain name")
        score += 24
    if not features["has_https"]:
        indicators.append("The URL does not use HTTPS")
        score += 12
    if features["dot_count"] >= 4:
        indicators.append("The hostname contains an unusually high number of subdomains")
        score += 15
    if features["suspicious_keyword_count"] >= 2:
        indicators.append("The URL contains several suspicious phishing keywords")
        score += 18
    if features["is_shortened"]:
        indicators.append("The URL uses a known link-shortening domain")
        score += 12
    if features["misleading_domain_count"] >= 1:
        indicators.append("The URL name may imitate a trusted brand")
        score += 20
    if features["unusual_character_count"] >= 4:
        indicators.append("The URL contains an unusual number of symbols")
        score += 10
    if len(normalized_url) > 150:
        indicators.append("The URL is unusually long")
        score += 8
    if hostname and len(hostname) > 40:
        indicators.append("The hostname is unusually long")
        score += 8

    return indicators, min(score, 100)


def risk_category(score):
    if score <= 30:
        return "Low Risk"
    if score <= 69:
        return "Suspicious"
    return "High Risk"


def recommendations(risk_level):
    if risk_level == "Low Risk":
        return [
            "Do not treat low risk as a guarantee of safety.",
            "Verify the sender and domain before entering sensitive information.",
        ]
    if risk_level == "Suspicious":
        return [
            "Do not enter passwords or banking information.",
            "Open the site only after independently verifying the organization.",
            "Report the link if it arrived unexpectedly.",
        ]
    return [
        "Do not open or enter information on this URL.",
        "Delete or report the message containing the link.",
        "If information was submitted, change passwords from a trusted device.",
    ]


def analyze_url(raw_url):
    normalized_url = validate_url(raw_url)
    features = extract_url_features(normalized_url)
    rule_indicators, rule_score = calculate_rule_indicators(features, normalized_url)

    model_status = "rules_only"
    ml_score = None

    if MODEL_PATH.exists():
        try:
            saved = joblib.load(MODEL_PATH)
            model = saved["model"] if isinstance(saved, dict) else saved
            model_features = saved.get("feature_names", FEATURE_NAMES) if isinstance(saved, dict) else FEATURE_NAMES
            vector = [[features[name] for name in model_features]]
            probabilities = model.predict_proba(vector)[0]
            phishing_index = list(model.classes_).index(1) if 1 in model.classes_ else -1
            ml_probability = probabilities[phishing_index] if phishing_index >= 0 else probabilities[-1]
            ml_score = round(float(ml_probability) * 100)
            combined_score = round((rule_score * 0.35) + (ml_score * 0.65))
            model_status = "random_forest"
        except (OSError, KeyError, ValueError, AttributeError):
            combined_score = rule_score
    else:
        combined_score = rule_score

    score = max(0, min(combined_score, 100))
    level = risk_category(score)

    return {
        "prediction": level,
        "risk_score": score,
        "risk_category": level,
        "indicators": rule_indicators,
        "recommendations": recommendations(level),
        "model_status": model_status,
        "rule_score": rule_score,
        "ml_score": ml_score,
        "mask": normalized_url,
    }
