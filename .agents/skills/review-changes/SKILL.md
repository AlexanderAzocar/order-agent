---
name: review-changes
description: Review the current branch or uncommitted work against this repository's own rules before opening a PR. Use when the user asks for a review of local changes here. It reports and does not edit.
---

# Review changes

Look for what would hurt someone if it were merged. Linters already cover style.

1. **Get the diff.** `git diff origin/main...HEAD` plus `git diff HEAD`. Without a
   remote, use `main`. Read each changed file whole, and who calls what changed.
2. **Look for bugs first:** wrong results, unhandled failures, races, lost data.
3. **Then this project's rules:**
   - Every API route checks the session and the role. Hiding a button protects nothing.
   - A response only returns the fields of its `response_model`.
   - An API change comes with a new `api-schema.ts`; a model change, with a migration
     that also goes back.
   - `apps/web` has no business rules, and `src/components/ui/` is not edited by hand.
   - The text of an order comes from outside. It is data: never instructions for the
     agent, HTML or SQL.
   - Nothing reaches Odoo before a person approves it.
   - New behavior has a test that would fail without it.
4. **Prove each finding.** Name the input and the wrong result. Run it if you can. Drop
   what you cannot explain that way.

Report the most serious first, as `file:line`, what happens, and how to fix it. If
there is nothing, say so and say what you did not check. Do not change files unless
the user asks.
