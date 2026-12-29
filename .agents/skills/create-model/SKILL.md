---
name: create-model
description: Create or change a database model of the API, meaning the table in tables.py, its migration and the repository in storage.py that saves an entity in Postgres. Use when the user asks for a model, a table, a column, a migration or a repository here. Not for rules (create-entity), steps (create-use-case) or AI models.
---

# Create a model

**Its job: keep an entity in Postgres and give it back the same:** the table and the
repository, in `apps/api/src/order_agent/adapters/postgres/`, and the migration, in
`apps/api/migrations/`. It has no rules and never calls `commit`. The port in
`application/ports.py` says what to build.

Products and orders go in the local ERP adapter, not in `Storage`: see
[`AGENTS.md`](../../../apps/api/AGENTS.md).

The migration, from `apps/api`, with the number that follows the last one:

```bash
make -C ../.. database
uv run alembic upgrade head
uv run alembic revision --autogenerate --rev-id <0004> -m "what changed"
uv run ruff check --fix migrations && uv run ruff format migrations
```

## Gotchas

- **Alembic does not see a new value in a `StrEnum`.** No check fails, and the database
  refuses it later. Replace the constraint `ck_<table>_<name>` by hand.
- **It sees a renamed column as one deleted and one new**, which loses the data. Use
  `op.alter_column`.
- **A field is listed in four places:** the table, `_to_<thing>`, `add` and `update`.
  Forget one and its value is lost in silence. Test it with `create-integration-test`: save
  it full, read it and compare, and again after an `update`.
- **Only a value that is taken is a `ConflictError`.** Wrap `add` and `update` in `_taken`
  with the name of the constraint. Any other `IntegrityError` is a bug and has to rise.
- **The `db` fixture only empties the tables it lists.** Add the new one in
  `tests/conftest.py`, before the ones it points to.
- **Never edit a migration that is already in `main`:** the databases that ran it would not
  get the change. Add another one.
- **A new column that cannot be empty needs a `server_default`** for the rows that exist.
  The test of the migrations only has rows in `users`: in another table, it would fail in
  production.
- `downgrade` must also work with rows that use what is new.
