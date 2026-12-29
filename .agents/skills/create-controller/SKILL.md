---
name: create-controller
description: Create or change a controller of the API, meaning the FastAPI route in adapters/http/routes/ and the schemas of what comes in and goes out. Use when the user asks for a controller, a route, an endpoint or a new field in a response here. Not for rules (create-entity), steps (create-use-case), tables (create-model) or the routes of apps/web.
---

# Create a controller

**Its job: translate between HTTP and one use case**, like
[`routes/users.py`](../../../apps/api/src/order_agent/adapters/http/routes/users.py). It
checks the shape of the data and who may come in. It has no rules, SQL or `commit`.

- If the request does not say who may use it, ask.
- A route that needs two use cases is missing one that joins them: `create-use-case`.
- It gets its `create-integration-test`.

## Gotchas

- A route without `CurrentAdmin` or `CurrentUser` is open to the internet.
- Limit each text to the length of its column. A longer one must be a 422, not a failure in
  the database.
