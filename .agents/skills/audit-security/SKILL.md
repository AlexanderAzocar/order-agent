---
name: audit-security
description: Check this repository for vulnerable dependencies and leaked secrets, and fix what has a fix. Use when a security check or Dependabot complains, before publishing, or when the user asks for a security check here.
---

# Audit security

1. **Look.** From the root:

   ```bash
   (cd apps/web && pnpm audit --prod --audit-level=high)   # CI requires it
   (cd apps/site && pnpm audit --prod --audit-level=high)  # the same for the page
   (cd apps/web && pnpm audit)                             # also development tools
   (cd apps/api && uv audit --locked)
   gitleaks git . --redact                                 # CI requires it
   gitleaks dir . --redact                                 # also ignored files, like .env
   ```

   If `gitleaks` is not installed, use the Docker image in `.github/workflows/ci.yml`.

2. **Decide if it matters here.** Say which package brings it, whether it runs in
   production, and whether our code reaches the vulnerable part.
3. **Fix with the smallest step that works:**
   1. Update the package that brings it: `pnpm update <package>`, or
      `uv lock --upgrade-package <package>` and `uv sync`.
   2. If its owner has not updated yet, add an entry to `pnpm.overrides` in
      the `package.json` of that app, and say when it can go.
   3. A new major version: read its changelog and ask first.
4. **A leaked secret is already lost.** Ask the user to revoke it now. Deleting the
   line does not help, because git keeps it. Never print the value. One that is only in an
   ignored `.env`, and that git never had, has not leaked.
5. **Run the audit again, then `make check`.**

Report what was fixed, and what is left with its reason. Never silence an advisory to
make the check pass, and never run `pnpm audit --fix` without reading what it changes.
