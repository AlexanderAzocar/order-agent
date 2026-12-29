---
name: create-controller
description: Create or change a controller of the API, meaning the FastAPI route in adapters/http/routes/ and the schemas of what comes in and goes out. Use when the user asks for a controller, a route, an endpoint or a new field in a response here. Not for rules (create-entity), steps (create-use-case), tables (create-model) or the routes of apps/web.
---

# Create a controller

**Its job: translate between HTTP and one use case.** It checks the shape of the data and
who may come in. It has no rules, SQL or `commit`.

Copy the style of
[`routes/users.py`](../../../apps/api/src/order_agent/adapters/http/routes/users.py).

1. **Find the use case it calls.** If there is none, start with `create-use-case`. A route
   that needs two of them is missing one that joins them.
2. **Write the schemas** in `adapters/http/schemas.py`. `<Thing>Out` lists only what may
   leave the API. In what comes in, limit each text to the length of its column: a longer
   one must be a 422, not a failure in the database.
3. **Write the route** in `adapters/http/routes/<things>.py`, with its `response_model`, and
   201 if it creates something. A new file is joined in `main.py`.
4. **Decide who may come in:** `CurrentAdmin`, or `CurrentUser` for anyone with access. A
   route without either is open to the internet. If the request does not say who, ask.
5. **Do not catch the errors of the domain.** `adapters/http/errors.py` already gives each
   one its status and logs it once.
6. **Run `make types`** from the root and keep the new `apps/web/src/lib/api-schema.ts`.
   Never edit it by hand.
7. **Test it** with `create-integration-test`: what it answers, who may not come in, and
   each time a rule says no.

Finish with `make check` from the root, and say what you ran and what is missing.
