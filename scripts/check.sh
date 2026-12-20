#!/usr/bin/env bash
# Run the local CI checks for the current workspace (the same commands as its CI jobs).
#   check.sh [--stack <stack>] [--lines N]
# Exit codes: 0 all passed, 1 something failed, 3 nothing failed but checks were skipped (missing tools).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$here/practices.py" check "$@"
