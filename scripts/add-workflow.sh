#!/usr/bin/env bash
# Write the CI workflow for the current workspace's stacks.
#   add-workflow.sh github|gitlab [--replace]
# Writes .github/workflows/ci.yml or .gitlab-ci.yml. An existing file is kept unless --replace.
# Never commits.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ $# -lt 1 ]; then echo "usage: $(basename "$0") github|gitlab [--replace]" >&2; exit 2; fi
exec python3 "$here/practices.py" workflow "$@"
