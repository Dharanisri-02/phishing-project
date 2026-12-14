# URL Dataset Instructions

The project does not include or fabricate a URL dataset.

## Source

Use a publicly available, labelled phishing URL dataset such as:

- Kaggle: `Phishing Websites Data` / `Phishing Websites Dataset` (search for `Phishing_Websites_Data.csv`)
- Kaggle: `Malicious URLs dataset` (URL and type labels)
- PhishTank: <https://phishtank.org/>

Only use a dataset whose licence and terms permit your use.

## Required CSV format

```csv
url,label
http://example.com/,legitimate
http://suspicious-example.invalid/login,phishing
```

Use exactly the `url` and `label` columns. `url` must contain a complete or bare domain or URL. Labels may be `0/1`, `legitimate/benign`, or `phishing/malicious`.

## Training

```powershell
py -3.9 backend\ml\train_url_model.py --dataset backend\datasets\url_dataset.csv --output backend\models\url_rf.joblib
```

The script removes missing and duplicate URLs, separates 80% for training and 20% for testing, and reports accuracy, precision, recall, F1-score and the confusion matrix.
