# Order Agent

Restaurants send their orders to a distributor as free text: typos,
abbreviations, half-named products. This project turns those messages into sales
orders in the distributor's ERP, and a person approves each one before it is
registered.

> **Status: foundations.** Sign-in, users and roles work. The agent and the ERP
> adapters are not built yet.

| App                    | Stack                                     | Role                                                  |
| ---------------------- | ----------------------------------------- | ----------------------------------------------------- |
| [`apps/api`](apps/api) | Python 3.14, FastAPI, SQLAlchemy, Alembic | Everything that is not a screen: users, orders, agent |
| [`apps/web`](apps/web) | TypeScript, TanStack Start, Tailwind      | The panel where a person reviews and approves         |

```mermaid
flowchart LR
  Browser -->|/api/*| Web[Web server] --> API[FastAPI] --> Postgres
```

The browser only talks to the web, which forwards `/api/*` to FastAPI. The web's
TypeScript types are generated from the API, so the two cannot drift apart.

The API is hexagonal: the rules sit in the middle and know nothing about FastAPI or
Postgres. Each ERP will be an adapter behind the same contract, so changing systems
means writing an adapter, not touching the order rules. The first two will be Odoo and a
local one, which keeps the orders in this project's own database so anyone can try it
without an ERP. The folders and their rules are in [`apps/api/AGENTS.md`](apps/api/AGENTS.md).

## Run it

Needs Docker, [uv](https://docs.astral.sh/uv/), Node 22 and pnpm 10.

```bash
make setup   # first time only
make dev     # web on http://localhost:3000, API on http://localhost:8000/docs
```

Sign in with `demo@example.com` / `order-agent-demo`, a user that only exists in
the local seed.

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

## Agent skills

The project is built with coding agents, and the skills they use ship with it.
Claude Code and Codex read the same files: they live in
[`.agents/skills`](.agents/skills), and `.claude/skills` is a link to that folder.

Six were written for this project, for delegating, commits, reviews, pull requests,
failing checks and security: see [CONTRIBUTING.md](CONTRIBUTING.md#working-with-an-agent).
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
