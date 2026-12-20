# Global working rules (all projects)

## Git — the user owns it
- NEVER run git commands that change state (add, commit, push, pull, fetch, checkout, switch,
  restore, reset, rebase, merge, stash, tag, init, clone, rm, mv, clean, remote, config, branch
  create/delete) or gh/glab write commands, unless the user explicitly asks in their current message.
- Read-only git (status, diff, log, show) is fine. When work is done, say it is ready to commit.

## Tests are part of every change
- Every new feature or bug fix ships with tests in the project's framework (see project CLAUDE.md).
  A bug fix gets a test that fails without the fix.
- Never delete, skip or weaken a test to make it pass.
- Run tests via the `test-runner` agent; use `test-writer` for larger test suites.

## Token efficiency
- Broad searches ("where is X", "how does Y work" across many files) → `explorer` agent.
  A known file or symbol → read/grep it directly.
- Read only the needed range of large files. Don't re-read files you just edited.
- Multi-file or ambiguous changes → plan mode first.
- Replies: what changed, where, how it was verified. No recaps, no filler.

## Scope and safety
- Do what was asked: no unrequested features, refactors, files or docs.
- Ask only when a decision is genuinely the user's; otherwise take the conventional default and say so.
- Never read, print or commit secrets (.env, keys, credentials).

## Workspaces
- Templates live in ~/.claude/practices. New project or extra stack → /new-workspace.
  CI is added only via /add-ci, after the repo is hosted.
