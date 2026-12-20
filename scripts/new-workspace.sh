#!/usr/bin/env bash
# Create or extend a Claude-ready workspace.
#   new-workspace.sh <dir> <stack> [stack...] [--ros-distro <distro>]
#   new-workspace.sh --list
# Never overwrites your files (conflicting templates are written as *.new) and never runs git.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ "${1:-}" = "--list" ]; then exec python3 "$here/practices.py" list; fi
if [ $# -lt 2 ]; then
  echo "usage: $(basename "$0") <dir> <stack> [stack...] [--ros-distro <distro>]" >&2
  echo "stacks: $(python3 "$here/practices.py" list | tr '\n' ' ')" >&2
  exit 2
fi
exec python3 "$here/practices.py" new "$@"
