#!/usr/bin/env bash
# Copy your live ~/.claude config back into this repo (after changing it with /config, /agents, etc.).
#   sync-global.sh [--dry-run]
# Only the curated files are synced: settings.json, CLAUDE.md, statusline.sh, hooks/, agents/, skills/
# (except skills/synced, which belongs to your organization). Credentials, sessions, history, caches and
# plugins are never touched. Nothing is committed; review it with `git diff` yourself.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(dirname "$here")"
dst="$repo/global/.claude"
src="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
dry=0; [ "${1:-}" = "--dry-run" ] && dry=1
n=0
changed=()

sync_one() { # rel
  local from="$src/$1" to="$dst/$1"
  [ -f "$from" ] && [ ! -L "$from" ] || return 0
  if [ -f "$to" ] && cmp -s "$from" "$to"; then return 0; fi
  if [ "$dry" = 1 ]; then echo "  (dry-run) would sync $1"; else
    mkdir -p "$(dirname "$to")"; cp "$from" "$to"; echo "  synced $1"; fi
  n=$((n + 1)); changed+=("$from")
}

for f in settings.json CLAUDE.md statusline.sh; do sync_one "$f"; done
for d in hooks agents skills; do
  [ -d "$src/$d" ] || continue
  while IFS= read -r -d '' f; do
    rel="${f#"$src"/}"
    case "$rel" in skills/synced/*|*/.*) continue ;; esac  # org-synced skills, hidden dirs (.trash etc.)
    sync_one "$rel"
  done < <(find "$src/$d" -type f -print0 | sort -z)
done

# Files in the repo that no longer exist on this machine are reported, not deleted.
while IFS= read -r -d '' f; do
  rel="${f#"$dst"/}"
  [ -e "$src/$rel" ] || echo "  only in repo (not deleted): $rel"
done < <(find "$dst" -type f -print0 | sort -z)

# Privacy check on the synced files: no machine paths or e-mail addresses.
if [ "${#changed[@]}" -gt 0 ] && grep -nHE "/home/[^/\"' ]+|/Users/[^/\"' ]+|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}" "${changed[@]}" \
     | grep -vE "noreply@anthropic\.com|@example\.com"; then
  echo "WARNING: the lines above contain machine-specific paths or e-mail addresses; make them portable before committing."
fi
echo "$n file(s) synced into global/.claude. Review with 'git diff' and commit yourself."
