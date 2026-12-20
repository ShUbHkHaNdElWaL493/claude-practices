---
name: commit
description: Prepare and create a git commit for the current changes. Only when the user invokes /commit.
disable-model-invocation: true
---
The user typed /commit, which counts as an explicit request for this one commit.
`$ARGUMENTS` may contain a message hint or a list of paths.

1. Run /check (local CI). If anything FAILS, stop: show the failures and ask whether to fix them first
   or commit anyway. If checks were SKIPPED for missing tools, say which, then continue.
2. Run `git status` and `git diff` (plus `git diff --staged`) to see the changes.
3. Leave out anything that looks like a secret, a build artifact or an unrelated change; mention what you left out.
4. Propose a Conventional Commit message (`type(scope): summary`, then a short body saying *why*).
5. Stage the relevant paths explicitly (never `git add -A` blindly) and commit.
6. Do NOT push, amend, rebase or create branches unless the user asks for it in this message.
7. Show the resulting `git log -1 --stat`.
