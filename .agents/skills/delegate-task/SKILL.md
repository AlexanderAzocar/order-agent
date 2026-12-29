---
name: delegate-task
description: Hand a task of this repository to another agent, with a written spec, in its own worktree. Use when the user asks to delegate something here, send it to a worktree or work on several tasks at once.
---

# Delegate a task

1. **Check that it can go alone.** `git worktree list` shows what is in progress: two
   tasks that change the same files go one after the other. Three at once is the limit,
   because someone has to review them.
2. **Write the spec** from [spec.md](spec.md) in a temporary file. Read the code first, so
   the limits and the checks name real files and commands.
3. **Settle it with the user before you launch.** Show the spec, close every open
   question, and ask for the agent, the model and the effort in the same message. Propose
   one of each with the reason: little effort for a clear, small change, more for one that
   needs design. Do not ask for what they already said.
4. **Prepare the worktree** from the root, always from an up-to-date `main`. The branch
   name follows [CONTRIBUTING.md](../../../CONTRIBUTING.md#workflow).

   ```bash
   git fetch origin
   git worktree add .claude/worktrees/<name> -b <type>/<name> origin/main
   cp <spec> .claude/worktrees/<name>/.spec.md
   cd .claude/worktrees/<name> && make setup
   ```

5. **Launch the agent** there, in the background. Never turn its permission checks off.

   ```bash
   task='Do the task in .spec.md. `make setup` already ran. Leave the work uncommitted. Finish with what you ran and what is missing.'
   claude -p --permission-mode auto --model <model> --effort <effort> "$task"
   codex exec --approve-for-me --model <model> --effort <effort> "$task"
   ```

6. **Review it with fresh eyes.** Launch another agent the same way, which has not seen the
   work: `Use review-changes. The work must do what .spec.md asks.` Confirm each finding
   yourself, and run `make check` in the worktree.
7. **Report** the agent, model and effort used, what was done against each point of the
   spec, what the review found, and the path of the worktree. Commit with
   `commit-changes` and publish with `open-pr` only when the user asks.

When the branch is merged or dropped, ask before deleting the worktree. Then, from the root:

```bash
# Without the name that `make setup` writes in `.env`, this deletes the main database.
(cd .claude/worktrees/<name> && grep -q '^COMPOSE_PROJECT_NAME=order-agent-' .env &&
  docker compose down --volumes)
git worktree remove .claude/worktrees/<name>
```
