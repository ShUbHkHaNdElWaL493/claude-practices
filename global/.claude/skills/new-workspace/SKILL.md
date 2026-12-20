---
name: new-workspace
description: Create a Claude-ready workspace (or add a stack to an existing one) from the claude_practices templates. Stacks are python, js-ts, cpp-ros and docker, and can be combined. Use when the user asks to set up or scaffold a new project or workspace, or to add a language or stack to a project.
argument-hint: <dir> <stack> [stack...]
---
Create or extend a workspace with the claude_practices templates.

Arguments: `$ARGUMENTS` (a target directory followed by one or more stacks).
If the directory or stacks are missing, ask the user. Available stacks: run
`bash "$HOME/.claude/practices/scripts/new-workspace.sh" --list`.

Steps:
1. Run `bash "$HOME/.claude/practices/scripts/new-workspace.sh" <dir> <stacks...>`.
   For cpp-ros, pass `--ros-distro <name>` if the user named one (the default is $ROS_DISTRO, else jazzy).
2. If the script reports `*.new` files, show the user what differs; don't overwrite their files.
3. Fill in the TODO lines in the workspace's CLAUDE.md (Purpose and Layout) only if the user told you
   what the project is. Keep it short.
4. Do NOT run `git init` or any other git command. Tell the user the next steps the script printed
   (install dependencies, run the tests, git init by the user, /add-ci after hosting).
