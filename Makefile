# Only a worktree has this file: infra/worktree-env.sh writes it.
-include .env
DB_PORT ?= 5434
API_PORT ?= 8000
WEB_PORT ?= 3000

.DEFAULT_GOAL := help
.PHONY: help setup install database dev dev-web dev-api dev-site openapi types fmt lint test check check-web check-api check-site e2e

help: ## List the commands
	@grep -hE '^[a-z0-9-]+:.*## ' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/' | expand -t 10

setup: ## First run: dependencies, migrations and a demo user
	@infra/worktree-env.sh
	@$(MAKE) --no-print-directory install

install: database
	@test -f apps/api/.env || sed 's/:5434/:$(DB_PORT)/' apps/api/.env.example > apps/api/.env
	@test -f apps/web/.env || cp apps/web/.env.example apps/web/.env
	cd apps/web && pnpm install --frozen-lockfile
	cd apps/site && pnpm install --frozen-lockfile
	cd apps/api && uv sync --locked && uv run alembic upgrade head
	cd apps/api && uv run python -m order_agent.seed

database:
	docker compose up -d --wait

dev: database ## Run the web and the API with reload
	@$(MAKE) --no-print-directory -j2 dev-web dev-api

dev-web:
	cd apps/web && API_URL=http://localhost:$(API_PORT) pnpm exec vite dev --port $(WEB_PORT)

dev-api:
	cd apps/api && WEB_URL=http://localhost:$(WEB_PORT) uv run uvicorn order_agent.main:app --reload --reload-dir src --port $(API_PORT)

dev-site: ## Run the public page with reload
	cd apps/site && pnpm dev

openapi:
	cd apps/api && uv run python -c 'import json; from order_agent.main import app; print(json.dumps(app.openapi()))' > ../web/openapi.json

types: openapi ## Regenerate the web's types after changing the API
	cd apps/web && pnpm types

fmt: ## Format the three apps
	cd apps/web && pnpm fmt
	cd apps/site && pnpm fmt
	cd apps/api && uv run ruff format .

lint: ## Find mistakes and type errors in the three apps
	cd apps/web && pnpm lint && pnpm typecheck
	cd apps/site && pnpm lint && pnpm typecheck
	cd apps/api && uv run ruff check . && uv run mypy

test: database ## Run the tests of the three apps
	cd apps/web && pnpm test
	cd apps/site && pnpm test
	cd apps/api && uv run pytest

check: database ## All of the above plus the build, without changing any file
	@$(MAKE) --no-print-directory -j3 check-web check-api check-site

check-web: openapi
	@cd apps/web && pnpm types --check || { echo 'The API changed: run `make types`.'; exit 1; }
	cd apps/web && pnpm verify

check-api:
	cd apps/api && uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest

check-site:
	cd apps/site && pnpm verify

e2e: database ## Test the web and the API together in a real browser
	cd apps/web && pnpm test:e2e
