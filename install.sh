#!/usr/bin/env bash
# Install this repo's Claude Code config (global/.claude) into ~/.claude. Safe to run repeatedly.
#   ./install.sh [--dry-run] [--no-tools]
# - This repo is the source of truth: changed files are overwritten (the old copy is backed up)
# - Files installed by an earlier run but since removed from the repo are deleted (backed up too)
# - Other files in ~/.claude (credentials, sessions, your own extra skills...) are never touched
# - ~/.claude/practices becomes a symlink to this repo (the skills use its templates and scripts)
# - ~/.local/bin/practices-check and practices-setup link to scripts/check.sh and setup.sh
# - Linters: ruff and hadolint are installed into ~/.local/bin if missing (no sudo, checksum-verified);
#   apt/brew linters (clang-format, clang-tidy, ROS URDF tools) are installed only after you confirm in
#   an interactive terminal, otherwise the command is printed. Skip all of it with --no-tools.
set -euo pipefail
repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source_dir="$repo_dir/global/.claude"
dest_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
manifest_file="$dest_dir/.claude-practices-manifest"
backup_dir="$dest_dir/backups/claude-practices-$(date +%Y%m%d-%H%M%S)"
dry_run=0
install_tools=1
for arg in "$@"; do
  case "$arg" in
    --dry-run) dry_run=1 ;;
    --no-tools) install_tools=0 ;;
    *) echo "usage: $0 [--dry-run] [--no-tools]" >&2; exit 2 ;;
  esac
done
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

# --- linters ----------------------------------------------------------------------------
# User-level linters (no sudo) are installed into ~/.local/bin, from checksum-verified releases.
# System linters (apt/brew) are installed only when you run this script yourself in a terminal and
# answer "y"; otherwise the command is printed. Per-project linters (eslint, prettier, typescript) come
# from each project's `npm install`; ROS's ament linters come with ROS / rosdep.
bin_dir="$HOME/.local/bin"
HADOLINT_REPO_URL="https://github.com/hadolint/hadolint"
RUFF_REPO_URL="https://github.com/astral-sh/ruff"

computeSha256() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1
  else shasum -a 256 "$1" | cut -d' ' -f1; fi
}

findLatestTag() { # repo url -> tag name (empty if offline)
  local effective_url
  effective_url="$(curl -fsSL --max-time 30 -o /dev/null -w '%{url_effective}' "$1/releases/latest" 2>/dev/null)" || return 0
  case "$effective_url" in */tag/*) printf '%s' "${effective_url##*/tag/}" ;; esac
}

downloadFile() { # url, destination
  curl -fsSL --max-time 180 --retry 2 -o "$2" "$1"
}

platformName() { # prints "<os> <arch>" (linux|macos, x86_64|arm64) or nothing
  local os_name arch_name
  case "$(uname -s)" in Linux) os_name=linux ;; Darwin) os_name=macos ;; *) return 0 ;; esac
  case "$(uname -m)" in x86_64|amd64) arch_name=x86_64 ;; aarch64|arm64) arch_name=arm64 ;; *) return 0 ;; esac
  printf '%s %s' "$os_name" "$arch_name"
}

hasTool() { command -v "$1" >/dev/null 2>&1 || [ -x "$bin_dir/$1" ]; }

reportPath() {
  case ":$PATH:" in
    *":$bin_dir:"*) ;;
    *) say "               add it to PATH: echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc" ;;
  esac
}

installHadolint() {
  if hasTool hadolint; then printf '  %-14s ok\n' hadolint; return 0; fi
  if [ "$install_tools" = 0 ]; then printf '  %-14s MISSING (skipped: --no-tools)\n' hadolint; return 0; fi
  local platform asset_name release_tag download_dir expected_sum
  platform="$(platformName)"
  if [ -z "$platform" ] || ! command -v curl >/dev/null 2>&1; then
    printf '  %-14s MISSING  install manually: %s/releases\n' hadolint "$HADOLINT_REPO_URL"; return 0
  fi
  asset_name="hadolint-${platform% *}-${platform#* }"
  release_tag="$(findLatestTag "$HADOLINT_REPO_URL")"
  if [ -z "$release_tag" ]; then printf '  %-14s MISSING  could not reach GitHub (offline?)\n' hadolint; return 0; fi
  if [ "$dry_run" = 1 ]; then say "  hadolint       (dry-run) would install $release_tag -> $bin_dir/hadolint"; return 0; fi
  download_dir="$(mktemp -d)"
  if downloadFile "$HADOLINT_REPO_URL/releases/download/$release_tag/$asset_name" "$download_dir/$asset_name" \
     && downloadFile "$HADOLINT_REPO_URL/releases/download/$release_tag/checksums.sha256" "$download_dir/checksums.sha256"; then
    expected_sum="$(awk -v name="$asset_name" '$2 == name || $2 == "*" name { print $1 }' "$download_dir/checksums.sha256")"
    if [ -n "$expected_sum" ] && [ "$expected_sum" = "$(computeSha256 "$download_dir/$asset_name")" ]; then
      mkdir -p "$bin_dir"
      install -m 0755 "$download_dir/$asset_name" "$bin_dir/hadolint"
      say "  hadolint       installed $release_tag -> $bin_dir/hadolint (checksum verified)"; reportPath
    else
      say "  hadolint       NOT INSTALLED: checksum mismatch"
    fi
  else
    say "  hadolint       MISSING  download failed: $HADOLINT_REPO_URL/releases"
  fi
  rm -rf "$download_dir"
}

