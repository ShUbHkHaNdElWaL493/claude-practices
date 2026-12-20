---
name: setup
description: Set up the claude_practices for the CURRENT folder, new or existing. Stacks are python, js-ts, cpp, ros and docker, and can be combined. Use when the user asks to set up, scaffold or prepare a workspace or project, or to add a stack to it.
argument-hint: <stack> [stack...] [--ros-distro <distro>]
---
Set up Claude practices in the current project folder (the session's working directory).

Arguments: `$ARGUMENTS` (one or more stacks). If none are given, look at the files to suggest stacks and
ask the user to confirm. List the stacks with `bash ~/.claude/practices/scripts/setup.sh --list`.

1. Run `bash ~/.claude/practices/scripts/setup.sh $ARGUMENTS` from the project root.
   The script only creates missing files. It merges CLAUDE.md stack sections, .claude/settings.json and
   .gitignore, and adds example code only to stacks that have no code yet.
2. Read its report and finish the job. **Never overwrite or restructure existing files:** only add to them.
   - **Config to complete**: add the missing entries to the existing files the report names (e.g. the
     pytest/ruff sections in pyproject.toml, the scripts and devDependencies in package.json, the
     naming block in eslint.config.js or .clang-tidy), merged with what is there.
   - **Mandatory tests MISSING**: first use the `explorer` agent to see what the existing tests cover,
     then add only the missing mandatory tests (use `test-writer` for anything non-trivial). For ROS
     that means lint tests, unit tests for packages with code, and a launch smoke test per node.
   - List modules or packages without unit tests as suggestions; don't write those tests unasked.
3. **Missing tools**: show the user the script's list as-is, with the install commands. Install nothing.
4. Run /check (local CI). Fix failures in what you added. Report anything that fails in the user's existing code instead of changing it.
5. Never run git (no `git init`). Finish with a short summary: added, merged, still missing, tools to install.
