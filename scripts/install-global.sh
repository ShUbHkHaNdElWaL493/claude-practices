#!/usr/bin/env bash
# Install the global Claude Code config from this repo into ~/.claude. Safe to run repeatedly.
#   install-global.sh [--dry-run]
# - files in global/.claude are copied over; anything they replace is backed up first
# - settings.json is MERGED (your machine-local additions are kept; repo values win on conflicts)
# - ~/.claude/practices becomes a symlink to this repo (the skills use the templates and scripts there)
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(dirname "$here")"
src="$repo/global/.claude"
dest="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
dry=0; [ "${1:-}" = "--dry-run" ] && dry=1
backup="$dest/backups/claude-practices-$(date +%Y%m%d-%H%M%S)"
changed=0

say() { printf '%s\n' "$*"; }
run() { if [ "$dry" = 1 ]; then say "  (dry-run) $*"; else "$@"; fi; }

# --- dependencies ---------------------------------------------------------------
command -v python3 >/dev/null 2>&1 || { say "ERROR: python3 is required (hooks, status line, scripts)."; exit 1; }
say "Dependencies:"
check() { # name, purpose, hint
  if command -v "$1" >/dev/null 2>&1; then printf '  %-13s ok\n' "$1"
  else printf '  %-13s missing — %s. Install: %s\n' "$1" "$2" "$3"; fi
}
check claude       "Claude Code CLI"            "curl -fsSL https://claude.ai/install.sh | bash"
check git          "version control (you run it)" "apt install git"
check uv           "Python stack"               "curl -LsSf https://astral.sh/uv/install.sh | sh"
check ruff         "Python format hook (optional; the project's .venv ruff also works)" "uv tool install ruff"
check node         "JS/TS stack"                "https://github.com/nvm-sh/nvm, then nvm install --lts"
check clang-format "C++ format hook"            "apt install clang-format"
check colcon       "ROS 2 stack"                "apt install python3-colcon-common-extensions"
check docker       "Docker stack"               "https://docs.docker.com/engine/install/"
check hadolint     "Dockerfile lint hook (optional)" "https://github.com/hadolint/hadolint/releases"
check notify-send  "desktop notifications (optional)" "apt install libnotify-bin"
say ""

# --- files ----------------------------------------------------------------------
backup_file() { # rel
  if [ -e "$dest/$1" ]; then
    run mkdir -p "$(dirname "$backup/$1")"
    run cp -p "$dest/$1" "$backup/$1"
  fi
}

say "Installing into $dest"
run mkdir -p "$dest"
while IFS= read -r -d '' f; do
  rel="${f#"$src"/}"
  target="$dest/$rel"
  if [ "$rel" = "settings.json" ] && [ -f "$target" ]; then
    tmp="$(mktemp)"
    python3 "$here/merge_settings.py" "$tmp" "$target" "$f"
    if python3 -c 'import json,sys; sys.exit(json.load(open(sys.argv[1])) != json.load(open(sys.argv[2])))' "$tmp" "$target"; then
      rm -f "$tmp"; continue
    fi
    backup_file "$rel"; run cp "$tmp" "$target"; rm -f "$tmp"
    say "  merged   $rel"; changed=1; continue
  fi
  if [ -f "$target" ] && cmp -s "$f" "$target"; then continue; fi
  backup_file "$rel"
  run mkdir -p "$(dirname "$target")"
  run cp "$f" "$target"
  case "$rel" in *.sh) run chmod +x "$target" ;; esac
  say "  copied   $rel"; changed=1
done < <(find "$src" -type f -print0 | sort -z)

# --- practices symlink -----------------------------------------------------------
link="$dest/practices"
if [ -L "$link" ]; then
  if [ "$(readlink "$link")" != "$repo" ]; then run ln -sfn "$repo" "$link"; say "  relinked practices -> $repo"; changed=1; fi
elif [ -e "$link" ]; then
  say "  WARNING: $link exists and is not a symlink; leaving it alone (the skills expect it to point at this repo)."
else
  run ln -s "$repo" "$link"; say "  linked   practices -> $repo"; changed=1
fi

if [ "$changed" = 0 ]; then say "Already up to date."
else
  [ -d "$backup" ] && say "Backups of replaced files: $backup"
  say "Done. Restart Claude Code (or open a new session) to load the changes."
fi
