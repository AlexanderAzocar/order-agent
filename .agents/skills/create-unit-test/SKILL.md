---
name: create-unit-test
description: Write or fix a unit test of the API, which proves one rule of an entity in plain Python with the AAA pattern (arrange, act, assert), without database or HTTP. Use when the user asks for a unit test or AAA, and whenever an entity gets a rule. Not for routes, use cases or repositories (create-integration-test) or the tests of apps/web.
---

# Create a unit test

**Its job: prove one rule of an entity, alone.** It uses neither `client` nor `db`, and
nothing is fake. If it needs one of them, use `create-integration-test`.

- It goes in `apps/api/tests/domain/test_<things>.py`, apart from the ones that need
  Postgres, so that `uv run pytest tests/domain` runs without Docker. The first one creates
  the folder.
- Arrange, act and assert are separated by one blank line, with no other blank line and no
  `# Arrange` comments.
- One action per test, the one in its name. The rule says yes, the rule says no, and the
  edge, such as doing it twice, are different tests.

## Gotchas

- When the rule says no, check also that nothing changed.
- A test that never failed proves nothing. Break the rule, see it fail and put it back.
