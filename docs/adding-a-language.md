# Adding a new stack (e.g. Rust)

Each stack is a folder in `templates/` plus two CI fragments. The scripts pick new stacks up
automatically. Ask Claude: *"add a rust stack to claude_practices following docs/adding-a-language.md"*.

## 1. `templates/<stack>/`
| File | Contents |
|---|---|
| `CLAUDE.md.part` | starts with `<!-- stack:<stack> -->`, then `## <Name>` and ≤ 10 lines: install, build, test (whole suite and a single test), lint/format, where code and tests live, and testing conventions |
| `.claude/settings.json` | `permissions.allow` for the stack's build, test and lint commands, plus a `PostToolUse` hook (matcher `Edit\|Write\|MultiEdit`) running `bash "$CLAUDE_PROJECT_DIR/.claude/hooks/format-<stack>.sh"` |
| `.claude/hooks/format-<stack>.sh` | reads `tool_input.file_path` from stdin JSON, filters by extension, formats if the tool exists, **always exits 0** (copy an existing hook) |
| `gitignore.part` | build outputs |
| `scaffold/` | a minimal project **with a real example module and real tests** (normal, edge and error cases) |

Placeholders `{{PROJECT}}` (kebab-case), `{{PKG}}` (snake_case) and `{{ROS_DISTRO}}` work in file contents and paths.

Example for Rust: `cargo build`, `cargo test`, `cargo clippy -- -D warnings`, `cargo fmt`; a hook running
`rustfmt --edition 2021 <file>`; a scaffold with `Cargo.toml`, `src/lib.rs` and `tests/`.

## 2. `ci/github/<stack>.yml` and `ci/gitlab/<stack>.yml`
Job definitions only. GitHub fragments are indented by two spaces, because they sit under `jobs:`.
GitLab jobs use the stages `lint`, `test` or `build`. Copy an existing fragment.

## 3. Test it
```bash
scripts/new-workspace.sh /tmp/ws-<stack> <stack>
cd /tmp/ws-<stack> && <run its tests>
scripts/add-ci.sh /tmp/ws-<stack> github && scripts/add-ci.sh /tmp/ws-<stack> gitlab
```
Add the stack to the table in README.md.

## Non-code tools (e.g. CAD)
A "stack" doesn't have to be a programming language. For a CAD workspace it could be a CLAUDE.md.part
with file conventions (naming, units, export formats), permissions for CLI tools (e.g. FreeCAD's
`freecadcmd`, OpenSCAD), a hook that validates or exports models, and an MCP server if the tool has one.
