#!/usr/bin/env bash
# PostToolUse hook: ruff-fix and ruff-format the edited Python file. Silent no-op if ruff is missing.
f=$(python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))
except Exception: pass' 2>/dev/null)
case "$f" in *.py|*.pyi) ;; *) exit 0 ;; esac
[ -f "$f" ] || exit 0
root="${CLAUDE_PROJECT_DIR:-.}"
if [ -x "$root/.venv/bin/ruff" ]; then ruff="$root/.venv/bin/ruff"
elif command -v ruff >/dev/null 2>&1; then ruff=ruff
else exit 0; fi
"$ruff" check --fix --quiet "$f" >/dev/null 2>&1
"$ruff" format --quiet "$f" >/dev/null 2>&1
exit 0
