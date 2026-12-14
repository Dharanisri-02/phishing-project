# Known Limitations

- No real training dataset or trained model is committed. URL, email and SMS training models must be supplied locally using the documented CSV formats.
- A rules-only URL or text result is not a machine-learning prediction.
- The SMS model should not be described as phishing-only unless trained on phishing-labelled data. The UCI SMS Spam Collection is primarily spam/ham data.
- Manual sender addresses do not verify identity.
- QR extraction is not a guarantee of safety.
- Low-risk scores are advisory and do not guarantee safety.
- Authentication uses Flask sessions; production deployment should add HTTPS, secure cookie settings, CSRF protection and production secret management.
- No live external URL is requested or visited by the application.
