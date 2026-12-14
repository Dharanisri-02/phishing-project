import ipaddress
import re
from urllib.parse import urlparse


SUSPICIOUS_KEYWORDS = (
    "login", "verify", "secure", "account", "update", "bank",
    "confirm", "password", "signin", "free", "bonus", "reward",
)

SHORTENER_DOMAINS = (
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd",
    "buff.ly", "cutt.ly", "ow.ly",
)

MISLEADING_TERMS = (
    "paypal", "microsoft", "google", "apple", "amazon",
    "facebook", "instagram", "netflix", "bank",
)


def extract_url_features(raw_url):
    value = raw_url.strip()
    if "://" not in value:
        value = "http://" + value

    parsed = urlparse(value)
    hostname = parsed.hostname or ""
    path = parsed.path or ""

    try:
        ipaddress.ip_address(hostname)
        has_ip = 1
    except ValueError:
        has_ip = 0

    lowered = value.lower()
    dot_count = hostname.count(".")
    suspicious_keyword_count = sum(keyword in lowered for keyword in SUSPICIOUS_KEYWORDS)
    unusual_characters = sum(value.count(char) for char in ("@", "-", "_", "%"))
    misleading_count = sum(
        term in hostname and not hostname == term + ".com"
        for term in MISLEADING_TERMS
    )

    return {
        "url_length": len(value),
        "dot_count": dot_count,
        "subdomain_count": max(dot_count - 1, 0),
        "has_ip_address": has_ip,
        "suspicious_keyword_count": suspicious_keyword_count,
        "has_https": int(parsed.scheme.lower() == "https"),
        "unusual_character_count": unusual_characters,
        "misleading_domain_count": misleading_count,
        "is_shortened": int(hostname in SHORTENER_DOMAINS),
        "path_length": len(path),
        "digit_count": sum(character.isdigit() for character in value),
        "special_character_count": sum(
            1 for character in value if not character.isalnum() and character not in "/:"
        ),
    }
