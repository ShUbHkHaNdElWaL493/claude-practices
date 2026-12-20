#!/usr/bin/env python3
"""claude_practices workspace tooling (stdlib only). Called by new-workspace.sh and add-ci.sh."""

import argparse
import json
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from merge_settings import merge_files  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
CI = ROOT / "ci"
MARK = "# added by claude_practices"


def available_stacks():
    return sorted(p.name for p in TEMPLATES.iterdir() if p.is_dir() and not p.name.startswith("_"))


def slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "project"


def pkg_name(project):
    s = re.sub(r"[^a-z0-9]+", "_", project.lower()).strip("_")
    if not s or not s[0].isalpha():
        s = "pkg_" + s
    return s


def render(text, values):
    for key, val in values.items():
        text = text.replace("{{" + key + "}}", val)
    return text


class Report:
    def __init__(self):
        self.created, self.updated, self.conflicts, self.unchanged = [], [], [], []

    def show(self, root):
        def rel(p):
            return os.path.relpath(p, root)

        for label, items in (
            ("created", self.created),
            ("updated", self.updated),
            ("unchanged", self.unchanged),
        ):
            if items:
                print(f"  {label}: " + ", ".join(rel(p) for p in items))
        for p in self.conflicts:
            print(f"  CONFLICT: {rel(p)} exists and differs → template written to {rel(p)}.new")


