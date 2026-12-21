---
name: setup
description: Set up the claude_practices for the CURRENT folder, new or existing. Stacks are python, js-ts, cpp, ros and docker, and can be combined. Use when the user asks to set up, scaffold or prepare a workspace or project, or to add a stack to it.
argument-hint: <stack> [stack...] [--ros-distro <distro>]
---
Arguments: `$ARGUMENTS` (one or more stacks). If none are given, suggest stacks from the files and ask the
user to confirm (`bash ~/.claude/practices/scripts/setup.sh --list` lists them).

1. Run `bash ~/.claude/practices/scripts/setup.sh $ARGUMENTS` from the project root. It only creates
   missing files and merges CLAUDE.md sections, .claude/settings.json and .gitignore.
2. Finish what its report lists. **Never overwrite or restructure existing files; only add to them.**
   - **Config to complete**: add the missing entries to the named files, merged with what is there.
   - **Mandatory tests MISSING**: add only those (smoke test; for ROS also lint tests, unit tests for
     packages with code, one launch smoke test per package with nodes). Don't write other tests unasked.
3. **Missing tools**: show the script's list with the install commands. Install nothing.
4. Run /check. Fix failures in what you added; report failures in existing code instead of changing it.
5. Never run git. Finish with a short summary: added, merged, still missing, tools to install.
