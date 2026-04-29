# Chirper API 🐦

> Twitter-clone REST API — FastAPI · PostgreSQL · DDD · TDD · SOLID

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-green.svg)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)](https://postgresql.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Features

- JWT authentication (register / login)
- Post and delete tweets (max 280 chars)
- Follow/unfollow users
- Personalised timeline feed
- Global tweet listing
- User profile pages

---

## Tech Stack

| Layer | Technology |
|---|---|
| API Framework | FastAPI |
| Database | PostgreSQL 16 via asyncpg |
| ORM | SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Auth | JWT (`python-jose`) + bcrypt (`passlib`) |
| Validation | Pydantic v2 |
| Testing | pytest + pytest-asyncio + httpx |
| Linting | Ruff + mypy |

---

## Project Structure

```
.
├── .github/
│   └── copilot-instructions.md   # Copilot context & conventions
├── docs/
│   ├── architecture.md           # DDD/SOLID design decisions
│   └── adr/                      # Architecture Decision Records
├── src/
│   └── chirper/
│       ├── main.py               # FastAPI app factory
│       ├── config.py             # Settings (pydantic-settings)
│       ├── domain/               # Entities, value objects, repo interfaces
│       ├── application/          # Use cases, DTOs
│       ├── infrastructure/       # DB models, repo implementations, JWT
│       └── api/                  # Routers, Pydantic schemas, DI
├── tests/
│   ├── unit/                     # Pure unit tests (mocked repos)
│   └── integration/              # Full-stack tests (real test DB)
├── alembic/                      # DB migrations
├── docker-compose.yml
├── pyproject.toml
└── swagger.yaml
```

---

## Quick Start

### Prerequisites

- Docker & Docker Compose, **or**
- Python 3.11+ and a local PostgreSQL 16 instance

### With Docker

```bash
cp .env.example .env
docker compose up --build
```

API available at: <http://localhost:8000>  
Swagger UI: <http://localhost:8000/docs>

### Local Development

```bash
# 1. Create & activate virtual environment
python -m venv .venv
source .venv/bin/activate

# 2. Install dependencies (including dev tools)
pip install -e ".[dev]"

# 3. Copy and edit env file
cp .env.example .env

# 4. Start PostgreSQL (adjust .env if needed)
docker compose up db -d

# 5. Run migrations
alembic upgrade head

# 6. Start dev server
uvicorn chirper.main:app --reload --app-dir src
```

---

## Running Tests

```bash
# All tests with coverage
pytest

# Unit tests only
pytest tests/unit -v

# Integration tests only
pytest tests/integration -v

# Specific test file
pytest tests/unit/domain/test_tweet.py -v
```

---

## Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

---

## API Reference

See [swagger.yaml](swagger.yaml) or visit `/docs` when the server is running.

| Method | Path | Description |
|---|---|---|
| `POST` | `/auth/register` | Register new user |
| `POST` | `/auth/login` | Login (returns JWT) |
| `GET` | `/tweets` | Global tweet feed |
| `POST` | `/tweets` | Create a tweet |
| `DELETE` | `/tweets/{tweetId}` | Delete own tweet |
| `GET` | `/users/{username}` | Get user profile |
| `POST` | `/users/{username}/follow` | Follow a user |
| `GET` | `/feed` | Personalised timeline |

---

## Architecture

See [docs/architecture.md](docs/architecture.md) for a full explanation of the DDD layers, SOLID principles applied, and design decisions.

---

## Contributing

1. Write the failing test first (TDD Red phase).
2. Implement the minimum code to pass it (Green phase).
3. Refactor (Blue/Refactor phase).
4. Open a PR with a clear description referencing the use case.
