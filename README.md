# Claude Code practices

A portable setup for Claude Code that you can carry between machines:

- **Global config**: the model strategy, permissions (Claude does no git activity unless you ask),
  your naming convention, token-saving rules, subagents pinned to cheap models, a status line and notifications.
- **Workspace stacks** for **Python**, **JS/TS**, **C++**, **ROS 2** and **Docker**, which can be combined.
  `/setup` adds them to a new *or existing* project, creating only files that are missing.
- **Local CI** (`/check`): the same lint, format, build and test commands as the CI jobs, run before work is called done and before every commit.
- **CI on demand** (`/add-workflow`): GitHub Actions or GitLab CI for the workspace's stacks.

## Set up on a new PC
```bash
git clone <your-repo-url> <clone-dir>   # any folder; keep it in place after installing
cd <clone-dir>
./install.sh --dry-run    # preview the changes
./install.sh              # links ~/.claude/practices -> <clone-dir>
```
After installing, use the repo through `~/.claude/practices`. If you move the clone, run `./install.sh` again.
Only bash and python3 are required. The installer also sets up the **linters** the stacks use:
- **ruff** and **hadolint** go into `~/.local/bin` (no sudo; ruff through `uv tool` when uv is installed,
  otherwise checksum-verified GitHub releases).
- **clang-format**, **clang-tidy** and, when ROS is installed, **check_urdf** and **xacro** come from apt/brew.
  The installer asks before running `sudo apt-get install` (only when you run it yourself in a terminal);
  otherwise it prints the command.
- eslint, prettier and typescript are per-project dev dependencies (`npm install`).

Skip all of it with `--no-tools`.
This repo is the source of truth: `install.sh` overwrites the files it manages in `~/.claude` (backing
up the old ones to `~/.claude/backups/`), removes files that were deleted from the repo, and links
`~/.claude/practices` to this repo. Your other files in `~/.claude` are never touched.
**Edit the config here, then run `./install.sh` again.**

## How the layers stack
```
~/.claude/CLAUDE.md + settings.json        global: git, tests, /check, naming, tools, tokens
  └─ <project>/CLAUDE.md                   base section + one section per stack (python, ros, ...)
     <project>/.claude/settings.json       stack permissions + format/validate hooks (added to global)
     <project>/.claude/skills/             stack skills loaded only when needed (e.g. ros-dev)
     <project>/CLAUDE.local.md             your personal notes (gitignored)
```
Claude Code combines these automatically: permission lists and hooks add up, and project rules add to the global ones.

## Using it in a project
```text
cd ~/code/my-robot && claude
/setup ros python docker      # stacks combine; run it again later to add another stack
/check                        # local CI: PASS / FAIL / SKIPPED (with install commands)
/add-workflow github          # once the repo is hosted (or gitlab)
/commit                       # only when you type it: runs /check first, never pushes
```
**Existing projects:** `/setup` never overwrites anything. Example code is added only to stacks with
no code yet. The report lists:
- config to complete in your existing files (e.g. the pytest/ruff sections in pyproject.toml)
- mandatory tests that are missing
- tools that aren't installed (with install commands; nothing is installed for you)

Claude then reads your existing tests, adds only the missing mandatory tests and config, and runs /check.

| Stack | Mandatory tests | Example (empty projects only) | Checks (`/check` = CI) | Edit hook |
|---|---|---|---|---|
| `python` | import smoke test of every module | `movingAverage` + pytest suite | uv sync, ruff lint/format, pytest | ruff |
| `js-ts` | every `src/` module loads | `clampValue`, `RangeLimiter` + vitest | eslint (incl. naming), tsc, vitest, build | prettier + eslint |
| `cpp` | GoogleTest target in ctest | `RunningStats` + gtest | clang-format, cmake build, ctest, clang-tidy (incl. naming) | clang-format |
| `ros` | per package: ament lint, unit tests, a launch test per node | package as `ros2 pkg create` makes it | colcon build/test, clang-format, clang-tidy, XML/YAML/URDF/xacro | clang-format, XML/YAML validation |
| `docker` | build, non-root, smoke command | Dockerfile, compose, entrypoint | hadolint, container smoke test | hadolint |

## Naming convention
`my_variable` · `myFunction` · `MyClass` · `UPPER_SNAKE` constants and enum values; members are named like
variables. It's in the global CLAUDE.md, and enforced by **eslint** (JS/TS) and **clang-tidy** (C++, ROS C++).
Python has no linter rule for this style, so Claude follows it by convention. Exceptions are names a
framework requires (`main`, `setUp`, `generate_launch_description`, pytest's `test` prefix as in
`testParsesInput`) and ROS names (packages, nodes, topics, params, frames: snake_case).

## What gets installed globally
| Item | Purpose |
|---|---|
| `model: opusplan` | Opus while planning (Shift+Tab → plan mode), Sonnet while writing code |
| agent `explorer` (Haiku) | codebase searches; returns `file:line` answers, not file dumps |
| agent `test-runner` (Haiku) | runs /check or tests; returns only the failures and the tools that are missing |
| agent `test-writer` (Sonnet) | writes meaningful tests in the project's framework and naming style |
| agent `reviewer` (Sonnet) | reviews the diff (bugs, tests, naming) before you commit |
| `/setup`, `/check`, `/add-workflow`, `/commit` | the workflow above |
| permissions | read-only commands run freely; git writes, package installs (pip/uv add, apt) and docker rm/prune/compose ask; secrets, `sudo` and `rm -rf /` or `~` are denied. In auto mode, `rm`, `npm install` and `docker run` are left to the auto-mode check |
| status line, notification hook | model · context % · cost · branch; a desktop notification when Claude is waiting |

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
