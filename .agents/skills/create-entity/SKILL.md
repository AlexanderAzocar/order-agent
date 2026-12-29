---
name: create-entity
description: Create or change an entity of the API, the plain Python class in domain/ that holds the rules about one thing. Use when the user asks for an entity, a business rule, a status or a role here, and first when a feature needs a new concept. Not for tables (create-model), steps (create-use-case) or routes (create-controller).
---

# Create an entity

**Its job: decide what is allowed for one thing.** It does not save, search, call another
system or know that HTTP exists. That is why a rule can be read and tested alone.

Copy the style of [`domain/users.py`](../../../apps/api/src/order_agent/domain/users.py).

1. **Agree on the rules first.** Say in one sentence each what may never happen. If the
   request does not say it and the answer changes the code, ask.
2. **Write the class** in `domain/<things>.py`: `@dataclass(kw_only=True)`, with its `id`
   and `created_at` filled in by default. A closed list of values is a `StrEnum`.
   Adding a value to one that is already saved also needs `create-model`.
3. **Name each method after what happens**, like `change_access`, not `set_role`. It checks
   the rule and then changes the fields, so nobody can do one without the other.
4. **Say no with an error from `domain/errors.py`.** Its message is read by people. A new
   kind of error also needs its line in `adapters/http/errors.py`: without it, the API
   answers 400, even if it inherits from one that has it.
5. **Take what the rule needs as an argument**, like `changed_by`. If it has to search, as
   in "this email is taken", it is not a rule of one thing: leave it to `create-use-case`.
6. **Test each rule** with `create-unit-test`, also when it says no.

Import only Python itself and `order_agent.domain`; `tests/test_architecture.py` checks it.

**Next:** `create-use-case`, for someone to be able to use it. If the user only asked for
the entity, stop here and say that nothing saves it yet.
