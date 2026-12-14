import os
from pathlib import Path

import joblib


EMAIL_MODEL_PATH = Path(os.getenv("EMAIL_MODEL_PATH", "backend/models/email_nb.joblib"))
SMS_MODEL_PATH = Path(os.getenv("SMS_MODEL_PATH", "backend/models/sms_nb.joblib"))


def risk_category(score):
    if score <= 30:
        return "Low Risk"
    if score <= 69:
        return "Suspicious"
    return "High Risk"


def recommendations(level):
    if level == "Low Risk":
        return [
            "Do not treat low risk as a guarantee of safety.",
            "Verify unexpected requests through a trusted channel.",
        ]
    if level == "Suspicious":
        return [
            "Do not share passwords, banking details or verification codes.",
            "Check the sender or organization independently.",
            "Report and delete the suspicious message if appropriate.",
        ]
    return [
        "Do not respond, click links or download attachments.",
        "Report the message through the relevant platform.",
        "If you shared information, change passwords from a trusted device.",
    ]


def predict_model(model_path, text):
    if not model_path.exists():
        return None, "rules_only"

    try:
        saved = joblib.load(model_path)
        model = saved["model"] if isinstance(saved, dict) else saved
        probability = model.predict_proba([text])[0]
        phishing_index = list(model.classes_).index(1) if 1 in model.classes_ else -1
        score = probability[phishing_index] if phishing_index >= 0 else probability[-1]
        return round(float(score) * 100), "tfidf_naive_bayes"
    except (OSError, KeyError, ValueError, AttributeError):
        return None, "rules_only"


def combine_score(rule_score, ml_score):
    if ml_score is None:
        return rule_score
    return max(0, min(round((rule_score * 0.35) + (ml_score * 0.65)), 100))


def analyze_email(sender, subject, content):
    text = f"{subject}\n{content}".lower()
    sender_text = str(sender).lower()
    indicators = []
    rule_score = 0

    urgent_terms = ("urgent", "immediately", "act now", "final notice", "account suspended")
    if any(term in text for term in urgent_terms):
        indicators.append("The message uses urgent or threatening language")
        rule_score += 18
    if any(term in text for term in ("password", "bank account", "credit card", "social security", "pin")):
        indicators.append("The message requests sensitive account or banking information")
        rule_score += 26
    if any(term in text for term in ("http://", "https://", "click here", "verify now")):
        indicators.append("The message contains links or requests to follow a link")
        rule_score += 12
    if any(term in text for term in ("free gift", "winner", "prize", "cash reward", "claim now")):
        indicators.append("The message promotes an unsolicited prize or reward")
        rule_score += 18
    if any(term in sender_text for term in ("support", "security", "service")) and any(
        term in text for term in ("paypal", "microsoft", "google", "apple", "amazon", "netflix", "bank")
    ):
        indicators.append("The sender text may imitate a trusted organization")
        rule_score += 16

    ml_score, model_status = predict_model(EMAIL_MODEL_PATH, text)
    score = combine_score(rule_score, ml_score)
    level = risk_category(score)
    return {
        "prediction": level,
        "risk_category": level,
        "risk_score": score,
        "rule_score": rule_score,
        "ml_score": ml_score,
        "model_status": model_status,
        "indicators": indicators,
        "recommendations": recommendations(level),
        "sender_identity_verified": False,
        "masked_input": subject[:80] if subject else "Email content submitted",
    }


def analyze_sms(message):
    text = message.lower()
    indicators = []
    rule_score = 0

    if any(term in text for term in ("bank", "debit card", "credit card", "account blocked")):
        indicators.append("The message claims to describe a banking or account problem")
        rule_score += 20
    if any(term in text for term in ("lottery", "winner", "prize", "reward", "free gift")):
        indicators.append("The message advertises a lottery, prize or reward")
        rule_score += 22
    if any(term in text for term in ("job", "hiring", "work from home", "salary")):
        indicators.append("The message promotes an unsolicited job or income offer")
        rule_score += 10
    if any(term in text for term in ("pay", "payment", "fee", "deposit", "cash on delivery")):
        indicators.append("The message contains a suspicious payment request")
        rule_score += 18
    if any(term in text for term in ("verify", "otp", "one-time password", "activation code")):
        indicators.append("The message requests account or verification information")
        rule_score += 24
    if "http://" in text or "https://" in text or "bit.ly" in text:
        indicators.append("The message contains a suspicious or shortened link")
        rule_score += 12

    ml_score, model_status = predict_model(SMS_MODEL_PATH, text)
    score = combine_score(rule_score, ml_score)
    level = risk_category(score)
    return {
        "prediction": level,
        "risk_category": level,
        "risk_score": score,
        "rule_score": rule_score,
        "ml_score": ml_score,
        "model_status": model_status,
        "indicators": indicators,
        "recommendations": recommendations(level),
        "masked_input": message[:80] + ("..." if len(message) > 80 else ""),
    }
