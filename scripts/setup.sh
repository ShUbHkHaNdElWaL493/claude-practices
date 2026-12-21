#!/usr/bin/env bash
# Set up Claude practices in the CURRENT folder (an empty or an existing project).
#   cd my-project && setup.sh [--ros-distro <distro>] <stack> [stack...]
#   setup.sh --list
# Creates only missing files (existing files are never overwritten), merges CLAUDE.md sections,
# .claude/settings.json and .gitignore, and reports config gaps, mandatory tests and missing tools.
# Never runs git and never installs tools.
set -euo pipefail
# Resolve symlinks (e.g. ~/.local/bin/practices-check) so practices.py is found next to the real script.
self_path="$(readlink -f "${BASH_SOURCE[0]}" 2>/dev/null || python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "${BASH_SOURCE[0]}")"
here="$(dirname "$self_path")"
if [ "${1:-}" = "--list" ]; then exec python3 "$here/practices.py" list; fi
if [ $# -lt 1 ]; then
  echo "usage: $(basename "$0") [--ros-distro <distro>] <stack> [stack...]   (run inside the project folder)" >&2
  echo "stacks: $(python3 "$here/practices.py" list | tr '\n' ' ')" >&2
  exit 2
fi
exec python3 "$here/practices.py" setup "$@"
