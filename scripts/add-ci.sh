#!/usr/bin/env bash
# Add a CI pipeline for the stacks of a workspace made by new-workspace.sh.
#   add-ci.sh <dir> github|gitlab
# Writes .github/workflows/ci.yml or .gitlab-ci.yml. Does not commit.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ $# -ne 2 ]; then echo "usage: $(basename "$0") <dir> github|gitlab" >&2; exit 2; fi
exec python3 "$here/practices.py" ci "$1" "$2"
