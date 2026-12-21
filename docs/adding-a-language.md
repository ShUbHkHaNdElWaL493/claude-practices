# Adding a new stack (e.g. Rust)

A stack is a folder in `templates/` plus two workflow fragments; the scripts pick it up automatically.
Ask Claude: *"add a rust stack to claude_practices following docs/adding-a-language.md"*.

## 1. `templates/<stack>/`
| File | Contents |
|---|---|
| `stack.json` | `tools` (cmd, needed_for, required, install), `checks` (name, cmd, needs: **the same commands as CI**, with quiet flags so passing runs print little), `source_globs` (files that mean "this project already has code for the stack"), `mandatory_tests` (keep to a smoke test: a `path` glob, or a `checker` implemented in `scripts/practices.py`), `config_checks` (file + `contains`/`json_keys` + hint). For ROS-style stacks, `"ros": true` sources `/opt/ros/<distro>/setup.bash` before each check |
| `CLAUDE.md.part` | starts with `<!-- stack:<stack> -->`, then `## <Name>` and ≤ 10 lines: install, build, test (whole suite and a single test), lint/format, layout, testing and naming notes |
| `.claude/settings.json` | `permissions.allow` for the stack's build, test and lint commands, plus a `PostToolUse` hook (`Edit\|Write\|MultiEdit`) running `bash "$CLAUDE_PROJECT_DIR/.claude/hooks/<name>.sh"` |
| `.claude/hooks/<name>.sh` | reads `tool_input.file_path` from the stdin JSON, filters by extension, **formats only** (no auto-fix that can delete code) or validates; exit 0 when the tool is missing, exit 2 (stderr) only to report a real problem |
| `.claude/skills/<name>/SKILL.md` | optional: detailed practices, loaded only when relevant (see `templates/ros`) |
| `gitignore.part` | build outputs |
| `scaffold/` | config files and **mandatory tests that work on any project of this kind** (added if missing) |
| `example/` | a small example module with **2–3 tests** (main behaviour and one error case), following the naming convention; added only to projects with no code for the stack |

Placeholders: `{{PROJECT}}` (kebab-case), `{{PKG}}` (snake_case), `{{PY_PKG}}`, `{{ROS_DISTRO}}`, in contents and paths.

Example for Rust:
- checks: `cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo test`
- naming: Rust's own lints require snake_case functions, so document the exception in `CLAUDE.md.part`
- hook: `rustfmt`
- mandatory test: `tests/smoke.rs`

## 2. `workflows/github/<stack>.yml` and `workflows/gitlab/<stack>.yml`
Job definitions only, running the same commands as `checks`. GitHub fragments are indented by two
spaces, because they sit under `jobs:`. GitLab jobs use the stages `lint`, `test` or `build`.

## 3. Test it
```bash
mkdir -p /tmp/ws-new && cd /tmp/ws-new
~/.claude/practices/scripts/setup.sh <stack>      # fresh project
~/.claude/practices/scripts/check.sh               # must pass
# then try an existing project of that kind: nothing overwritten, gaps reported
~/.claude/practices/scripts/add-workflow.sh github
```
Add the stack to the table in docs/capabilities.md.

## Non-code tools (e.g. CAD)
A stack doesn't have to be a language. For CAD it could be:
- a `CLAUDE.md.part` with file conventions (naming, units, export formats)
- checks that run a headless CLI (e.g. `freecadcmd` or `openscad` exporting each model)
- a hook that validates edited model files
- an MCP server, if the tool has one
