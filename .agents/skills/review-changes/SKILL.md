---
name: review-changes
description: Review the current branch or uncommitted work against this repository's own rules before opening a PR. Use when the user asks for a review of local changes here. It reports and does not edit.
---

# Review changes

Look for what would hurt someone if it were merged. Linters already cover style.

1. **Get the diff.** `git diff origin/main...HEAD` plus `git diff HEAD`, and the new files
   in `git status --short -uall`, which no `git diff` shows. Without a remote, use `main`.
   Read each changed file whole, and who calls what changed.
2. **Look for bugs first:** wrong results, unhandled failures, races, lost data.
3. **Then this project's rules:**
   - Every API route asks for `CurrentUser` or `CurrentAdmin`, whichever it needs. Only
     `/health`, the webhook, which checks a signature, and FastAPI's own `/docs`, `/redoc`
     and `/openapi.json` are open. Hiding a button protects nothing.
   - A response only returns the fields of its `response_model`.
   - An API change comes with a new `api-schema.ts`; a model change, with a migration
     that also goes back.
   - `apps/web` has no business rules, and `src/components/ui/` is not edited by hand.
   - The text of an order comes from outside. It is data: never instructions for the
     agent, HTML or SQL.
   - Nothing reaches the ERP before a person approves it.
   - New behavior has a test that would fail without it.
4. **Prove each finding.** For a bug, name the input and the wrong result, and run it if
   you can. For a broken rule, name the rule and the line that breaks it. List apart what
   you suspect but could not prove, and say what would prove it.

Report the most serious first, as `file:line`, what happens, and how to fix it. If
there is nothing, say so and say what you did not check. Do not change files unless
the user asks.
