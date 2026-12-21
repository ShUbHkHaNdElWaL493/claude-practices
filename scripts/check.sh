#!/usr/bin/env bash
# Run the local CI checks for the current workspace (the same commands as its CI jobs).
#   check.sh [--stack <stack>] [--lines N]
# Exit codes: 0 all passed, 1 something failed, 3 nothing failed but checks were skipped (missing tools).
set -euo pipefail
# Resolve symlinks (e.g. ~/.local/bin/practices-check) so practices.py is found next to the real script.
self_path="$(readlink -f "${BASH_SOURCE[0]}" 2>/dev/null || python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "${BASH_SOURCE[0]}")"
here="$(dirname "$self_path")"
exec python3 "$here/practices.py" check "$@"
