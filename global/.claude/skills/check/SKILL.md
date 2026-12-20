---
name: check
description: Run the workspace's local CI (the same lint, format, build and test commands as its GitHub/GitLab jobs) and report failures. Use after making code changes, before declaring work done, before /commit, or when the user asks to run checks or tests.
argument-hint: [--stack <stack>]
---
Run the local CI for the current workspace.

1. Delegate to the `test-runner` agent: run `bash ~/.claude/practices/scripts/check.sh $ARGUMENTS`
   from the project root, and report PASS/FAIL/SKIPPED per check, each failure with its key error lines
   and `file:line`, and the install command for every skipped tool.
   Exit codes: 0 = all passed, 1 = failures, 3 = no failures but checks were skipped (missing tools).
2. If the workspace has no `.claude/workspace.json`, say so and offer /setup. Meanwhile run the project's
   own test and lint commands from its CLAUDE.md.
3. On failures caused by the current change, fix them and run /check again. If a failure is
   pre-existing or not related, report it rather than changing unrelated code.
4. Never install tools; list what is missing with the install commands.
