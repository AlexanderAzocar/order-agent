---
name: commit-changes
description: Commit work in this repository following its own rules. Use when the user asks to commit, save the changes in git, or write a commit message here.
---

# Commit changes

The format is in [CONTRIBUTING.md](../../../CONTRIBUTING.md#commits-and-pull-requests).
Read it first: this skill only covers how to get there.

1. **Look at everything.** `git status --short`, `git diff` and `git diff --staged`.
   If the user already staged something, commit only that.
2. **Check the branch.** On `main`, create one first (`feat/…`, `fix/…`), unless the
   repository has no commits yet or the user asked for `main`.
3. **Stop on anything that must not be published:** `.env` files, keys, tokens, or
   orders and customers that look real. Name the file and ask. Never print the value.
4. **Group by reason.** One commit is one change someone could revert alone. A test
   goes with the code it covers; generated files go with what generated them.
5. **Stage by path**, never `git add -A`, and read `git diff --staged` before you
   commit.
6. **Commit** with one `-m` per paragraph. If a hook fails, fix the cause and commit
   again. Never use `--no-verify`.

Finish with `git log --oneline` of the new commits and say what was left out. Do not
push: `open-pr` does that.
