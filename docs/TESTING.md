# Testing

## Backend

```powershell
py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
pytest backend\tests -q
```

## Frontend

```powershell
cd frontend
npm install
npm run build
npm run dev
```

## Security-focused checks

Test:

- weak passwords and duplicate accounts
- invalid login credentials
- login-required dashboard access
- scan history isolation between users
- deletion of another user's records
- invalid QR extensions and unreadable QR images
- missing and malformed scanner input
- parameterized database operations

Do not use real phishing websites or live malicious attachments. Reserved example domains and harmless sample text are recommended.
