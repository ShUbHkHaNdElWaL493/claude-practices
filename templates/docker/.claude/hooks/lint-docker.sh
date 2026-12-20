#!/usr/bin/env bash
# PostToolUse hook: hadolint the edited Dockerfile. Findings go back to Claude (exit 2 = feedback,
# the edit itself is already done). Silent no-op if hadolint is missing.
f=$(python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))
except Exception: pass' 2>/dev/null)
case "$(basename -- "$f")" in Dockerfile|Dockerfile.*|*.Dockerfile|*.dockerfile) ;; *) exit 0 ;; esac
[ -f "$f" ] || exit 0
command -v hadolint >/dev/null 2>&1 || exit 0
if ! out=$(hadolint "$f" 2>&1); then
  echo "hadolint findings in $f:" >&2
  echo "$out" >&2
  exit 2
fi
exit 0
