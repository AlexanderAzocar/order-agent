---
name: create-use-case
description: Create or change a use case of the API, the function in application/ with the steps of one thing a person can do, and the ports it needs. Use when the user asks for a use case, a service or an action here, such as approving an order or inviting someone. Not for a rule about one thing (create-entity), SQL (create-model) or routes (create-controller).
---

# Create a use case

**Its job: put the steps in order and save once**, like
[`invite_user`](../../../apps/api/src/order_agent/application/users.py). The entity decides
if it is allowed. It knows nothing about SQL, HTTP or Clerk.

- What it needs from outside goes in `ports.py`, in our own words and only what it uses.
- Products and orders belong to the ERP. They get their own port, not a repository in
  `Storage`: see [`AGENTS.md`](../../../apps/api/AGENTS.md).
- It gets its `create-integration-test`.

## Gotchas

- Without `await storage.commit()` nothing is saved and nothing fails.
- To change something, read it with `get_for_update`. Otherwise two people at once overwrite
  each other.
- Call the outside system before the `commit`, so that if it fails nothing is saved either.
- An `if` that decides what is allowed belongs in the entity. One that only chooses the next
  step stays here.
- After adding to a port, `mypy` fails until its adapter has it. It is right: add it there,
  with `create-model` if the port is `Storage` or one of its repositories.
