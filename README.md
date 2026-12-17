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
pip install fastapi uvicorn sqlalchemy alembic psycopg2-binary pydantic python-dotenv requests python-multipart pymupdf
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

The current API service uses `http://127.0.0.1:8000` as its base URL. For a physical device or a different deployment environment, update the API base URL to the address reachable from that device.

## Current limitations

- Authentication and multi-user authorization are not implemented yet.
- The frontend's API base URL is currently configured for local development.
- Deployment and production operations (monitoring, backups, and secret management) still need to be completed.
- The project needs broader end-to-end testing across capture, proposal review, approval, and action management.

Do not use this development version with sensitive or critical personal data.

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
