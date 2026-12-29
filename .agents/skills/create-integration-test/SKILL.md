---
name: create-integration-test
description: Write or fix an integration test of the API, which goes through a route, a use case or a repository with the real Postgres and the AAA pattern (arrange, act, assert). Use when the user asks for an integration test, and whenever a route, a use case or a table is added or changed. Not for a rule of an entity alone (create-unit-test) or browser journeys (make e2e).
---

# Create an integration test

**Its job: prove that the layers work together**, with the real Postgres. Of a system on
the internet only its network is fake, so our adapter runs too: copy
[`tests/clerk.py`](../../../apps/api/tests/clerk.py). Never mock the storage or a use case.

- Come in through `client` for a route, and through `open_storage()` for a repository, like
  `tests/test_storage.py`.
- Arrange, act and assert are separated by one blank line, without `# Arrange` comments. One
  action per test, the one in its name.
- Cover what only shows up here: 401, 403, each rule that says no with its status, and 503
  with nothing saved when the other system is down. The edges of a rule go in
  `create-unit-test`.

## Gotchas

- A 200 does not prove that there was a `commit`. Read again what was saved.
- Ask for `db` even if you do not use it: it empties the tables.
- A test that never failed proves nothing. Take out the line it protects, see it fail and
  put it back.
