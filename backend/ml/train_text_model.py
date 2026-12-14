import argparse
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


def normalize_label(value):
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"phishing", "spam", "malicious", "bad", "1", "true", "yes"}:
            return 1
        if lowered in {"legitimate", "ham", "benign", "good", "0", "false", "no"}:
            return 0
    if value in (0, 1, "0", "1"):
        return int(value)
    raise ValueError("Labels must be 0/1 or legitimate/ham/benign vs phishing/spam/malicious")


def train(dataset_path, output_path):
    frame = pd.read_csv(dataset_path)
    required = {"text", "label"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError("Missing required CSV columns: " + ", ".join(sorted(missing)))

    frame = frame.dropna(subset=["text", "label"]).drop_duplicates(subset=["text"])
    frame["text"] = frame["text"].astype(str).str.strip()
    frame["label"] = frame["label"].apply(normalize_label)
    frame = frame[frame["text"] != ""]
    if frame["label"].nunique() < 2:
        raise ValueError("The dataset must contain both safe and phishing/spam records")

    x_train, x_test, y_train, y_test = train_test_split(
        frame["text"],
        frame["label"].astype(int),
        test_size=0.20,
        random_state=42,
        stratify=frame["label"],
    )

    model = Pipeline([
        ("tfidf", TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)),
        ("classifier", MultinomialNB()),
    ])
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
    joblib.dump({"model": model, "metrics": metrics}, output)
    return metrics


def main():
    parser = argparse.ArgumentParser(description="Train a TF-IDF/Naive Bayes text classifier")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--channel", choices=("email", "sms"), required=True)
    arguments = parser.parse_args()

    try:
        metrics = train(arguments.dataset, arguments.output)
    except (FileNotFoundError, pd.errors.EmptyDataError, ValueError) as error:
        parser.error(str(error))

    print(f"{arguments.channel.upper()} TF-IDF/Naive Bayes training complete")
    for name, value in metrics.items():
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
