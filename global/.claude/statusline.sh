#!/usr/bin/env bash
# Status line: model | context % | session cost | dir (branch). Needs only python3.
exec python3 -c '
import json, os, subprocess, sys
try:
    d = json.load(sys.stdin)
except Exception:
    print("claude"); sys.exit(0)
model = (d.get("model") or {}).get("display_name") or "?"
cwd = (d.get("workspace") or {}).get("current_dir") or d.get("cwd") or os.getcwd()
parts = [model]
ctx = d.get("context_window") or {}
pct = ctx.get("used_percentage")
if pct is None:
    usage, size = ctx.get("current_usage"), ctx.get("context_window_size")
    if isinstance(usage, dict) and size:
        used = sum(v for k, v in usage.items() if "tokens" in k and isinstance(v, (int, float)) and "output" not in k)
        pct = 100 * used / size
if pct is not None:
    parts.append(f"ctx {pct:.0f}%")
cost = (d.get("cost") or {}).get("total_cost_usd")
if isinstance(cost, (int, float)):
    parts.append(f"${cost:.2f}")
loc = os.path.basename(cwd.rstrip("/")) or cwd
try:
    br = subprocess.run(["git", "-C", cwd, "branch", "--show-current"], capture_output=True, text=True, timeout=1).stdout.strip()
    if br:
        loc += f" ({br})"
except Exception:
    pass
parts.append(loc)
print(" | ".join(parts))
'
