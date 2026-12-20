# Global working rules (all projects)
Project CLAUDE.md files and project skills add stack-specific rules on top of these.

## Git — the user owns it
- NEVER run git commands that change state (add, commit, push, pull, fetch, checkout, switch,
  restore, reset, rebase, merge, stash, tag, init, clone, rm, mv, clean, remote, config, branch
  create/delete) or gh/glab write commands, unless the user explicitly asks in their current message.
- Read-only git (status, diff, log, show) is fine. When work is done, say it is ready to commit.

## Verify every change like CI does
- After changing code, run **/check** (the local CI: the same lint, format, build and test commands as
  the workspace's CI jobs) and fix failures before saying the work is done. Report SKIPPED checks and
  the tools they need. If CI has custom steps /check doesn't cover, run or flag them too.
- No workspace.json yet? Run the project's own lint and tests, and suggest /setup.

## Tests are part of every change
- Every new feature or bug fix ships with tests in the project's framework (see project CLAUDE.md).
  A bug-fix test must fail without the fix. Keep the mandatory smoke tests.
- Never delete, skip or weaken a test to make it pass.
- Use `test-writer` for larger test suites; `test-runner` (or /check) to run them.

## Naming convention (all languages, wherever the language and framework allow)
- variables, parameters and members: `my_variable` · functions and methods: `myFunction` ·
  classes, structs, types and interfaces: `MyClass` · constants and enum values: `UPPER_SNAKE`
- Exceptions: names a framework requires (`main`, `setUp`, `generate_launch_description`, pytest's
  `test` prefix → `testParsesEmptyInput`), external or public APIs, file and package names that follow
  ecosystem rules, and ROS names (packages, nodes, topics, params, frames, msg fields: snake_case).

## Tools
- If a tool a task needs is missing, stop and tell the user: the tool, what needs it, and the install
  command. Never install system tools or global packages yourself unless asked.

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

## Workspace skills
/setup <stacks> (adds practices to the current folder) · /check (local CI) · /add-workflow github|gitlab
(after the repo is hosted) · /commit (only when the user types it). Templates: ~/.claude/practices.
