# claude_practices

A portable library of Claude Code practices: the global config (`global/.claude`, installed to
`~/.claude` by `./install.sh`) plus per-stack workspace templates used by /setup, /check and /add-workflow.
The user publishes it on GitHub and installs it on other PCs. This repo is the only place the config is edited.

## Layout
- `global/.claude/`: source of truth for `~/.claude` (settings, CLAUDE.md, agents, skills, hooks, status line)
- `templates/<stack>/`:
  - `stack.json` (tools, checks, source_globs, mandatory_tests, config_checks)
  - `CLAUDE.md.part`, `.claude/settings.json`, `.claude/hooks/`, `.claude/skills/`, `gitignore.part`
  - `scaffold/` (config plus mandatory tests, created if missing) and `example/` (sample code, only when the stack has no code yet)
- `workflows/{github,gitlab}/`: `_header.yml` plus one job fragment per stack, using the same commands as the `checks` in stack.json
- `scripts/`: `setup.sh`, `check.sh`, `add-workflow.sh` → `practices.py`; `merge_settings.py`
- `docs/`: capabilities, model guide, how to add a stack

## Rules
- Keep everything portable: no absolute or user paths and no personal data. Use `$HOME`, `~/.claude/practices`,
  `$CLAUDE_PROJECT_DIR` or script-relative paths. Scripts may depend only on bash and python3 (stdlib).
- Placeholders in templates: `{{PROJECT}}`, `{{PKG}}`, `{{PY_PKG}}`, `{{ROS_DISTRO}}`.
- Hooks must exit 0 when their tool is missing (exit 2 only to report a real problem in the edited file).
- `checks` in stack.json and the workflow fragments must stay in step.
- Follow the naming convention in our own scripts too (`my_variable`, `myFunction`, `MyClass`, `UPPER_SNAKE`).
- After changing templates, test them in a scratch folder: `cd <scratch> && scripts/setup.sh <stacks> && scripts/check.sh`,
  for a fresh folder and for an existing project.
- No git activity: the user handles git.
