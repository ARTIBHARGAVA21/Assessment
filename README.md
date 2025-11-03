# Finance API (FastAPI)

A FastAPI application with JWT authentication, webhook ingestion, async service-to-service calls, and organization-based financial data access.

## Features
- JWT-based login/logout with session tracking
- Webhook endpoint with schema validation and logging
- Financial data API with 1-year records by unique ID
- Async service-to-service retrieval via httpx
- SQLAlchemy (async) models for users, sessions, organizations, financial data, login history
- Query active sessions and login history over a date range

## Getting Started

### Requirements
- Python 3.11+

### Setup
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn src.app.main:app --reload --host 0.0.0.0 --port 8000

# or run directly via main.py
python -m src.app.main
```

### Configuration
Environment variables (.env supported). For MySQL, you can either provide a full `DATABASE_URL` or separate `DB_*` variables. Examples:

```
APP_NAME=Finance API
DEBUG=true
# Option A: single URL
DATABASE_URL=mysql+aiomysql://user:password@localhost:3306/finance_db
# Option B: discrete vars (used when DATABASE_URL is not set)
DB_HOST=localhost
DB_PORT=3306
DB_USER=user
DB_PASSWORD=password
DB_NAME=finance_db
# Optional pool tuning
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
JWT_SECRET_KEY=CHANGE_ME_IN_PRODUCTION
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRES_MINUTES=480
SERVICE_BASE_URL=http://localhost:9001
SERVICE_TIMEOUT_SECONDS=10
```

Variables reference:
- `DATABASE_URL` (if missing, app builds MySQL URL from `DB_*`)
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`
- `DB_POOL_SIZE`, `DB_MAX_OVERFLOW` (MySQL pool tuning)
- `JWT_SECRET_KEY` (change in production)
- `JWT_ALGORITHM` (default: `HS256`)
- `ACCESS_TOKEN_EXPIRES_MINUTES` (default: 480)
- `SERVICE_BASE_URL` (external service URL)
- `SERVICE_TIMEOUT_SECONDS` (default: 10)

### Auth
- Obtain token: `POST /auth/login` (OAuth2 password flow: username=email, password)
- Logout: `POST /auth/logout` (Authorization: Bearer <token>)

### Endpoints
- `POST /webhook` (auth required)
- `GET /financial/{unique_id}?from=YYYY-MM-DD&to=YYYY-MM-DD` (auth required)
- `GET /activity/active-users` (auth required)
- `GET /activity/login-history?start=YYYY-MM-DD&end=YYYY-MM-DD&user_id=<optional>` (auth required)

### Notes
- On startup, tables are created automatically in SQLite.
- Seed users/orgs as needed directly in the DB or extend with seed scripts.

