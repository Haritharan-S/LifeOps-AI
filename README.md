# LifeOps AI

**An AI-assisted personal operations app that turns everyday information into actionable items.**

LifeOps AI is a full-stack project built with **Flutter**, **FastAPI**, **PostgreSQL**, and **Ollama**. It is designed to help users capture information in natural language or documents, review the actions identified by the system, and manage them from one place.

> **Project status:** Active development. The current repository contains a working backend and Flutter frontend, but deployment, authentication, and production hardening are not yet complete.

## What it does

LifeOps AI aims to convert unstructured inputs into structured personal actions:

- **Capture:** Submit text or upload a supported document.
- **Extract:** Identify possible tasks, events, payments, and reminders.
- **Review:** Inspect generated proposals and approve, edit, or reject them.
- **Manage:** View actions in the Today view and dedicated action lists.
- **Track:** Mark supported tasks and reminders as complete or reopen them; view and update payment status.

The AI extraction layer uses a local Ollama model when available and falls back to a deterministic extraction pipeline when the model is unavailable or returns invalid output.

## Tech stack

| Layer | Technologies |
|---|---|
| Frontend | Flutter, Dart |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy |
| Migrations | Alembic |
| AI extraction | Ollama (configured with `llama3.2:3b`), deterministic fallback |
| Document processing | PyMuPDF and supporting upload/text extraction utilities |

## Repository structure

```text
LifeOps-AI/
├── backend/
│   ├── alembic/                 # Database migrations
│   ├── app/
│   │   ├── ai/                  # Extraction, schemas, normalization, validation
│   │   ├── api/                 # FastAPI route modules
│   │   ├── database/            # SQLAlchemy database configuration/models
│   │   ├── models/              # Application models
│   │   └── services/            # Application and document services
│   ├── .env.example             # Environment variable template
│   └── main.py                  # FastAPI application entry point
└── frontend/
    └── lib/
        ├── models/
        ├── screens/
        ├── services/
        └── widgets/
```

## Run locally

These instructions describe the current development setup. They assume Python, Flutter, PostgreSQL, and (optionally) Ollama are installed.

### 1. Clone the repository

```bash
git clone https://github.com/Haritharan-S/LifeOps-AI.git
cd LifeOps-AI
```

### 2. Configure the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` with your local PostgreSQL credentials:

```dotenv
DB_USER=your_postgres_user
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=lifeops
```

Create the PostgreSQL database and user to match those values, then apply migrations:

```bash
alembic upgrade head
```

Start the API from the `backend` directory:

```bash
uvicorn main:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

### 3. Configure local AI extraction (optional)

Install and start Ollama, then pull the configured model:

```bash
ollama pull llama3.2:3b
```

The backend currently calls Ollama at `http://127.0.0.1:11434`. When Ollama is unavailable, the extraction service is designed to use its deterministic fallback.

### 4. Run the Flutter frontend

In a second terminal, from the repository root:

```bash
cd frontend
flutter pub get
flutter run
```

The current API service defaults to `http://127.0.0.1:8000` and supports build-time configuration:

```bash
flutter run --dart-define=API_BASE_URL=https://your-service.onrender.com --dart-define=API_KEY=your_api_key
```

## Docker & Render deployment

The backend ships with [backend/Dockerfile](backend/Dockerfile) (`python:3.12-slim` with `tesseract-ocr`, `libpq5`, and `tzdata`) and a Render Blueprint at [render.yaml](render.yaml).

### Local Docker build

```bash
docker build -t lifeops-backend backend
```

On startup, the container runs:

1. Production security config validation (`validate_security_config()` — fails fast if `API_KEY` is missing in production)
2. `alembic upgrade head` (applies schema migrations)
3. `python -m app.database.seed` (idempotently ensures default user `id=1` exists)
4. `uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}`

### Deploy on Render

1. Create a new **Blueprint** on Render connected to this repository (uses `render.yaml`), or create a **Docker Web Service** with `rootDir: backend` and `healthCheckPath: /`.
2. Verify/configure environment variables:

| Variable | Configuration | Notes |
|---|---|---|
| `DATABASE_URL` | **Manual** | Your external Neon PostgreSQL connection string (including `sslmode=require`; normalized from `postgres://` or `postgresql://` to `postgresql+psycopg2://`) |
| `APP_ENV` | `production` | Disables `/docs`, `/redoc`, `/openapi.json`; requires `API_KEY` |
| `API_KEY` | Auto-generated or manual | Required in production; sent by Flutter as `Authorization: Bearer <key>` |
| `LLM_PROVIDER` | `openai_compatible` | Use `ollama` for local development only |
| `LLM_API_URL` | **Manual** | Hosted chat completions endpoint (e.g. `https://api.openai.com/v1/chat/completions`) |
| `LLM_API_KEY` | **Manual** | Backend-only secret; **never** pass to Flutter |
| `LLM_MODEL` | **Manual** | Model identifier supported by your hosted provider |
| `RATE_LIMIT_MAX_REQUESTS` | `20` (default) | Per-route sliding-window limit (single-instance demo only) |
| `RATE_LIMIT_WINDOW_SECONDS` | `60` (default) | Sliding-window duration in seconds |
| `DEFAULT_USER_NAME` / `DEFAULT_USER_EMAIL` | Optional | Used only when seeding `id=1` on a fresh database |

> **Security & operational notes:**
> - Missing `API_KEY` prevents startup when `APP_ENV=production` or `RENDER=true`.
> - `GET /` stays public for Render health checks; all other endpoints require `Authorization: Bearer <API_KEY>`.
> - In-memory rate limiting on `/sources/*` is suitable only for a single-instance demo.
> - Render free-tier web services sleep when idle; the database is hosted externally on Neon PostgreSQL.
> - Keep `LLM_API_KEY` strictly on the backend.

## Current limitations

- Authentication uses a single shared bearer API key (`user_id=1`); multi-user authentication is not implemented yet.
- Flutter `--dart-define=API_KEY` bundles the shared key into the client binary and is suitable only for private/demo deployments.
- In-memory rate limiting is not shared across multiple workers or instances.
- CORS middleware is not yet configured for cross-origin Flutter Web clients.
- Do not use this development version with sensitive or critical personal data.

## Roadmap

- [ ] Complete and document end-to-end workflow tests.
- [ ] Add authentication and authorization.
- [ ] Make frontend API configuration environment-aware.
- [ ] Improve error handling, observability, and automated test coverage.
- [ ] Prepare deployment configuration and a public demo.

## Contributing

This is an actively developed personal project. Suggestions, bug reports, and constructive feedback are welcome through GitHub Issues.

## Author

**Haritharan S**  
[GitHub](https://github.com/Haritharan-S)

---

*Built as an ongoing exploration of practical AI-assisted productivity software.*
