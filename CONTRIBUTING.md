# Contributing

Set the project up with [`make setup`](README.md#run-it) first.

## Workflow

1. Branch from `main`: `feat/order-review`, `fix/login-redirect`.
2. Make one change, with a test that fails without it.
3. Run `make check`. If you touched sign-in or a whole journey, also `make e2e`.
4. Open a pull request. CI runs the same checks.

Some changes need a second step, and `make check` fails without it:

| You changed                  | Then                                                                                                                                                         |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| A route or schema in the API | `make types`, and commit `apps/web/src/lib/api-schema.ts`                                                                                                    |
| A table in `tables.py`       | `uv run alembic revision --autogenerate --rev-id <0004> -m "what changed"` in `apps/api`, with the number that follows the last one, then read the migration |

## Commits and pull requests

Commits and pull request titles follow
[Conventional Commits](https://www.conventionalcommits.org):

```
feat(web): show why a product was matched
fix(api): keep the session when the password is wrong
```

- Types: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`, `chore`.
- Scope: `web`, `api`, `site`, or none when it is none of them or several.
- The subject is an order in lower case, without a full stop, in 72 characters or fewer.
- The body says why, when the diff does not.

## Worktrees

Run `make setup` in a new worktree. It installs the dependencies and gives it its own
Postgres and ports, so several can run `make dev`, `make check` or `make e2e` at once.
Its `.env` says which ones. It shares the Clerk application of the main checkout.

Open each one in its own browser profile or private window. Browsers share the cookies of
`localhost` between ports, so with two in the same one, the second page does not load.

Before removing a worktree, run `docker compose down --volumes` in it to delete its
database. Never run that in the main checkout, or in a worktree without its `.env`: it
deletes the one you work with.

## Never commit

- Secrets or `.env` files. `.env.example` has no keys.
- Real orders, customers or phone numbers, not even in a test. Invent them.

## Working with an agent

Claude Code (2.1.277 or later) and Codex read the `AGENTS.md` files. Do not add a
`CLAUDE.md`: Claude Code would read it instead of them.

These skills follow the rules above in both:

| Skill                     | What it does                                         |
| ------------------------- | ---------------------------------------------------- |
| `delegate-task`           | Writes a spec and hands it to an agent in a worktree |
| `create-entity`           | API: the rules about one thing                       |
| `create-use-case`         | API: the steps of one action, and the ports it needs |
| `create-model`            | API: the table, its migration and its repository     |
| `create-controller`       | API: the route, its schemas and who may use it       |
| `create-unit-test`        | API: one rule alone, in plain Python                 |
| `create-integration-test` | API: the layers together, with the real Postgres     |
| `commit-changes`          | Splits the work into commits and writes the messages |
| `review-changes`          | Reviews the branch before anyone else has to         |
| `open-pr`                 | Pushes the branch and opens the pull request         |
| `repair-build`            | Finds why a check fails and fixes the cause          |
| `audit-security`          | Looks for vulnerable dependencies and leaked secrets |

When an agent gets something wrong while using one, add it to the _Gotchas_ of that skill.
Leave out what it can already see in the code.
