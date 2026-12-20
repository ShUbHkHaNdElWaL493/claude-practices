# Claude Code capabilities: what helps and when

## Context and memory: the biggest token levers
| Feature | What it is | Tip |
|---|---|---|
| `CLAUDE.md` | Instructions loaded into **every** turn: `~/.claude/CLAUDE.md` (all projects), `./CLAUDE.md` (project, shared), `CLAUDE.local.md` (project, personal), and `CLAUDE.md` in subfolders (loaded when Claude works there) | Keep it short: commands and conventions. `/memory` edits it; `/init` drafts one from an existing codebase |
| `@file` mentions | Attach a file or folder directly to your prompt | Cheaper than letting Claude search for it |
| `/clear` | Fresh conversation | Use it between unrelated tasks |
| `/compact [focus]` | Summarizes the conversation so far | Use it before the context fills up; give a focus |
| `/context` | Shows what is using the context window | Spot heavy MCP servers, big CLAUDE.md files, etc. |
| `/cost`, `/usage` | Session cost and plan usage | |
| Auto memory | Claude saves durable facts about you and your projects | Ask "remember that…" |
| `--continue`, `/resume` | Pick up a previous session | Avoids re-explaining |

## Modes and control
- **Plan mode** (Shift+Tab cycles normal → auto-accept edits → plan): read-only research plus a plan you approve.
- **Esc** stops Claude; **Esc Esc** / `/rewind` rolls the code and conversation back to a checkpoint.
- **Permissions** (`/permissions`): allow, ask or deny rules for tools and commands. `/fewer-permission-prompts`
  suggests an allowlist from your history.
- **`!` prefix** runs a shell command yourself, with its output added to the context.

## Models
See [model-guide.md](model-guide.md). The short version: `opusplan` plus Haiku and Sonnet subagents.

## Extending Claude Code
| Feature | Where | Use it for |
|---|---|---|
| **Subagents** | `~/.claude/agents/`, `.claude/agents/` (`/agents`) | Specialised helpers with their own model, tools and context. Keeps the main context clean |
| **Skills / slash commands** | `~/.claude/skills/<name>/SKILL.md`, `.claude/skills/` | Reusable workflows (`/setup`, `/check`, `/commit`). Loaded only when used, so cheaper than putting them in CLAUDE.md |
| **Hooks** | `settings.json` → `hooks` (`/hooks`) | Things that must happen every time: format on edit, block dangerous commands, notify. Enforced by the tool itself, not by Claude remembering |
| **MCP servers** | `claude mcp add …` (`/mcp`) | Connect GitHub, GitLab, databases, browsers, Figma, Slack… Each adds tool definitions to the context, so add only what you use, preferably per project (`.mcp.json`) |
| **Plugins** | `/plugin` | Install bundles of skills, agents, hooks and MCP servers from marketplaces, or share your own |
| **Output styles** | `/output-style` | Change how Claude responds (e.g. explanatory or learning modes) |
| **Status line** | `settings.json` → `statusLine` | Always-visible model, context and cost |

## Built-in commands worth knowing
`/init` · `/code-review` (finds bugs in your diff) · `/simplify` (cleanup) · `/security-review` ·
`/loop` (repeat a prompt on an interval) · `/schedule` (cloud cron agents) · `/config` · `/doctor`
(diagnose installation problems) · `/help`.

## Running Claude outside the chat
- **Headless**: `claude -p "prompt"` in scripts. Add `--output-format json` and `--model haiku` for cheap automation.
- **Git worktrees**: `claude --worktree` runs parallel sessions on separate branches without them conflicting.
- **CI**: Claude GitHub App / GitHub Actions (`/install-github-app`) for PR reviews and fixes from issue comments.
- **IDE**: VS Code and JetBrains extensions show diffs and selections, and share diagnostics with Claude.
- **Other surfaces**: desktop app, web (claude.ai/code), mobile; start remote sessions and pick them up locally.

## Security defaults in this setup
- `.env*`, keys, `~/.ssh` and credentials are denied for reading; `sudo` is denied.
- Git commands that change state, `gh`/`glab`, pip/uv/pnpm/apt installs and `docker rm/rmi/prune/compose up/down` always ask. `rm`, `npm install` and `docker run` are left to auto mode's check (catastrophic `rm -rf` is denied).
- Project-level `.claude/settings.local.json` and `CLAUDE.local.md` are gitignored, for personal overrides.
