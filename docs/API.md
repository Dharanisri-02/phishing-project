# REST API

## Health

- `GET /api/health`

## Authentication

- `POST /api/auth/register` - JSON: `name`, `email`, `password`
- `POST /api/auth/login` - JSON: `email`, `password`
- `POST /api/auth/logout`
- `GET /api/auth/me`

## Scanners

- `POST /api/scan/url` - JSON: `url`
- `POST /api/scan/email` - JSON: `sender`, `subject`, `content`
- `POST /api/scan/sms` - JSON: `message`
- `POST /api/scan/qr` - multipart field: `file`

When a user is logged in, scanner results are stored. The routes do not store authenticated email content or passwords.

## Dashboard and history

- `GET /api/dashboard`
- `GET /api/history?search=&type=&risk=&sort=`
- `DELETE /api/history/<id>`
- `GET /api/history/csv`

Dashboard, history and deletion endpoints require a valid Flask session.
