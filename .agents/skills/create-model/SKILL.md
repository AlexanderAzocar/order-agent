---
name: create-model
description: Create or change a database model of the API, meaning the table in tables.py, its migration and the repository in storage.py that saves an entity in Postgres. Use when the user asks for a model, a table, a column, a migration or a repository here. Not for rules (create-entity), steps (create-use-case) or AI models.
---

# Create a model

**Its job: keep an entity in Postgres and give it back the same.** It has no rules, and it
never calls `commit`: the use case does.

The port in `application/ports.py` says what to build. If it is not there, start with
`create-use-case`. Products and orders go in the local ERP adapter, not in `Storage`: see
[`AGENTS.md`](../../../apps/api/AGENTS.md).

1. **Write the table** in `adapters/postgres/tables.py`, as `<Thing>Row`. The entity fills
   in the `id`. Give texts a length, dates a time zone, and copy how `role` keeps a
   `StrEnum`. What must be unique is `unique=True` here: only the database can promise it
   when two requests arrive together.
2. **Write the repository** in `adapters/postgres/storage.py`, like `PostgresUsers`, and add
   it to `PostgresStorage`. It takes and returns entities, never a `Row`. Wrap `add` and
   `update` in `_taken`, with the name of the constraint, so that only a value that is taken
   is a `ConflictError`: any other `IntegrityError` is a bug and has to rise as one. A
   database that does not answer is already our error, thanks to `postgres_failures`.
3. **For a new field, change every place that lists them:** the table, `_to_<thing>`, `add`
   and `update`. If you forget one, nothing fails and the value is lost.
4. **Create the migration** from `apps/api`, with the number that follows the last one:

   ```bash
   make -C ../.. database
   uv run alembic upgrade head
   uv run alembic revision --autogenerate --rev-id <0004> -m "what changed"
   uv run ruff check --fix migrations && uv run ruff format migrations
   ```

5. **Read it and correct it.** Alembic guesses:
   - A renamed column appears as one deleted and one new, which loses the data. Use
     `op.alter_column`.
   - A new value in a `StrEnum` is not detected, and no check fails: the database refuses
     it later. Write the migration by hand, replacing the constraint `ck_<table>_<name>`.
   - A new column that cannot be empty needs a `server_default` for the rows that exist.
   - `downgrade` must also work with rows in the table.

   Never edit a migration that is already in `main`: add another one.
6. **Empty the new table in the `db` fixture** of `tests/conftest.py`, before the tables it
   points to. Otherwise one test sees the rows of another.
7. **Test the round trip** with `create-integration-test`: save an entity with every field
   filled in, read it again and compare them. Then the same after an `update` that changes
   them.

Finish with `uv run alembic upgrade head` and `make check` from the root.

**Next:** `create-controller`, if someone has to reach it from the web.
