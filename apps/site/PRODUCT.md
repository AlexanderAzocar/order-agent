# Product

<!-- impeccable:product-schema 1 -->

The public page of Order Agent. The app itself is in `apps/web` and has its own look.

## Platform

web

## Users

Technical people who hire: engineering leads, CTOs and technical recruiters. They open it
from a portfolio, give it a minute or two, and want to know how this developer works with
agents and whether it is true. Write for them, with the exact term and no analogies.

## Product Purpose

It tells how the author improves the harness of the coding agents that build Order Agent
(AGENTS.md, skills, tests, CI and worktrees) and measures if it helps. The author
directs and the agents build. It works when the reader understands that in
a minute and goes on to read the code on GitHub.

## Positioning

Each improvement links to the pull request that made it, and the numbers of every week
are published whether they get better or not.

## Capabilities and Constraints

- In English at `/order-agent/` and in Spanish at `/order-agent/es/`, with a switch
  between them. English opens first. Both say the same.
- Static, on GitHub Pages, with no JavaScript. It has to read well without animations.
- It works in light and dark, following the reader's computer.
- The weekly numbers come from `src/data/weeks.json`. A script adds each week. Before it
  goes out, the author reads it and says what changed in `summary`, in one sentence and in
  both languages: the build fails without it. There may be no week yet, or many.
- The agent that reads the orders is not built yet. The page says so.

## Evidence on Hand

- Coding agents, such as Claude Code and Codex, build the whole project. The author keeps
  control: they define the architecture and the limits, review the result and measure the
  agents with evals (the two below).
- Codex: commit `7b2b7ad` says it made the change that tried the skill to delegate a task,
  and Claude reviewed it. The other commits only name Claude.
- Commit `e994654` and pull requests 4, 6, 8 and 9 of the repository.
- With skills, an agent's tests caught 8 of 8 broken points; without them, 7 of 8. It was
  one run of each, so it is a hint and not a proof.
- The six skills went from 1768 to 1043 words without their frontmatter, because they
  repeated what an agent already sees in the code and in `AGENTS.md`. The tests caught the
  34 faults planted with both versions, in three tasks.
- The page opens with a quote from OpenAI's _Harness engineering_ (11 February 2026), and
  the step about evals has one from Anthropic's _Demystifying evals for AI agents_
  (9 January 2026). In English their words are exact. In Spanish the page says they are translations. Neither
  company has anything to do with this project: do not suggest it.
- There are no clients, testimonials or production users. Do not suggest there are.

## Product Principles

1. Show the proof next to the claim.
2. Say what is not known or not done yet.
3. Use the exact technical term, and the same one everywhere: skill, prompt, tool call,
   eval. No analogies, and no explaining what an engineer already knows.
4. Keep the two kinds of numbers apart: the evals measure quality, and telemetry what the
   work costs and how often a tool fails.
5. Never publish messages, commands, or names from other projects.

## Accessibility & Inclusion

WCAG 2.2 AA. Motion only for people who have not asked for less.