def write_safe(dest, content, report, mode=None):
    """Write `content`, never overwriting a different existing file (that gets a .new beside it)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if dest.read_text() == content:
            report.unchanged.append(dest)
            return
        new = dest.with_name(dest.name + ".new")
        new.write_text(content)
        report.conflicts.append(dest)
        return
    dest.write_text(content)
    if mode:
        dest.chmod(mode)
    report.created.append(dest)


def copy_tree(src, dst, values, report):
    if not src.is_dir():
        return
    for path in sorted(src.rglob("*")):
        if path.is_dir():
            continue
        rel = render(str(path.relative_to(src)), values)
        mode = 0o755 if (os.access(path, os.X_OK) or path.suffix == ".sh") else None
        write_safe(dst / rel, render(path.read_text(), values), report, mode)


def cmd_new(args):
    stacks_ok = available_stacks()
    bad = [s for s in args.stacks if s not in stacks_ok]
    if bad:
        sys.exit(f"Unknown stack(s): {', '.join(bad)}. Available: {', '.join(stacks_ok)}")

    target = Path(args.dir).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    ws_file = target / ".claude" / "workspace.json"
    ws = json.loads(ws_file.read_text()) if ws_file.exists() else {}

    project = ws.get("project") or slug(target.name)
    values = {
        "PROJECT": project,
        "PKG": ws.get("pkg") or pkg_name(project),
        "ROS_DISTRO": args.ros_distro or ws.get("ros_distro") or os.environ.get("ROS_DISTRO") or "jazzy",
    }
    stacks = list(dict.fromkeys(ws.get("stacks", []) + args.stacks))
    report = Report()

    # 1. CLAUDE.md: the base part once, then each stack section that is not there yet (by marker).
    claude_md = target / "CLAUDE.md"
    text = claude_md.read_text() if claude_md.exists() else ""
    original = text
    if not text:
        text = render((TEMPLATES / "_base" / "CLAUDE.md.part").read_text(), values)
    for s in args.stacks:
        if f"<!-- stack:{s} -->" not in text:
            text = text.rstrip("\n") + "\n\n" + render((TEMPLATES / s / "CLAUDE.md.part").read_text(), values)
    if text != original:
        claude_md.write_text(text if text.endswith("\n") else text + "\n")
        (report.updated if original else report.created).append(claude_md)
    else:
        report.unchanged.append(claude_md)

    # 2. .claude/settings.json: existing + base + stacks, unioned (never removes anything).
    settings = target / ".claude" / "settings.json"
    existed = settings.exists()
    before = settings.read_text() if existed else None
    merged = merge_files(
        [settings, TEMPLATES / "_base/.claude/settings.json"]
        + [TEMPLATES / s / ".claude/settings.json" for s in args.stacks]
    )
    settings.parent.mkdir(parents=True, exist_ok=True)
    after = json.dumps(merged, indent=2) + "\n"
    if before != after:
        settings.write_text(after)
        (report.updated if existed else report.created).append(settings)
    else:
        report.unchanged.append(settings)

    # 3. Hooks and scaffold files (base scaffold + each stack's).
    copy_tree(TEMPLATES / "_base" / "scaffold", target, values, report)
    for s in args.stacks:
        copy_tree(TEMPLATES / s / ".claude" / "hooks", target / ".claude" / "hooks", values, report)
        copy_tree(TEMPLATES / s / "scaffold", target, values, report)

    # 4. .gitignore: append the missing lines.
    gi = target / ".gitignore"
    have = gi.read_text().splitlines() if gi.exists() else []
    want = []
    for part in [TEMPLATES / "_base/gitignore.part"] + [TEMPLATES / s / "gitignore.part" for s in stacks]:
        if part.exists():
            want += [line for line in part.read_text().splitlines() if line.strip()]
    missing = [line for line in dict.fromkeys(want) if line not in have]
    if missing:
        block = ([] if MARK in have else [MARK]) + missing
        prefix = "\n" if have and have[-1].strip() else ""
        with gi.open("a") as fh:
            fh.write(prefix + "\n".join(block) + "\n")
        (report.updated if have else report.created).append(gi)

    # 5. Record the workspace.
    ws.update(
        {
            "project": project,
            "pkg": values["PKG"],
            "stacks": stacks,
            "created": ws.get("created") or date.today().isoformat(),
        }
    )
    if "cpp-ros" in stacks:
        ws["ros_distro"] = values["ROS_DISTRO"]
    ws_file.write_text(json.dumps(ws, indent=2) + "\n")

    print(f"Workspace: {target}  stacks: {', '.join(stacks)}")
    report.show(target)
    print("\nNext steps:")
    tips = {
        "python": "uv sync && uv run pytest",
        "js-ts": "npm install && npm test",
        "cpp-ros": f"source /opt/ros/{values['ROS_DISTRO']}/setup.bash && "
        "rosdep install --from-paths ros --ignore-src -y && "
        "colcon build --base-paths ros && colcon test --base-paths ros && colcon test-result --verbose",
        "docker": "bash tests/container_smoke.sh",
    }
    for s in args.stacks:
        if s in tips:
            print(f"  [{s}] {tips[s]}")
    print("  Fill in Purpose/Layout in CLAUDE.md.")
    if not (target / ".git").exists():
        print("  Git is up to you: run `git init` yourself when you are ready (Claude will not).")
    print("  Once the repo is hosted: /add-ci github|gitlab  (or scripts/add-ci.sh <dir> github|gitlab)")
    if report.conflicts:
        print("\n  Review the *.new files and merge them by hand, then delete them.")


def cmd_ci(args):
    target = Path(args.dir).expanduser().resolve()
    ws_file = target / ".claude" / "workspace.json"
    if not ws_file.exists():
        sys.exit(f"No {ws_file}. Run new-workspace.sh on this directory first.")
    ws = json.loads(ws_file.read_text())
    values = {
        "PROJECT": ws.get("project", slug(target.name)),
        "PKG": ws.get("pkg", ""),
        "ROS_DISTRO": ws.get("ros_distro", "jazzy"),
    }
    src = CI / args.provider
    chunks = [(src / "_header.yml").read_text()]
    used = []
    for s in ws.get("stacks", []):
        frag = src / f"{s}.yml"
        if frag.exists():
            chunks.append(frag.read_text())
            used.append(s)
    if not used:
        sys.exit("No CI templates match this workspace's stacks.")
    content = render("".join(chunks), values).rstrip("\n") + "\n"
    dest = target / (".github/workflows/ci.yml" if args.provider == "github" else ".gitlab-ci.yml")
    report = Report()
    write_safe(dest, content, report)
    try:
        import yaml  # optional check

        yaml.safe_load(content)
    except ImportError:
        pass
    print(f"CI ({args.provider}) for stacks: {', '.join(used)}")
    report.show(target)
    print("Not committed: review the file and commit/push it yourself.")


def main():
    ap = argparse.ArgumentParser(prog="practices")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new", help="create or extend a workspace")
    n.add_argument("dir")
    n.add_argument("stacks", nargs="+")
    n.add_argument("--ros-distro")
    n.set_defaults(func=cmd_new)
    c = sub.add_parser("ci", help="add CI config")
    c.add_argument("dir")
    c.add_argument("provider", choices=["github", "gitlab"])
    c.set_defaults(func=cmd_ci)
    sub.add_parser("list", help="list stacks").set_defaults(func=lambda a: print("\n".join(available_stacks())))
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
