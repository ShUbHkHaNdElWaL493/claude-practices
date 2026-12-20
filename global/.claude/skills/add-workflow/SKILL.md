---
name: add-workflow
description: Add a GitHub Actions or GitLab CI workflow (lint + build + tests for the workspace's stacks, the same checks /check runs locally). Use once the repository is hosted, or when the user asks for CI or a pipeline.
argument-hint: github|gitlab [--replace]
---
Add a CI workflow for the stacks recorded in `.claude/workspace.json`.

Arguments: `$ARGUMENTS`, the provider (`github` or `gitlab`) plus an optional `--replace`.
If the provider is unclear, ask: is the repo hosted on GitHub or GitLab?

1. Run `bash ~/.claude/practices/scripts/add-workflow.sh $ARGUMENTS` from the project root.
   An existing workflow file is kept unless `--replace` is given (the old one is then saved as `.bak`).
2. If there is no `.claude/workspace.json`, suggest /setup first.
3. Run /check so the first pipeline run is green.
4. Do NOT commit or push. Tell the user which file was written; committing it is up to them.
