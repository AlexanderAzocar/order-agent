# API

Every rule lives here: users and permissions today, orders and the agent next. It is a
hexagonal architecture: the rules are in the middle and do not know what is outside.

```
src/order_agent/
  domain/             The rules. Plain Python: users, roles, errors
  application/        What can be done: check who is signed in, invite a user
    ports.py          What it needs from outside, in our own words
  adapters/
    http/             What comes in: routes/, their schemas, who is signed in
    postgres/         What goes out: tables.py and storage.py, which implements the port
    clerk/            Who a person is: their session, invitations and account changes
  wiring.py           Picks the adapter for each port
  logs.py             How the logs look, and the one place that writes an error
  main.py             Starts the API and joins the routes
  make_admin.py       From a terminal: the first admin, or when none is left
```

- **Imports only point inwards:** `adapters` → `application` → `domain`. FastAPI and
  SQLAlchemy stay in `adapters`. `tests/test_architecture.py` fails otherwise.
- **Follow one request to see it all:** `http/routes/users.py` → `application/users.py` →
  `domain/users.py`, and `postgres/storage.py` keeps the result.
- **A route only translates.** A rule about one thing goes in its `domain` class. The steps
  and the `commit` go in `application`.
- **Rules raise an error from `domain/errors.py`**, never an `HTTPException`.
  `http/errors.py` gives each one its status.
- **Errors rise, and are logged once.** A layer lets an error pass or turns it into ours
  with `raise … from error`. What only we should read goes in `error.add_note`. Never catch
  one to log it: `log_error` does it where the error stops, with the layer it came from.
- **Clerk says who someone is; `User` says what they may do.** Roles and access never go in
  Clerk. A person is linked to their `User` once, by verified email, the first time.
  Later changes to their account arrive at `http/routes/webhooks.py`.
- **The ERP and the AI model are the next adapters**, because they change from one
  distributor to another. The port says "find products" or "register this order": no Odoo
  field or provider type. The adapter turns its failures into our errors, and a setting
  picks it in `wiring.py`.
- **Build the local ERP adapter first.** It keeps products and orders in our own
  Postgres, so the project runs without an ERP. Every ERP adapter must pass the same
  tests as the local one.
- **A port is for a system outside.** A library that only calculates is used directly. Do not create folders or ports before something uses them.
- **After changing a route or schema**, run `make types` from the root. After changing
  `tables.py`, create a migration and read it.
- `make check` must pass. The tests use a real Postgres, never a mocked session.
  They never call Clerk: `tests/clerk.py` signs the tokens and answers for it.
