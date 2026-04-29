.PHONY: help install lint format typecheck security test test-unit test-integration \
        test-cov clean run migrate pre-commit-install pre-commit

PYTHON := .venv/bin/python
PIP    := .venv/bin/pip
PYTEST := .venv/bin/pytest
RUFF   := .venv/bin/ruff
MYPY   := .venv/bin/mypy
BANDIT := .venv/bin/bandit
UVICORN := .venv/bin/uvicorn

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'

# ── Setup ──────────────────────────────────────────────────────────────────────

install: ## Create venv and install all dependencies
	python3 -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install -e ".[dev]"

pre-commit-install: ## Install pre-commit hooks into .git/hooks
	.venv/bin/pre-commit install --hook-type pre-commit
	.venv/bin/pre-commit install --hook-type commit-msg

# ── Code quality ───────────────────────────────────────────────────────────────

lint: ## Run ruff linter
	$(RUFF) check src tests

lint-fix: ## Run ruff linter and auto-fix issues
	$(RUFF) check --fix src tests

format: ## Check code formatting with ruff-format
	$(RUFF) format --check src tests

format-fix: ## Auto-format code with ruff-format
	$(RUFF) format src tests

typecheck: ## Run mypy static type checker
	$(MYPY) src/chirper

security: ## Run bandit security scanner
	$(BANDIT) -c pyproject.toml -r src/chirper

check: lint format typecheck security ## Run all quality checks (no fixes)

fix: lint-fix format-fix ## Run all auto-fixable checks

pre-commit: ## Run all pre-commit hooks against all files
	.venv/bin/pre-commit run --all-files

# ── Testing ────────────────────────────────────────────────────────────────────

test-unit: ## Run unit tests (no DB required)
	PYTHONPATH=src $(PYTEST) tests/unit -v --no-cov

test-integration: ## Run integration tests (requires running PostgreSQL)
	PYTHONPATH=src $(PYTEST) tests/integration -v --no-cov

test: ## Run all tests with coverage
	PYTHONPATH=src $(PYTEST)

test-cov: ## Run unit tests with HTML coverage report
	PYTHONPATH=src $(PYTEST) tests/unit --cov=src/chirper --cov-report=html --cov-report=term-missing
	@echo "Coverage report: htmlcov/index.html"

# ── Database ───────────────────────────────────────────────────────────────────

migrate: ## Run alembic migrations
	PYTHONPATH=src .venv/bin/alembic upgrade head

migrate-down: ## Rollback last migration
	PYTHONPATH=src .venv/bin/alembic downgrade -1

migrate-gen: ## Generate a new migration (usage: make migrate-gen MSG="description")
	PYTHONPATH=src .venv/bin/alembic revision --autogenerate -m "$(MSG)"

# ── Dev server ─────────────────────────────────────────────────────────────────

run: ## Start development server with hot reload
	PYTHONPATH=src $(UVICORN) chirper.main:app --reload --host 0.0.0.0 --port 8000

# ── Cleanup ────────────────────────────────────────────────────────────────────

clean: ## Remove build artifacts and caches
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null; true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null; true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null; true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null; true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null; true
	find . -name "*.pyc" -delete 2>/dev/null; true
	find . -name "coverage.xml" -delete 2>/dev/null; true
