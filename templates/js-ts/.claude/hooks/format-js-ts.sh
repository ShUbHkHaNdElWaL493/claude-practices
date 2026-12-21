#!/usr/bin/env bash
# PostToolUse hook: prettier on the edited JS/TS file, using the project's own node_modules binary.
# Format only (no eslint --fix, which can remove code mid-change); lint problems come from /check.
# Silent no-op when prettier is not installed yet.
f=$(python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))
except Exception: pass' 2>/dev/null)
case "$f" in *.ts|*.tsx|*.js|*.jsx|*.mjs|*.cjs|*.mts|*.cts|*.json) ;; *) exit 0 ;; esac
case "$f" in */node_modules/*|*/dist/*|*package-lock.json) exit 0 ;; esac
[ -f "$f" ] || exit 0
bin="${CLAUDE_PROJECT_DIR:-.}/node_modules/.bin"
[ -x "$bin/prettier" ] && "$bin/prettier" --write --log-level silent "$f" >/dev/null 2>&1
exit 0
