# Choosing a model

| Model | Relative cost/speed | Use it for |
|---|---|---|
| **Haiku** | cheapest, fastest | searches, reading logs, running tests, renames, boilerplate, simple scripts, summaries |
| **Sonnet** | mid | everyday coding: features, fixes, tests, refactors in a few files |
| **Opus** | most expensive, strongest | architecture and planning, hard debugging, large or subtle refactors, unfamiliar domains |

## How this setup applies it automatically
- **`opusplan`** (the global default): Opus while you are in **plan mode**, Sonnet once you approve and
  it starts editing. You get Opus reasoning where it matters and Sonnet prices for the bulk of the tokens.
- **Subagents pinned to models**: `explorer` and `test-runner` run on Haiku, `test-writer` and
  `reviewer` on Sonnet. Only their short report enters your conversation, but every agent start costs
  ~10–20k tokens of setup, so they pay off for big searches and long test output, not for one grep.

## Switching by hand
- `/model` opens the picker; `/model haiku`, `/model sonnet`, `/model opus`, `/model opusplan`.
- Start a session on a model: `claude --model sonnet`.
- One-off cheap jobs from the shell: `claude -p --model haiku "summarize CHANGELOG.md"`.
- Fast mode (`/fast`) makes output faster on models that support it.
- Effort/thinking: lower effort spends fewer reasoning tokens on easy work; raise it for hard problems (`/config`).

## Rules of thumb
- Use plan mode when the task is unclear or touches many files; otherwise just ask Sonnet directly.
- If Sonnet goes round in circles twice on a bug, switch to Opus rather than retrying.
- Don't use Opus for mechanical edits: describe the pattern once and let Sonnet or Haiku apply it.
- Watch `ctx %` and `$` in the status line. `/cost` and `/usage` show the details.

## Your own agents
Create one in this repo at `global/.claude/agents/<name>.md` (all projects, then `./install.sh`) or
`.claude/agents/<name>.md` (one project):
```markdown
---
name: doc-updater
description: Updates README/docs after code changes. Use after features land.
tools: Read, Grep, Glob, Edit
model: haiku
---
Instructions…
```
