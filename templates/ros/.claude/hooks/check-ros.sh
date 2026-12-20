#!/usr/bin/env bash
# PostToolUse hook for ROS 2 workspaces:
#   C/C++                       -> clang-format (silent; skipped if not installed)
#   XML/URDF/xacro/SDF/launch   -> well-formedness check
#   YAML                        -> parse check
# Problems are sent back to Claude (exit 2: the edit is already applied; Claude should fix it).
# ROS Python is NOT auto-formatted: ament_flake8 (single quotes, google import order) is the authority.
f=$(python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))
except Exception: pass' 2>/dev/null)
[ -n "$f" ] && [ -f "$f" ] || exit 0
case "$f" in */build/*|*/install/*|*/log/*) exit 0 ;; esac
case "$f" in
  *.c|*.cc|*.cpp|*.cxx|*.h|*.hh|*.hpp|*.hxx)
    command -v clang-format >/dev/null 2>&1 && clang-format -i --style=file --fallback-style=Google "$f" >/dev/null 2>&1
    exit 0 ;;
  *.xml|*.urdf|*.xacro|*.sdf|*.srdf|*.world|*.launch)
    if ! out=$(python3 -c 'import sys, xml.etree.ElementTree as et; et.parse(sys.argv[1])' "$f" 2>&1); then
      echo "Invalid XML in $f: ${out##*: }" >&2; exit 2
    fi ;;
  *.yaml|*.yml)
    if python3 -c 'import yaml' 2>/dev/null; then
      if ! out=$(python3 -c 'import sys, yaml; list(yaml.safe_load_all(open(sys.argv[1])))' "$f" 2>&1); then
        echo "Invalid YAML in $f:" >&2; echo "$out" | tail -4 >&2; exit 2
      fi
    fi ;;
esac
exit 0
