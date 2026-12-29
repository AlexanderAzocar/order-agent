---
name: create-entity
description: Create or change an entity of the API, the plain Python class in domain/ that holds the rules about one thing. Use when the user asks for an entity, a business rule, a status or a role here, and first when a feature needs a new concept. Not for tables (create-model), steps (create-use-case) or routes (create-controller).
---

# Create an entity

**Its job: decide what is allowed for one thing**, like
[`User`](../../../apps/api/src/order_agent/domain/users.py). It does not save, search or
know that HTTP exists: that is for `create-use-case`, `create-model` and
`create-controller`.

- If the request leaves a rule open and the answer changes the code, ask.
- A method checks the rule and changes the fields together, so nobody can do one without
  the other.
- Each rule gets its `create-unit-test`.

## Gotchas

- A new class in `domain/errors.py` answers 400 until it has its line in
  `adapters/http/errors.py`, even if it inherits from one that has it.
- A new value in a `StrEnum` that is already saved needs a migration, and no check says so:
  see `create-model`.
- "This email is taken" is not a rule of one thing, because it has to search. The database
  promises it, not the entity.
