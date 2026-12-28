# API

Every rule lives here: users and permissions today, orders and the agent next.

- **Routes are thin.** `users.py` receives the request and `user_service.py` decides.
  A service raises an error from `errors.py`, never an `HTTPException`.
- **Other systems stay behind a port.** The ERP and the AI model will change from one
  distributor to another. For each one:
  - The port is a `Protocol` in our words: "find products", "register this order". No
    Odoo field or provider type appears in it.
  - Each system is an adapter that implements the port and turns its failures into our
    errors.
  - Services receive the port. They never import an adapter, Odoo or a provider's SDK.
  - A setting picks the adapter, in a single place.
- **Build the local ERP adapter first.** It keeps products and orders in our own
  Postgres, so the project runs without an ERP. Every ERP adapter must pass the same
  tests as the local one.
- **Do not add a port for anything else** until there is a second system to plug in.
  Postgres has none: services use SQLAlchemy directly.
- **After changing a route or schema**, run `make types` from the root. After changing
  `models.py`, create a migration and read it.
- `make check` must pass. The tests use a real Postgres, never a mocked session.
