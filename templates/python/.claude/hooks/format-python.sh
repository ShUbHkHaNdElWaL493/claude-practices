#!/usr/bin/env bash
# PostToolUse hook: ruff-format the edited Python file. Silent no-op if ruff is missing.
# Format only: `ruff check --fix` would delete an import Claude added one edit before using it.
# Lint problems are reported by /check instead.
f=$(python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))
except Exception: pass' 2>/dev/null)
case "$f" in *.py|*.pyi) ;; *) exit 0 ;; esac
[ -f "$f" ] || exit 0
# Files inside a ROS package are left to ament_flake8 (single quotes etc.), not ruff format.
d=$(dirname -- "$f")
while [ "$d" != "/" ] && [ "$d" != "." ]; do
  [ -f "$d/package.xml" ] && exit 0
  [ "$d" = "${CLAUDE_PROJECT_DIR:-}" ] && break
  d=$(dirname -- "$d")
done
root="${CLAUDE_PROJECT_DIR:-.}"
if [ -x "$root/.venv/bin/ruff" ]; then ruff="$root/.venv/bin/ruff"
elif command -v ruff >/dev/null 2>&1; then ruff=ruff
else exit 0; fi
"$ruff" format --quiet "$f" >/dev/null 2>&1
exit 0
