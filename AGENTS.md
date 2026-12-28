# Order Agent

Restaurants send orders to a distributor as free text. This project turns them into
sales orders in the distributor's ERP, and a person approves each one first.

- **`apps/api`** (Python, FastAPI) holds every rule. Read `apps/api/AGENTS.md` before
  changing it.
- **`apps/web`** (TypeScript, TanStack Start) only has screens. Read
  `apps/web/AGENTS.md` before changing it.

## Before you say it is done

1. **Take the second step.** `make check` does not notice when it is missing, but CI
   fails:
   - A route or schema in the API: run `make types` from the root and keep the new
     `apps/web/src/lib/api-schema.ts`.
   - A model in `models.py`: in `apps/api`, run
     `uv run alembic revision --autogenerate -m "what changed"` and read the migration.
2. **Add a test** that fails without the change.
3. **Run `make check`** from the root. If you touched sign-in or a whole journey, also
   `make e2e`.
4. **Report what you ran** and what failed or was left out.

## What the code does not tell you

- Every worktree shares one Postgres, the test databases and the ports. Only one at a
  time can run `make dev`, `make test`, `make check` or `make e2e`.
- Never write real orders, customers or phone numbers, not even in a test. Invent them.
- Branches, commits and pull requests follow `CONTRIBUTING.md`.
