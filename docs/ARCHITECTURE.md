# System Architecture

PhishGuard AI uses a React single-page application and a Flask REST API.

```text
React / Bootstrap
       |
       | JSON or multipart HTTP
       v
Flask REST API
       |
       +-- URL feature and rules service
       +-- TF-IDF / Naive Bayes text service
       +-- OpenCV QR decoder
       +-- SQLite database
       +-- Joblib model storage
```

The frontend does not open submitted URLs. The backend returns extracted content and risk information only.

## Database schema

### users

| Column | Type | Purpose |
|---|---|---|
| id | INTEGER | Primary key |
| name | TEXT | Registration name |
| email | TEXT | Unique login email |
| password_hash | TEXT | Werkzeug password hash |
| created_at | TEXT | Account creation time |

### scans

| Column | Type | Purpose |
|---|---|---|
| id | INTEGER | Primary key |
| user_id | INTEGER | Owning user |
| scan_type | TEXT | URL, Email, SMS or QR |
| masked_input | TEXT | Short or masked input summary |
| prediction | TEXT | Risk category or non-URL label |
| risk_score | INTEGER | Integer 0–100 |
| indicators | TEXT | JSON indicator list |
| created_at | TEXT | Scan timestamp |
