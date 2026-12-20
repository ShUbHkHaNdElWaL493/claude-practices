# Claude Code practices

A portable setup for Claude Code that you can carry between machines:

- **Global config**: model strategy, permissions (Claude does no git activity unless asked), token-saving
  rules, subagents pinned to cheap models, a status line and notifications.
- **Workspace templates** for **Python**, **JS/TS**, **C++/ROS 2** and **Docker**, which can be combined.
  Each comes with a short CLAUDE.md, its own permissions, a format-on-edit hook and a **working test scaffold**.
- **CI on demand**: GitHub Actions or GitLab CI for the workspace's stacks, added once the repo is hosted.

## Set up on a new PC
```bash
git clone <your-repo-url> ~/Documents/claude_practices
cd ~/Documents/claude_practices
./scripts/install-global.sh        # use --dry-run first to preview the changes
```
You need bash and python3. The installer lists the optional tools (uv, node, clang-format, colcon,
docker, hadolint) and how to install them. It backs up any file it replaces to `~/.claude/backups/`,
merges `settings.json` with what is already there, and links `~/.claude/practices` to this repo.

Changed your global config inside Claude Code (with `/config`, `/agents` or by editing `~/.claude`)?
Run `./scripts/sync-global.sh`, then review it with `git diff` and commit.

## New workspace
In Claude Code: `/new-workspace ~/code/my-robot python cpp-ros docker`
Or in a shell: `scripts/new-workspace.sh ~/code/my-robot python cpp-ros docker`

| Stack | Test scaffold | Format/lint hook |
|---|---|---|
| `python` | pytest (fixtures, parametrize, error cases), uv, ruff | ruff check --fix + format |
| `js-ts` | vitest + TypeScript strict + eslint + prettier | prettier + eslint --fix |
| `cpp-ros` | ROS 2 ament_cmake package: gtest unit tests + a launch_testing node test | clang-format |
| `docker` | container smoke test (build, healthcheck, non-root) | hadolint |

Running it again on the same directory with a new stack **adds** that stack. Your files are never
overwritten: a template that conflicts with an existing file is written as `*.new`. The script never
runs git.

When the repo is hosted: `/add-ci github` or `/add-ci gitlab` (or `scripts/add-ci.sh <dir> github|gitlab`).

## What gets installed globally
| Item | Purpose |
|---|---|
| `model: opusplan` | Opus while planning (Shift+Tab → plan mode), Sonnet while writing code |
| agent `explorer` (Haiku) | codebase searches; returns `file:line` answers, not file dumps |
| agent `test-runner` (Haiku) | runs tests and lint, returns only the failures |
| agent `test-writer` (Sonnet) | writes meaningful tests in the project's framework |
| agent `reviewer` (Sonnet) | reviews the diff before you commit |
| `/new-workspace`, `/add-ci` | scaffold workspaces and CI |
| `/commit` | only when *you* type it: a reviewed, conventional commit (never pushes) |
| permissions | read-only commands run freely; git writes, installs, `rm` and `docker run` ask; secrets and `sudo` are denied |
| status line | model · context % · session cost · dir (branch) |
| notification hook | desktop notification when Claude is waiting for you |

## Daily habits that save the most tokens
1. **`/clear` between unrelated tasks.** Old conversation is sent again with every message.
2. **`/compact <focus>`** in a long task, before the context gets full (watch `ctx %` in the status line).
3. **Plan mode (Shift+Tab) for anything that touches several files:** you approve before tokens go into code.
4. **Be specific:** name the files, functions and expected behaviour. `@path/to/file` attaches a file directly.
5. Let the **Haiku agents** do searching and test runs; their output never fills your main context.
6. Keep each CLAUDE.md short; it is paid for on every turn. Check with `/context`.
7. `/model haiku` for trivial chores, `/model opus` for a hard bug; `/model opusplan` to go back.
8. Press `Esc` to stop a wrong direction early. `Esc Esc` / `/rewind` undoes back to an earlier point.

More: [docs/capabilities.md](docs/capabilities.md) · [docs/model-guide.md](docs/model-guide.md) ·
[docs/adding-a-language.md](docs/adding-a-language.md)