installRuff() {
  if hasTool ruff; then printf '  %-14s ok\n' ruff; return 0; fi
  if [ "$install_tools" = 0 ]; then printf '  %-14s MISSING (skipped: --no-tools)\n' ruff; return 0; fi
  if command -v uv >/dev/null 2>&1; then
    if [ "$dry_run" = 1 ]; then say "  ruff           (dry-run) would run: uv tool install ruff"; return 0; fi
    if uv tool install --quiet ruff >/dev/null 2>&1; then say "  ruff           installed with uv tool -> $bin_dir/ruff"; reportPath
    else say "  ruff           MISSING  'uv tool install ruff' failed"; fi
    return 0
  fi
  local platform target_name archive_name release_tag download_dir expected_sum
  platform="$(platformName)"
  case "$platform" in
    "linux x86_64") target_name=x86_64-unknown-linux-gnu ;;
    "linux arm64") target_name=aarch64-unknown-linux-gnu ;;
    "macos x86_64") target_name=x86_64-apple-darwin ;;
    "macos arm64") target_name=aarch64-apple-darwin ;;
    *) printf '  %-14s MISSING  install manually: %s/releases\n' ruff "$RUFF_REPO_URL"; return 0 ;;
  esac
  archive_name="ruff-$target_name.tar.gz"
  release_tag="$(findLatestTag "$RUFF_REPO_URL")"
  if [ -z "$release_tag" ]; then printf '  %-14s MISSING  could not reach GitHub (offline?)\n' ruff; return 0; fi
  if [ "$dry_run" = 1 ]; then say "  ruff           (dry-run) would install $release_tag -> $bin_dir/ruff"; return 0; fi
  download_dir="$(mktemp -d)"
  if downloadFile "$RUFF_REPO_URL/releases/download/$release_tag/$archive_name" "$download_dir/$archive_name" \
     && downloadFile "$RUFF_REPO_URL/releases/download/$release_tag/$archive_name.sha256" "$download_dir/sum"; then
    expected_sum="$(cut -d' ' -f1 "$download_dir/sum")"
    if [ "$expected_sum" = "$(computeSha256 "$download_dir/$archive_name")" ] \
       && tar -xzf "$download_dir/$archive_name" -C "$download_dir"; then
      mkdir -p "$bin_dir"
      install -m 0755 "$download_dir/ruff-$target_name/ruff" "$bin_dir/ruff"
      say "  ruff           installed $release_tag -> $bin_dir/ruff (checksum verified)"; reportPath
    else
      say "  ruff           NOT INSTALLED: checksum mismatch or bad archive"
    fi
  else
    say "  ruff           MISSING  download failed: $RUFF_REPO_URL/releases"
  fi
  rm -rf "$download_dir"
}

