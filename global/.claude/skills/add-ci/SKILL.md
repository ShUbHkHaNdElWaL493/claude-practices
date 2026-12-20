---
name: add-ci
description: Add a GitHub Actions or GitLab CI pipeline (lint + tests + build for the workspace's stacks) to a workspace created by /new-workspace. Use once the repository is hosted, or when the user asks for CI.
argument-hint: github|gitlab [dir]
---
Add CI for the stacks recorded in `<dir>/.claude/workspace.json`.

Arguments: `$ARGUMENTS`, the provider (`github` or `gitlab`) and an optional directory (default: the current project).
If the provider is unclear, ask: is the repo hosted on GitHub or GitLab?

Steps:
1. Run `bash "$HOME/.claude/practices/scripts/add-ci.sh" <dir> <provider>`.
2. If the workspace has no `.claude/workspace.json`, tell the user to run /new-workspace first (or offer to,
   choosing stacks from the files present).
3. Check that the project's local tests pass (use the `test-runner` agent) so the first pipeline run is green.
4. Do NOT commit or push. Tell the user which file was created; committing it is up to them.
