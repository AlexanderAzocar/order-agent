---
name: repair-build
description: Find why a check, test, build or CI run fails in this repository and fix the cause. Use when make check, make e2e, a commit hook or GitHub Actions is failing here.
---

# Repair the build

1. **See it fail.** Locally, run `make check`. For CI, `gh pr checks` and
   `gh run view <id> --log-failed`. `make check` runs the three apps at once, so each
   one can have its own first error.
2. **Repeat only that step** while you work on it:

   | CI job    | Run                                                                        |
   | --------- | -------------------------------------------------------------------------- |
   | `web`     | `make check-web`, and `pnpm audit --prod --audit-level=high` in `apps/web` |
   | `site`    | `make check-site`, and the same `pnpm audit` in `apps/site`                |
   | `api`     | `make check-api`                                                           |
   | `e2e`     | `make e2e`                                                                 |
   | `images`  | `docker build apps/api` and `docker build apps/web`. CI also starts both   |
   | `secrets` | `gitleaks git . --redact`, or its Docker image in `ci.yml`                 |

3. **Fix the cause.** The usual ones here:
   - Format: `make fmt`.
   - `api-schema.ts` is out of date: `make types`.
   - `test_migrations.py` fails: a model changed without its migration.
   - The database is unavailable: `make database`, with Docker running.
   - A port is taken, or the tests see rows of another worktree: `make setup` was never
     run in this one.
   - A vulnerable dependency: use `audit-security`.
4. **Run `make check` whole** before you say it is fixed, and also the step that failed if
   it was `e2e`, `images`, `secrets` or the `pnpm audit`: `make check` does not run those.

Never make it pass by skipping a test, loosening an assertion, or adding an ignore
(`# type: ignore`, `# noqa`, `eslint-disable`). If the test is the one that is wrong,
explain why and ask first. If it fails only sometimes, say so: a retry is not a fix.
