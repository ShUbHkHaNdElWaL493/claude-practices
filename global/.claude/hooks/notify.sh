#!/usr/bin/env bash
# Notification hook: desktop notification when Claude needs input. No-op if no notifier exists.
msg=$(python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("message") or "Claude Code needs your attention")
except Exception: print("Claude Code needs your attention")' 2>/dev/null)
if command -v notify-send >/dev/null 2>&1; then
  notify-send "Claude Code" "$msg" >/dev/null 2>&1
elif command -v osascript >/dev/null 2>&1; then
  osascript -e "display notification \"${msg//\"/}\" with title \"Claude Code\"" >/dev/null 2>&1
fi
exit 0
