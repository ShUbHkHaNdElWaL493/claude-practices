# claude_practices

A portable library of Claude Code practices: the global config (`global/.claude`) plus per-stack
workspace templates. The user publishes it on GitHub and installs it on other PCs.

## Layout
- `global/.claude/`: source of truth for `~/.claude` (settings, CLAUDE.md, agents, skills, hooks, status line)
- `templates/<stack>/`: `CLAUDE.md.part`, `.claude/settings.json`, `.claude/hooks/`, `gitignore.part`, `scaffold/`
- `ci/{github,gitlab}/`: `_header.yml` plus one job fragment per stack
- `scripts/`: `install-global.sh`, `sync-global.sh`, `new-workspace.sh`, `add-ci.sh`, `practices.py`, `merge_settings.py`
- `docs/`: capabilities, model guide, how to add a language

## Rules
- Everything must stay portable: no absolute or user paths and no personal data. Use `$HOME`, `$CLAUDE_PROJECT_DIR`
  or script-relative paths. Scripts may depend only on bash and python3 (stdlib).
- Placeholders in templates: `{{PROJECT}}`, `{{PKG}}`, `{{ROS_DISTRO}}`.
- Hooks must exit 0 when their tool is missing.
- After changing templates, test them: `scripts/new-workspace.sh <scratch>/ws <stacks>`, then run that workspace's tests.
- No git activity: the user handles git.
