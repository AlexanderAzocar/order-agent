# Order Agent

Restaurants send their orders to a distributor as free text: typos,
abbreviations, half-named products. This project turns those messages into sales
orders in the distributor's ERP, and a person approves each one before it is
registered.

> **Status: foundations.** Sign-in, invitations and roles work. The agent and the ERP
> adapters are not built yet.

| App                      | Stack                                     | Role                                                  |
| ------------------------ | ----------------------------------------- | ----------------------------------------------------- |
| [`apps/api`](apps/api)   | Python 3.14, FastAPI, SQLAlchemy, Alembic | Everything that is not a screen: users, orders, agent |
| [`apps/web`](apps/web)   | TypeScript, TanStack Start, Tailwind      | The panel where a person reviews and approves         |
| [`apps/site`](apps/site) | Astro, Tailwind                           | The public page that tells how this is built          |

```mermaid
flowchart LR
  Browser -->|/api/*| Web[Web server] --> API[FastAPI] --> Postgres
  Browser -->|sign-in| Clerk
  API -->|invitations| Clerk
```

The browser only talks to the web, which forwards `/api/*` to FastAPI. The web's
TypeScript types are generated from the API, so the two cannot drift apart.

[Clerk](https://clerk.com) knows who a person is: passwords, recovery and second factor.
What they may do is in our own Postgres, read on every request. So an account alone opens
nothing, and removing someone's access works at once.

The API is hexagonal: the rules sit in the middle and know nothing about FastAPI or
Postgres. Each ERP will be an adapter behind the same contract, so changing systems
means writing an adapter, not touching the order rules. The first two will be Odoo and a
local one, which keeps the orders in this project's own database so anyone can try it
without an ERP. The folders and their rules are in [`apps/api/AGENTS.md`](apps/api/AGENTS.md).

## How it is built

Coding agents such as Claude Code and Codex build this project, inside the architecture and
the limits that its author defines. Their instructions and skills are in
[`AGENTS.md`](AGENTS.md) and [`.agents/skills`](.agents/skills), and they are measured when
they change. [`apps/site`](apps/site) is a page that tells how they grew. It is
not published yet: `make dev-site` opens it.

## Run it

Needs Docker, [uv](https://docs.astral.sh/uv/), Node 22, pnpm 10 and a free
[Clerk](https://dashboard.clerk.com) application with email and password.

```bash
make setup   # the first time it stops to ask for the Clerk keys
make dev     # web on http://localhost:3000, API on http://localhost:8000/docs
```

`make setup` creates `apps/api/.env` and `apps/web/.env`. Write there the development
keys, from the **API keys** page of your Clerk application, and run it again.

Sign in with `demo+clerk_test@example.com` / `order-agent-demo`. The setup creates that
user in your own Clerk application, and refuses to do it with production keys. If Clerk
asks for a code, it is `424242`.

| Command      | What it does                                               |
| ------------ | ---------------------------------------------------------- |
| `make fmt`   | Formats both apps                                          |
| `make lint`  | Finds mistakes and type errors                             |
| `make test`  | Runs the tests                                             |
| `make check` | All of the above plus the build, without changing any file |
| `make e2e`   | Tests both apps together in a real browser                 |
| `make types` | Regenerates the web's types after an API change            |

The web is checked with [Bun](https://bun.com) and the API with
[Ruff](https://docs.astral.sh/ruff/), mypy and pytest. The setup installs them all.
Bun only runs those checks: the web itself runs on Node.

### On a real site

Use the production keys of your Clerk application, and set `WEB_URL` to the address of the
site. Then, in Clerk:

1. **Access mode:** choose **Invite-only**, so nobody creates an account without an
   invitation.
2. **User model:** turn off **Allow users to delete their accounts**, or the only admin
   could leave the site without one.
3. **Webhooks:** add an endpoint to `https://<your site>/api/webhooks/accounts` with the
   events `user.updated` and `user.deleted`. Write its signing secret in
   `CLERK_WEBHOOK_SIGNING_SECRET`, for the API. This is how a new email or a deleted account
   reaches our database.

Where the API runs, create the first admin. The same command helps if none is left:

```bash
python -m order_agent.make_admin ana@example.com "Ana Ruiz"
```

The webhook is optional on your computer. To try it, `npx clerk@latest webhooks listen
--forward-to http://localhost:3000/api/webhooks/accounts` gives you an address for step 3.

## Agent skills

The project is built with coding agents, and the skills they use ship with it.
Claude Code and Codex read the same files: they live in
[`.agents/skills`](.agents/skills), and `.claude/skills` is a link to that folder.

Twelve were written for this project, for delegating, each layer of the API and its
tests, commits, reviews, pull requests, failing checks and security: see
[CONTRIBUTING.md](CONTRIBUTING.md#working-with-an-agent).
The rest come from others:

| Skill                                                                        | What it is for here                                      |
| ---------------------------------------------------------------------------- | -------------------------------------------------------- |
| [`impeccable`](https://github.com/pbakaus/impeccable)                        | Designs and critiques whole screens                      |
| [`emil-design-eng`](https://github.com/emilkowalski/skills)                  | Polishes components, and decides what should not animate |
| [`break-ui`](https://github.com/emilkowalski/skills)                         | Tests a screen with the worst realistic data             |
| [`modern-web-guidance`](https://github.com/GoogleChrome/modern-web-guidance) | Current web practices: forms, accessibility, performance |
| [`playwright-cli`](https://github.com/microsoft/playwright-cli)              | Opens the app in a real browser to check a change        |
| [`find-skills`](https://github.com/vercel-labs/skills)                       | Looks for new skills                                     |

Impeccable can also check every UI edit through a hook. It is off by default; turn
it on with `/impeccable hooks on`.

Those belong to their authors, and their licenses are in
[`.agents/licenses`](.agents/licenses). Only `playwright-cli` was changed, to run the
Playwright version pinned in this repository.

## License

[MIT](LICENSE), except the third-party skills, which keep their own.