installSystemLinters() {
  local ros_distro="" missing_tools=() missing_packages=() tool_name package_name
  for ros_setup in /opt/ros/*/setup.bash; do [ -f "$ros_setup" ] && ros_distro="$(basename "$(dirname "$ros_setup")")"; done
  # tool:apt-package:brew-package   (brew "-" = not available there)
  local system_linters=(
    "clang-format:clang-format:clang-format"
    "clang-tidy:clang-tidy:llvm"
    "run-clang-tidy:clang-tidy:llvm"
  )
  if [ -n "$ros_distro" ]; then
    system_linters+=("check_urdf:liburdfdom-tools:-" "xacro:ros-$ros_distro-xacro:-")
  fi
  for entry in "${system_linters[@]}"; do
    tool_name="${entry%%:*}"
    if hasTool "$tool_name" || { [ -n "$ros_distro" ] && [ -x "/opt/ros/$ros_distro/bin/$tool_name" ]; }; then
      printf '  %-14s ok\n' "$tool_name"; continue
    fi
    if command -v apt-get >/dev/null 2>&1; then package_name="$(cut -d: -f2 <<< "$entry")"
    elif command -v brew >/dev/null 2>&1; then package_name="$(cut -d: -f3 <<< "$entry")"
    else package_name="-"; fi
    printf '  %-14s MISSING\n' "$tool_name"
    missing_tools+=("$tool_name")
    if [ "$package_name" != "-" ] && [[ " ${missing_packages[*]} " != *" $package_name "* ]]; then missing_packages+=("$package_name"); fi
  done
  [ "${#missing_tools[@]}" -gt 0 ] || return 0
  local install_command
  if command -v apt-get >/dev/null 2>&1; then install_command="sudo apt-get install -y ${missing_packages[*]}"
  elif command -v brew >/dev/null 2>&1; then install_command="brew install ${missing_packages[*]}"
  else say "  install ${missing_tools[*]} with your package manager"; return 0; fi
  if [ "$install_tools" = 1 ] && [ "$dry_run" = 0 ] && [ -t 0 ] && [ -t 1 ]; then
    printf '  Install them now with: %s ? [y/N] ' "$install_command"
    local answer=""; read -r answer || true
    if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
      if $install_command; then say "  system linters installed"; else say "  install failed; run it yourself: $install_command"; fi
      return 0
    fi
  fi
  say "  to install: $install_command"
}

say "Linters:"
installRuff
installHadolint
installSystemLinters
say "  eslint, prettier, typescript: per project, via npm install (see the js-ts stack)"
say ""

# --- copy files ---------------------------------------------------------------------
say "Installing $source_dir -> $dest_dir"
run mkdir -p "$dest_dir"
# File lists are computed with python3 (already required) so a missing or odd find/grep can never
# turn into "every file left the repo".
listRepoFiles() {
  python3 - "$source_dir" <<'PY'
import os, sys
root_dir = sys.argv[1]
relative_paths = []
for dir_path, _dir_names, file_names in os.walk(root_dir):
    for file_name in file_names:
        relative_paths.append(os.path.relpath(os.path.join(dir_path, file_name), root_dir))
print("\n".join(sorted(relative_paths)))
PY
}
listStaleFiles() { # files in the old manifest that are not in $new_manifest
  NEW_MANIFEST="$new_manifest" python3 - "$manifest_file" <<'PY'
import os, sys
new_paths = {line.strip() for line in os.environ["NEW_MANIFEST"].splitlines() if line.strip()}
if not new_paths:
    sys.exit("empty repo file list: refusing to compute stale files")
with open(sys.argv[1]) as manifest_handle:
    old_paths = [line.strip() for line in manifest_handle if line.strip()]
print("\n".join(path for path in old_paths if path not in new_paths))
PY
}
new_manifest="$(listRepoFiles)"
if [ -z "$new_manifest" ]; then say "ERROR: found no files in $source_dir; nothing installed or removed."; exit 1; fi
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
  stale_files="$(listStaleFiles)"
  while IFS= read -r relative_path; do
    [ -n "$relative_path" ] || continue
    if [ -e "$dest_dir/$relative_path" ]; then
      backupFile "$relative_path"
      run rm -f "$dest_dir/$relative_path"
      parent_dir="$(dirname "$dest_dir/$relative_path")"
      while [ "$parent_dir" != "$dest_dir" ] && [ "$dry_run" = 0 ] && rmdir "$parent_dir" 2>/dev/null; do
        parent_dir="$(dirname "$parent_dir")"
      done
      say "  removed   $relative_path (no longer in the repo)"; changed=1
    fi
  done <<< "$stale_files"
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

# --- short commands on PATH: practices-check, practices-setup ---------------------------
for command_entry in "practices-check:check.sh" "practices-setup:setup.sh"; do
  command_link="$bin_dir/${command_entry%%:*}"
  command_target="$repo_dir/scripts/${command_entry#*:}"
  if [ -L "$command_link" ] && [ "$(readlink "$command_link")" = "$command_target" ]; then continue; fi
  if [ -e "$command_link" ] && [ ! -L "$command_link" ]; then
    say "  WARNING: $command_link exists and is not a symlink; left alone."; continue
  fi
  run mkdir -p "$bin_dir"
  run ln -sfn "$command_target" "$command_link"
  say "  linked    ${command_link/#$HOME/\~} -> scripts/${command_entry#*:}"; changed=1
done
reportPath

if [ "$changed" = 0 ]; then
  say "Already up to date."
else
  if [ -d "$backup_dir" ]; then say "Backups of replaced/removed files: $backup_dir"; fi
  say "Done. Start a new Claude Code session to load the changes."
fi
