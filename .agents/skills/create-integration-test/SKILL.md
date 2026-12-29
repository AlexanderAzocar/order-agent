---
name: create-integration-test
description: Write or fix an integration test of the API, which goes through a route, a use case or a repository with the real Postgres and the AAA pattern (arrange, act, assert). Use when the user asks for an integration test, and whenever a route, a use case or a table is added or changed. Not for a rule of an entity alone (create-unit-test) or browser journeys (make e2e).
---

# Create an integration test

**Its job: prove that the layers work together.** Postgres is the real one. Of a system on
the internet only its network is fake, so our adapter runs too: see
[`tests/clerk.py`](../../../apps/api/tests/clerk.py). Never mock the storage or a use case.

It goes in `apps/api/tests/test_<things>.py`.

1. **Choose where it comes in:**

   | What changed                  | Come in through                                      |
   | ----------------------------- | ---------------------------------------------------- |
   | A route, or its use case      | `client`, like `test_users.py`                       |
   | A use case without a route    | `asyncio.run`, like `test_make_admin.py`             |
   | A repository                  | `open_storage()`: save in one, read in another       |
2. **Write three parts with one blank line between them**, without `# Arrange` comments:
   - **Arrange:** the rows with `db` and `tests/helpers.py`, and what Clerk will answer.
   - **Act:** one request, the one in the name.
   - **Assert:** the answer, and also what was saved. Read it again with `db` or another
     request: a 200 does not prove that there was a `commit`.
3. **Cover what only shows up here:** it works, 401 without a session, 403 without
   permission, each rule that says no with its status, and 503 with nothing saved when the
   other system is down. Leave the edges of a rule to `create-unit-test`.
4. **Start from an empty database.** Ask for `db` even if you do not use it, with
   `usefixtures`. It empties the tables it lists in `tests/conftest.py`: add a new one
   there. There is no rollback at the end, because the code makes its own `commit`.
5. **Change a setting before `client` starts**, with a fixture in `usefixtures`, like
   `unreachable_database`. Inside the test it is too late.
6. **Invent the data:** `ana@example.com`, never a real order, customer or phone number.
7. **See it fail.** Take out the line it protects, run it, and put it back.

Run it from `apps/api` with `uv run pytest tests/test_<things>.py`, after `make database`
from the root. Finish with `make check`.
