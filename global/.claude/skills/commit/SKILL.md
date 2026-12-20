---
name: commit
description: Prepare and create a git commit for the current changes. Only when the user invokes /commit.
disable-model-invocation: true
---
The user typed /commit, which counts as an explicit request for this one commit.
`$ARGUMENTS` may contain a message hint or a list of paths.

1. Run `git status` and `git diff` (plus `git diff --staged`) to see the changes.
2. Leave out anything that looks like a secret, a build artifact or an unrelated change; mention what you left out.
3. Propose a Conventional Commit message (`type(scope): summary`, then a short body saying *why*).
4. Stage the relevant paths explicitly (never `git add -A` blindly) and commit.
5. Do NOT push, amend, rebase or create branches unless the user asks for it in this message.
6. Show the resulting `git log -1 --stat`.
