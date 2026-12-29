---
name: open-pr
description: Push the current branch and open or update its pull request in this repository. Use when the user asks to open, create or update a PR here.
---

# Open a pull request

Title rules are in [CONTRIBUTING.md](../../../CONTRIBUTING.md#commits-and-pull-requests).

1. **Start clean.** `git status --short`. If work is uncommitted, ask whether it
   belongs here; if so, commit it with `commit-changes`. Never open one from `main`.
2. **Read the whole branch**, not only the last commit:
   `git fetch origin`, `git log origin/main..HEAD` and `git diff origin/main...HEAD`.
3. **Run `make check`**, and `make e2e` if the branch touched sign-in or a whole journey.
   If it fails, stop and use `repair-build`.
4. **Write the body** from [the template](../../../.github/pull_request_template.md)
   into a temporary file. Start with what changes for the person using it. Only
   describe checks you ran, with what you saw. Delete empty sections.
5. **Push and open.** `gh pr view` tells you whether one exists already: then update
   it with `gh pr edit` instead of opening another.

   ```bash
   git push -u origin HEAD
   gh pr create --base main --title "<title>" --body-file <file>
   ```

6. **Wait for CI** with `gh pr checks --watch`. If something fails, use
   `repair-build`.

Never merge, force-push or change the repository's settings. Finish with the link and
the state of the checks.
