# Web

Only screens. Users, orders and every rule live in `apps/api`. Clerk has the accounts.

- **Talk to the API through `src/lib/api.ts`.** Its types come from FastAPI: after
  changing the API run `make types` from the root, and never edit
  `src/lib/api-schema.ts` by hand.
- **The browser calls `/api/*` on this origin.** `src/routes/api/$.ts` forwards it.
  Code that runs on the server uses `src/lib/api.server.ts`.
- **Clerk only says who is signed in.** `src/start.ts` checks the session, and the server
  passes its token to the API. Ask `getSession()` what to draw, not Clerk's hooks or roles.
- **Hiding a control is not a permission.** The API checks every request.
- `src/routes/` only wires pages; each feature lives in `src/features/<name>/`.
  Screens that need a session go under `src/routes/_app/`.
- `src/components/ui/` is shadcn code. Add what is missing with
  `pnpm dlx shadcn@latest add <name>` instead of writing it.
- `pnpm verify` must pass. Bun does the format, lint, types and unit tests; the app
  itself runs on Node, so do not use `Bun.*` in `src/`. Browser journeys are in
  `tests/e2e`.
- To look at a page in a browser, run `pnpm exec playwright cli` from this folder.
  Use it wherever the `playwright-cli` skill says `playwright-cli`, so everyone gets
  the Playwright version pinned here.
