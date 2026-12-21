#!/usr/bin/env bash
# Write the CI workflow for the current workspace's stacks.
#   add-workflow.sh github|gitlab [--replace]
# Writes .github/workflows/ci.yml or .gitlab-ci.yml. An existing file is kept unless --replace.
# Never commits.
set -euo pipefail
# Resolve symlinks (e.g. ~/.local/bin/practices-check) so practices.py is found next to the real script.
self_path="$(readlink -f "${BASH_SOURCE[0]}" 2>/dev/null || python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "${BASH_SOURCE[0]}")"
here="$(dirname "$self_path")"
if [ $# -lt 1 ]; then echo "usage: $(basename "$0") github|gitlab [--replace]" >&2; exit 2; fi
exec python3 "$here/practices.py" workflow "$@"
