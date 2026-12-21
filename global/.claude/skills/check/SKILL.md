---
name: check
description: Run the workspace's local CI (the same lint, format, build and test commands as its GitHub/GitLab jobs) and report failures. Use once before declaring work done, before /commit, or when the user asks to run checks or tests.
argument-hint: [--stack <stack>]
---
1. Delegate to the `test-runner` agent (Haiku): run `bash ~/.claude/practices/scripts/check.sh $ARGUMENTS`
   from the project root. It returns the summary line, each failure with `file:line`, and install
   commands for skipped tools. Exit codes: 0 passed, 1 failures, 3 checks skipped (missing tools).
2. No `.claude/workspace.json`: say so, offer /setup, and run the project's own test and lint commands.
3. Fix failures caused by the current change, then run /check again. Report pre-existing failures instead
   of changing unrelated code. Never install tools.
