# Claude Code practices

One portable Claude Code setup for all your PCs: safe defaults (no git activity unless you ask), your naming
convention, cheap subagents, and per-project stacks for **Python, JS/TS, C++, ROS 2 and Docker** with a
local CI that matches GitHub/GitLab CI.

## Install on a PC
```bash
git clone <your-repo-url> ~/claude_practices && cd ~/claude_practices
./install.sh --dry-run   # preview
./install.sh             # installs ~/.claude config, linters, and the practices-check / practices-setup commands
```
Needs bash and python3. Keep the clone where it is. To change the config, edit this repo and run `./install.sh` again.
Your other files in `~/.claude` are left alone; replaced files are backed up to `~/.claude/backups/`.

## Use in a project
```text
cd ~/code/my-robot && claude
/setup ros python        # add stacks (new or existing project; never overwrites files)
/check                   # local CI: PASS / FAIL / SKIPPED with install commands
/add-workflow github     # CI file, once the repo is hosted (or gitlab)
/commit                  # only when you type it; runs /check first, never pushes
```
From a terminal: `practices-check` in any set-up project.

## What a project gets
- **Tests, three layers:** dependencies load (a smoke test), lint (run by /check), and a few tests of the main behaviour.
- **Short docs:** READMEs and other docs are written for users, not developers.
- **Format on save:** hooks format edited files (ruff, prettier, clang-format) and validate ROS XML/YAML.

## Save tokens (these matter most)
1. `/clear` between unrelated tasks; `/compact` in long ones (watch `ctx %` in the status line).
2. Be specific: name the files and the expected behaviour, and attach files with `@path`.
3. Plan mode (Shift+Tab) only for big or unclear changes.
4. `Esc` stops a wrong direction early; `/rewind` undoes it.

More: [what is installed and the stack details](docs/capabilities.md) · [choosing a model](docs/model-guide.md) ·
[adding a stack](docs/adding-a-language.md)
