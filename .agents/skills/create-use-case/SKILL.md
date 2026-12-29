---
name: create-use-case
description: Create or change a use case of the API, the function in application/ with the steps of one thing a person can do, and the ports it needs. Use when the user asks for a use case, a service or an action here, such as approving an order or inviting someone. Not for a rule about one thing (create-entity), SQL (create-model) or routes (create-controller).
---

# Create a use case

**Its job: put the steps in order and save once.** The entity decides if it is allowed, and
an adapter knows how it is stored. It knows nothing about SQL, HTTP or Clerk.

Copy the style of
[`application/users.py`](../../../apps/api/src/order_agent/application/users.py).

1. **Write one function per action** in `application/<things>.py`, named after what the
   person does: `invite_user`. It takes the ports first, then plain values by keyword. It
   returns the entity. Never pass it a schema of `adapters/http`.
2. **Ask for what is missing in `ports.py`**, in our own words and only what this action
   uses. The docstring says which error it raises. Data of ours is a repository inside
   `Storage`. Products and orders belong to the ERP: they get their own port, as
   [`AGENTS.md`](../../../apps/api/AGENTS.md) explains, and never a field of Odoo.
3. **Follow this order:**
   - Read it. To change it, use `get_for_update`, or two people at once overwrite each
     other. If it is not there, raise `NotFoundError`.
   - Call the method of the entity. An `if` about its fields here is a rule in the wrong
     place: move it with `create-entity`.
   - Save it with the repository.
   - Call the outside system, if there is one. Before the `commit`, so that if it fails
     nothing is saved either.
   - `await storage.commit()`, once and last. Without it, nothing is saved and nothing
     fails.
4. **Let the errors rise.** Do not catch one to log it: that happens once, where it stops.
5. **Test it** with `create-integration-test`: what was saved, and that nothing was when a
   step fails.

**Next:** `create-model` if you added something to a port. Until an adapter has it, `mypy`
fails in `wiring.py`, and it is right: do not silence it. Then `create-controller`.
