# PhishGuard AI

PhishGuard AI is a planned full-stack phishing detection and prevention project for URLs, emails, SMS messages and QR codes.

## Phase 1 status

The Phase 1 foundation is implemented:

- React and Vite frontend structure
- Flask REST API foundation
- SQLite users and scans schema
- Responsive cybersecurity-themed page layout
- Health endpoint and initial backend tests

## Windows setup

```powershell
cd C:\Users\kanag\OneDrive\Desktop\phishing-project\phishing-project
Copy-Item .env.example .env

py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt

cd frontend
npm install
```

## Run the application

Terminal 1:

```powershell
cd C:\Users\kanag\OneDrive\Desktop\phishing-project\phishing-project
.\.venv\Scripts\Activate.ps1
python backend\app.py
```

Terminal 2:

```powershell
cd C:\Users\kanag\OneDrive\Desktop\phishing-project\phishing-project\frontend
npm run dev
```

Open `http://localhost:5173`.

## Test Phase 1

```powershell
.\.venv\Scripts\Activate.ps1
pytest backend\tests -q
```

API health check:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/api/health
```

## Project modules

- URL Random Forest rules and feature extraction
- QR image decode and URL handoff
- Email and SMS TF-IDF / Naive Bayes preparation
- Session authentication and private scan history
- Dashboard, CSV export and cybersecurity awareness

## Risk scoring

The default categories are:

- 0–30: Low Risk
- 31–69: Suspicious
- 70–100: High Risk

Rule indicators are separate from model predictions. A rules-only or low-risk result is not a guarantee of safety.

## Dataset and model status

No public dataset or model weights are automatically downloaded or fabricated. Follow [URL dataset instructions](backend/datasets/README.md) and [text dataset instructions](backend/datasets/TEXT_DATASETS.md). Training scripts print real accuracy, precision, recall, F1-score and confusion matrix values.

## Documentation

- [System architecture](docs/ARCHITECTURE.md)
- [API documentation](docs/API.md)
- [Testing guide](docs/TESTING.md)
- [Known limitations](docs/KNOWN_LIMITATIONS.md)
