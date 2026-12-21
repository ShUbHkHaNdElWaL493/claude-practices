# Global working rules (all projects)
Project CLAUDE.md files add stack-specific commands and rules on top of these.

## Git: the user owns it
- Never run git commands that change state (add, commit, push, pull, checkout, reset, stash, init, …) or
  gh/glab write commands unless the user asks in their current message. Read-only git is fine.
- When work is done, say it is ready to commit.

## Verify once, at the end
- Before saying a change is done, run **/check** once (local CI: lint, format, build, tests) and fix what
  your change broke. Report SKIPPED checks and the tools they need. No workspace.json: run the project's
  own lint and tests, and suggest /setup.

## Tests: three layers, no bloat
1. Dependencies load: the mandatory smoke test (every module imports). Keep it.
2. Lint: done by /check (ruff, eslint, clang-tidy, ament, hadolint). Not a test to write.
3. Functionality: 1–3 focused tests of the main behaviour of new code, plus one regression test per bug
   fix that fails without the fix. No edge-case grids, no tests for trivial code, getters or wiring.
- Never delete, skip or weaken a test to make it pass.

## Docs: short and for the user
- Write every doc (README, SETUP, ARCHITECTURE, …) for the person *using* the project, not its developer.
- README: what it is (1–2 lines), install, usage with an example, configuration if any. Aim for ≤ 40 lines.
- Other docs: task-oriented steps, ≤ 1 screen where possible. Don't restate code or internal design unless asked.
- Developer and agent notes (commands, conventions) go in CLAUDE.md, not README. Don't add docs unasked.

## Naming convention (all languages, wherever the language and framework allow)
- variables, parameters, members `my_variable` · functions, methods `myFunction` · classes, types `MyClass` ·
  constants, enum values `UPPER_SNAKE`
- Exceptions: framework-required names (`main`, `setUp`, pytest's `test` prefix → `testParsesInput`),
  external APIs, ecosystem file/package names, and ROS names (packages, nodes, topics, params, frames: snake_case).

## Tools and scope
- A needed tool is missing: stop and tell the user the tool, what needs it and the install command. Install nothing.
- Do what was asked: no unrequested features, refactors or files. Ask only when a decision is genuinely
  the user's; otherwise take the conventional default and say so.
- Use the `explorer` agent only for broad searches across many files; grep/read known files directly.
- Never read, print or commit secrets (.env, keys, credentials).
- Replies: what changed, where, how it was verified.

## Workspace skills
/setup <stacks> · /check (local CI) · /add-workflow github|gitlab · /commit (only when the user types it).
Templates: ~/.claude/practices.
