.DEFAULT_GOAL := help
.PHONY: help setup database dev dev-web dev-api openapi types fmt lint test check check-web check-api e2e

help: ## List the commands
	@grep -hE '^[a-z0-9-]+:.*## ' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/' | expand -t 10

setup: database ## First run: dependencies, migrations and a demo user
	@test -f apps/api/.env || cp apps/api/.env.example apps/api/.env
	cd apps/api && uv sync --locked && uv run alembic upgrade head && uv run python -m order_agent.seed
	cd apps/web && pnpm install --frozen-lockfile

database:
	docker compose up -d --wait

dev: database ## Run the web (3000) and the API (8000) with reload
	@$(MAKE) --no-print-directory -j2 dev-web dev-api

dev-web:
	cd apps/web && pnpm dev

dev-api:
	cd apps/api && uv run uvicorn order_agent.main:app --reload --reload-dir src --port 8000

openapi:
	cd apps/api && uv run python -c 'import json; from order_agent.main import app; print(json.dumps(app.openapi()))' > ../web/openapi.json

types: openapi ## Regenerate the web's types after changing the API
	cd apps/web && pnpm types

fmt: ## Format both apps
	cd apps/web && pnpm fmt
	cd apps/api && uv run ruff format .

lint: ## Find mistakes and type errors in both apps
	cd apps/web && pnpm lint && pnpm typecheck
	cd apps/api && uv run ruff check . && uv run mypy

test: database ## Run the tests of both apps
	cd apps/web && pnpm test
	cd apps/api && uv run pytest

check: database ## All of the above plus the build, without changing any file
	@$(MAKE) --no-print-directory -j2 check-web check-api

check-web: openapi
	@cd apps/web && pnpm types --check || { echo 'The API changed: run `make types`.'; exit 1; }
	cd apps/web && pnpm verify

check-api:
	cd apps/api && uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest

e2e: database ## Test both apps together in a real browser
	cd apps/web && pnpm test:e2e
