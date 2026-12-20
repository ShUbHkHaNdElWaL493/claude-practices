#!/usr/bin/env bash
# Install this repo's Claude Code config (global/.claude) into ~/.claude. Safe to run repeatedly.
#   ./install.sh [--dry-run]
# - This repo is the source of truth: changed files are overwritten (the old copy is backed up)
# - Files installed by an earlier run but since removed from the repo are deleted (backed up too)
# - Other files in ~/.claude (credentials, sessions, your own extra skills...) are never touched
# - ~/.claude/practices becomes a symlink to this repo (the skills use its templates and scripts)
set -euo pipefail
repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source_dir="$repo_dir/global/.claude"
dest_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
manifest_file="$dest_dir/.claude-practices-manifest"
backup_dir="$dest_dir/backups/claude-practices-$(date +%Y%m%d-%H%M%S)"
dry_run=0; [ "${1:-}" = "--dry-run" ] && dry_run=1
changed=0

say() { printf '%s\n' "$*"; }
run() { if [ "$dry_run" = 1 ]; then say "    (dry-run) $*"; else "$@"; fi; }
backupFile() { # relative path inside dest_dir
  if [ -e "$dest_dir/$1" ]; then
    run mkdir -p "$(dirname "$backup_dir/$1")"
    run cp -p "$dest_dir/$1" "$backup_dir/$1"
  fi
}

# --- tools the global config needs --------------------------------------------------
command -v python3 >/dev/null 2>&1 || { say "ERROR: python3 is required (hooks, status line, scripts): sudo apt install python3"; exit 1; }
say "Tools used by the global config:"
checkTool() { # cmd, used by, install hint
  if command -v "$1" >/dev/null 2>&1; then printf '  %-12s ok\n' "$1"
  else printf '  %-12s MISSING  used by: %s\n               install: %s\n' "$1" "$2" "$3"; fi
}
checkTool claude      "everything (Claude Code CLI)"            "curl -fsSL https://claude.ai/install.sh | bash"
checkTool git         "/commit, reviewer agent, status line branch" "sudo apt install git"
checkTool notify-send "desktop notification hook (optional)"    "sudo apt install libnotify-bin"
say "  (Stack tools, e.g. uv, node, cmake, colcon or docker, are checked by /setup and /check in each workspace.)"
say ""

# --- copy files ---------------------------------------------------------------------
say "Installing $source_dir -> $dest_dir"
run mkdir -p "$dest_dir"
new_manifest="$(cd "$source_dir" && find . -type f | sed 's#^\./##' | LC_ALL=C sort)"
while IFS= read -r relative_path; do
  [ -n "$relative_path" ] || continue
  target_file="$dest_dir/$relative_path"
  if [ -f "$target_file" ] && cmp -s "$source_dir/$relative_path" "$target_file"; then continue; fi
  backupFile "$relative_path"
  run mkdir -p "$(dirname "$target_file")"
  run cp "$source_dir/$relative_path" "$target_file"
  case "$relative_path" in *.sh) run chmod +x "$target_file" ;; esac
  say "  installed $relative_path"; changed=1
done <<< "$new_manifest"

# --- remove files that left the repo -----------------------------------------------
if [ -f "$manifest_file" ]; then
  while IFS= read -r relative_path; do
    [ -n "$relative_path" ] || continue
    if ! grep -qxF -- "$relative_path" <<< "$new_manifest" && [ -e "$dest_dir/$relative_path" ]; then
      backupFile "$relative_path"
      run rm -f "$dest_dir/$relative_path"
      parent_dir="$(dirname "$dest_dir/$relative_path")"
      while [ "$parent_dir" != "$dest_dir" ] && [ "$dry_run" = 0 ] && rmdir "$parent_dir" 2>/dev/null; do
        parent_dir="$(dirname "$parent_dir")"
      done
      say "  removed   $relative_path (no longer in the repo)"; changed=1
    fi
  done < "$manifest_file"
fi
if [ "$dry_run" = 0 ]; then printf '%s\n' "$new_manifest" > "$manifest_file"; fi

# --- practices symlink ----------------------------------------------------------------
link_path="$dest_dir/practices"
if [ -L "$link_path" ]; then
  if [ "$(readlink "$link_path")" != "$repo_dir" ]; then run ln -sfn "$repo_dir" "$link_path"; say "  relinked  practices -> $repo_dir"; changed=1; fi
elif [ -e "$link_path" ]; then
  say "  WARNING: $link_path exists and is not a symlink; left alone (the skills expect it to point at this repo)."
else
  run ln -s "$repo_dir" "$link_path"; say "  linked    practices -> $repo_dir"; changed=1
fi

if [ "$changed" = 0 ]; then
  say "Already up to date."
else
  if [ -d "$backup_dir" ]; then say "Backups of replaced/removed files: $backup_dir"; fi
  say "Done. Start a new Claude Code session to load the changes."
fi
