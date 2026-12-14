import argparse
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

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


def normalize_label(value):
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"phishing", "malicious", "bad", "1", "true", "yes"}:
            return 1
        if lowered in {"legitimate", "benign", "good", "0", "false", "no"}:
            return 0
    if value in (0, 1, "0", "1"):
        return int(value)
    raise ValueError("Labels must be 0/1 or use legitimate/benign vs phishing/malicious")


def load_dataset(csv_path):
    frame = pd.read_csv(csv_path)
    required = {"url", "label"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError("Missing required CSV columns: " + ", ".join(sorted(missing)))

    frame = frame.dropna(subset=["url", "label"]).drop_duplicates(subset=["url"])
    frame["url"] = frame["url"].astype(str).str.strip()
    frame["label"] = frame["label"].apply(normalize_label)
    frame = frame[frame["url"] != ""]
    return frame


def train(dataset_path, output_path):
    frame = load_dataset(dataset_path)
    if frame["label"].nunique() < 2:
        raise ValueError("The dataset must contain both legitimate and phishing records")

    rows = [extract_url_features(url) for url in frame["url"]]
    features = pd.DataFrame(rows, columns=FEATURE_NAMES)
    labels = frame["label"].astype(int)

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=0.20,
        random_state=42,
        stratify=labels,
    )

    model = RandomForestClassifier(
        n_estimators=300,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)

    metrics = {
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions, zero_division=0),
        "f1": f1_score(y_test, predictions, zero_division=0),
        "confusion_matrix": confusion_matrix(y_test, predictions).tolist(),
        "training_records": len(y_train),
        "testing_records": len(y_test),
    }

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "feature_names": FEATURE_NAMES, "metrics": metrics}, output)

    return metrics


def main():
    parser = argparse.ArgumentParser(description="Train the PhishGuard URL Random Forest model")
    parser.add_argument("--dataset", required=True, help="CSV containing url,label columns")
    parser.add_argument("--output", default="backend/models/url_rf.joblib")
    arguments = parser.parse_args()

    try:
        metrics = train(arguments.dataset, arguments.output)
    except (FileNotFoundError, pd.errors.EmptyDataError, ValueError) as error:
        parser.error(str(error))

    print("URL Random Forest training complete")
    for name, value in metrics.items():
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
