#!/usr/bin/env python3
"""Validate a ROS 2 workspace's non-code files (claude_practices).

- XML (package.xml, launch .xml, .urdf, .xacro, .sdf, .srdf, .world) must be well-formed
- YAML (params, launch .yaml) must parse
- every robot model (*.urdf, *.urdf.xacro) must expand with xacro and pass check_urdf

Run it from the workspace root after `colcon build`, with install/setup.bash sourced, so that
$(find <pkg>) in xacro files resolves:  python3 tools/check_ros_files.py [src]
"""

import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ElementTree
from pathlib import Path

XML_SUFFIXES = {".xml", ".urdf", ".xacro", ".sdf", ".srdf", ".world", ".launch"}
YAML_SUFFIXES = {".yaml", ".yml"}
SKIPPED_DIRS = {"build", "install", "log", ".git", "node_modules", ".venv", "__pycache__"}


def iterFiles(root_dir: Path):
    for file_path in sorted(root_dir.rglob("*")):
        relative_parts = file_path.relative_to(root_dir).parts
        if file_path.is_file() and not SKIPPED_DIRS.intersection(relative_parts):
            yield file_path


def checkXml(file_path: Path) -> str | None:
    try:
        ElementTree.parse(file_path)
    except ElementTree.ParseError as parse_error:
        return f"invalid XML: {parse_error}"
    return None


def checkYaml(file_path: Path) -> str | None:
    try:
        import yaml
    except ImportError:
        return None
    try:
        list(yaml.safe_load_all(file_path.read_text()))
    except yaml.YAMLError as yaml_error:
        return f"invalid YAML: {yaml_error}"
    return None


def checkRobotModel(file_path: Path) -> str | None:
    if not shutil.which("check_urdf"):
        return None
    with tempfile.NamedTemporaryFile("w", suffix=".urdf", delete=False) as urdf_file:
        urdf_path = Path(urdf_file.name)
    try:
        if file_path.name.endswith(".xacro"):
            if not shutil.which("xacro"):
                return None
            xacro_result = subprocess.run(
                ["xacro", str(file_path), "-o", str(urdf_path)], capture_output=True, text=True
            )
            if xacro_result.returncode != 0:
                return f"xacro failed: {xacro_result.stderr.strip()[-500:]}"
        else:
            shutil.copyfile(file_path, urdf_path)
        urdf_result = subprocess.run(["check_urdf", str(urdf_path)], capture_output=True, text=True)
        if urdf_result.returncode != 0 or "Successfully Parsed" not in urdf_result.stdout:
            return f"check_urdf failed: {(urdf_result.stderr or urdf_result.stdout).strip()[-500:]}"
    finally:
        urdf_path.unlink(missing_ok=True)
    return None


def main() -> int:
    root_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "src")
    if not root_dir.is_dir():
        print(f"no {root_dir}/ directory: nothing to check")
        return 0
    problems = []
    checked_count = 0
    for file_path in iterFiles(root_dir):
        suffix = file_path.suffix.lower()
        if suffix in XML_SUFFIXES:
            checked_count += 1
            problem = checkXml(file_path)
            if problem is None and (file_path.name.endswith((".urdf", ".urdf.xacro"))):
                problem = checkRobotModel(file_path)
        elif suffix in YAML_SUFFIXES:
            checked_count += 1
            problem = checkYaml(file_path)
        else:
            continue
        if problem:
            problems.append(f"{file_path}: {problem}")
    for problem in problems:
        print(problem)
    print(f"checked {checked_count} XML/YAML/URDF files, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
