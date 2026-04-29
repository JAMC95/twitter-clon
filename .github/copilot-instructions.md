# Chirper — GitHub Copilot Instructions

## Project Overview

**Chirper** is a Twitter-clone REST API built with **FastAPI**, following **Domain-Driven Design (DDD)**, **Test-Driven Development (TDD)** and **SOLID** principles. The database is **PostgreSQL** (async via `asyncpg` + `SQLAlchemy 2.0`).

---

## Architecture

```
src/chirper/
├── domain/           # Pure Python — entities, value objects, domain exceptions, repository interfaces
├── application/      # Use cases (one class per use case), DTOs, application exceptions
├── infrastructure/   # SQLAlchemy ORM models, concrete repository implementations, JWT, hashing
└── api/              # FastAPI routers, Pydantic request/response schemas, dependency injection
```

The **dependency rule** is strictly inward:  
`api → application → domain ← infrastructure`  
Infrastructure depends on domain interfaces (Dependency Inversion Principle).

---

## Coding Conventions

### General
- Python 3.11+. All public functions and methods must have **type annotations**.
- Use `async`/`await` throughout — no blocking I/O.
- Imports: `from __future__ import annotations` at the top of every module.
- Keep modules **small and focused** (Single Responsibility).
- No `print()` — use the `logging` module.

### Domain Layer (`src/chirper/domain/`)
- Entities are **plain dataclasses** (`@dataclass`) with an `id: UUID` field.
- Value Objects are **frozen dataclasses** that validate themselves in `__post_init__`.
- Repository interfaces are **abstract base classes** (`abc.ABC`) — never import SQLAlchemy here.
- Domain exceptions inherit from `DomainException`.
- No framework dependencies in this layer.

### Application Layer (`src/chirper/application/`)
- One **use-case class** per file, e.g. `RegisterUser`, `CreateTweet`.
- Use cases receive **repository interfaces** via constructor injection.
- Input/output are plain **dataclasses** suffixed `Command` / `Result`.
- Application exceptions inherit from `ApplicationException`.

### Infrastructure Layer (`src/chirper/infrastructure/`)
- SQLAlchemy models live in `infrastructure/database/models.py`.
- Concrete repositories implement domain interfaces and live in `infrastructure/database/repositories/`.
- Never import from `api/` in this layer.
- Password hashing: `passlib[bcrypt]`. JWT: `python-jose`.

### API Layer (`src/chirper/api/`)
- Pydantic v2 schemas for request/response in `api/schemas/`.
- Routers use `APIRouter` with explicit `prefix`, `tags`.
- Dependencies (current user, DB session) live in `api/dependencies.py`.
- Map use-case `ApplicationException` → appropriate `HTTPException` at router level.
- Never put business logic in routers.

### Tests (`tests/`)
- **Unit tests** (`tests/unit/`): test domain and application layers with **mocked repositories** (`unittest.mock`).
- **Integration tests** (`tests/integration/`): use `httpx.AsyncClient` against a real test PostgreSQL DB via `pytest-asyncio`.
- Follow **Arrange / Act / Assert** pattern with a blank line between each phase.
- Test file mirrors source: `tests/unit/domain/test_tweet.py` → `src/chirper/domain/entities/tweet.py`.
- Every new feature must have tests written **before** the implementation (TDD).

---

## Naming Conventions

| Concept | Example |
|---|---|
| Entity | `Tweet`, `User` |
| Value Object | `Email`, `Username`, `TweetContent` |
| Repository Interface | `AbstractTweetRepository` |
| Repository Impl | `SQLAlchemyTweetRepository` |
| Use Case | `CreateTweet`, `FollowUser` |
| Command DTO | `CreateTweetCommand` |
| Result DTO | `TweetResult` |
| Router file | `tweets.py` |
| Pydantic schema | `TweetCreateRequest`, `TweetResponse` |

---

## Common Patterns

### Use Case Constructor Injection
```python
class CreateTweet:
    def __init__(self, tweet_repo: AbstractTweetRepository, user_repo: AbstractUserRepository) -> None:
        self._tweet_repo = tweet_repo
        self._user_repo = user_repo

    async def execute(self, command: CreateTweetCommand) -> TweetResult:
        ...
```

### Repository Interface
```python
class AbstractTweetRepository(ABC):
    @abstractmethod
    async def save(self, tweet: Tweet) -> Tweet: ...

    @abstractmethod
    async def find_by_id(self, tweet_id: UUID) -> Tweet | None: ...
```

### FastAPI Dependency
```python
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    user_repo: AbstractUserRepository = Depends(get_user_repository),
) -> User:
    ...
```

---

## Do NOT

- Do NOT put SQL/ORM code in domain or application layers.
- Do NOT import `fastapi` in domain or application layers.
- Do NOT use mutable default arguments.
- Do NOT return raw ORM models from use cases — map to result DTOs.
- Do NOT skip tests for new features.
