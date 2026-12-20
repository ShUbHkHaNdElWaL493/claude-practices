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
  `reviewer` on Sonnet. Claude hands work to them on its own (or ask: "use the explorer agent to…").
  They work in **their own context**, so only their short report enters your conversation.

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
Create one with `/agents` or a file in `~/.claude/agents/<name>.md` (all projects) or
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
Then run `scripts/sync-global.sh` so it is saved in this repo.
