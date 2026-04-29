# Architecture Decision Records

## ADR-001 — Domain-Driven Design layers

**Status:** Accepted  
**Date:** 2026-04-29

### Context
We need a clear separation of concerns that keeps business logic independent of frameworks, databases and HTTP.

### Decision
Apply a four-layer DDD architecture with a strict inward dependency rule:

```
api → application → domain ← infrastructure
```

| Layer | Responsibility | Allowed dependencies |
|---|---|---|
| `domain` | Entities, Value Objects, Repository *interfaces*, Domain Exceptions | Pure Python stdlib only |
| `application` | Use cases, Command/Result DTOs, Application Exceptions | `domain` only |
| `infrastructure` | SQLAlchemy models, concrete repositories, JWT, hashing | `domain`, SQLAlchemy, passlib, python-jose |
| `api` | FastAPI routers, Pydantic schemas, dependency injection | `application`, `infrastructure` (DI only) |

### Consequences
- Domain and application code can be tested without a database or HTTP server.
- Swapping PostgreSQL for another database only requires changing `infrastructure/`.
- FastAPI can be replaced without touching business logic.

---

## ADR-002 — Use-case pattern per application feature

**Status:** Accepted  
**Date:** 2026-04-29

### Decision
Each business operation is encapsulated in a dedicated class with a single `execute(command)` async method.

```python
@dataclass
class CreateTweetCommand:
    author_id: UUID
    content: str

class CreateTweet:
    def __init__(self, tweet_repo: AbstractTweetRepository, ...) -> None: ...
    async def execute(self, command: CreateTweetCommand) -> TweetResult: ...
```

### Consequences
- OCP: new features = new use-case file, existing code untouched.
- ISP: use cases only depend on the repository methods they actually call.
- Easy to mock in unit tests.

---

## ADR-003 — Async-first I/O

**Status:** Accepted  
**Date:** 2026-04-29

### Decision
All I/O operations (DB queries, password hashing where feasible) use `async/await`. The database driver is `asyncpg` wired through `SQLAlchemy 2.0` async sessions.

### Consequences
- High concurrency with a small thread pool footprint.
- `passlib` bcrypt is inherently synchronous; it is run in a thread-pool executor via `asyncio.get_event_loop().run_in_executor`.

---

## ADR-004 — Value Objects for domain invariants

**Status:** Accepted  
**Date:** 2026-04-29

### Decision
Primitive-obsession is avoided by wrapping domain primitives in frozen dataclasses that validate themselves on construction.

```python
@dataclass(frozen=True)
class Email:
    value: str
    def __post_init__(self) -> None:
        if "@" not in self.value:
            raise InvalidEmailError(self.value)
```

### Consequences
- Domain invariants are enforced at the boundary of the domain model.
- No need for scattered `if` checks across the codebase.
