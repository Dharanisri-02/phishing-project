# Email and SMS Dataset Instructions

No email or SMS training dataset is included or fabricated.

## SMS Spam Collection

The UCI SMS Spam Collection is commonly used for spam classification:

- UCI Machine Learning Repository: <https://archive.ics.uci.edu/dataset/228/sms+spam+collection>

Because spam and phishing are not identical, document that model predictions apply only to patterns represented in the dataset.

## Email datasets

Use a publicly licensed phishing or spam email dataset that permits research use. Required text should include subject and body where available. Keep original source, licence and dataset limitations in the project documentation.

Do not use real private email content for this project.

## Required CSV format

```csv
text,label
"Your account is suspended. Verify immediately.",phishing
"Meeting moved to 3 PM tomorrow.",legitimate
```

For email training, combine sender, subject and body in the `text` column before training only if the chosen dataset has those fields.

## Training

```powershell
py -3.9 backend\ml\train_text_model.py --channel sms --dataset backend\datasets\sms_dataset.csv --output backend\models\sms_nb.joblib
py -3.9 backend\ml\train_text_model.py --channel email --dataset backend\datasets\email_dataset.csv --output backend\models\email_nb.joblib
```
