#!/usr/bin/env python3
"""claude_practices workspace tooling (stdlib only). Called by setup.sh, check.sh and add-workflow.sh.

  setup    [--dir D] [--ros-distro X] STACK...   set up / extend the workspace in D (default: cwd)
  check    [--dir D] [--stack S] [--lines N]     run the local CI checks (same commands as the workflows)
  workflow [--dir D] [--replace] github|gitlab   write the CI workflow for the workspace's stacks
  list                                           list the available stacks

setup only ever creates files that do not exist yet. The only things it changes in existing files
are merges: CLAUDE.md stack sections are appended, .claude/settings.json is unioned, and lines are
appended to .gitignore.
"""

import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from merge_settings import mergeFiles  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = REPO_ROOT / "templates"
WORKFLOWS_DIR = REPO_ROOT / "workflows"
GITIGNORE_MARK = "# added by claude_practices"
SKIPPED_DIRS = {
    ".git", ".claude", "node_modules", ".venv", "build", "install", "log",
    "dist", "coverage", "__pycache__", ".pytest_cache", ".ruff_cache", "_deps",
}
EXIT_FAILED = 1
EXIT_UNVERIFIED = 3


# ---------------------------------------------------------------- helpers
def availableStacks():
    return sorted(p.name for p in TEMPLATES_DIR.iterdir() if p.is_dir() and not p.name.startswith("_"))


def loadStack(stack_name):
    spec_path = TEMPLATES_DIR / stack_name / "stack.json"
    return json.loads(spec_path.read_text()) if spec_path.exists() else {}


def toSlug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "project"


RESERVED_MODULE_NAMES = {"py", "pytest", "test", "tests", "src", "setup", "build", "install", "log", "main"}


def toPackageName(project_slug):
    package_name = re.sub(r"[^a-z0-9]+", "_", project_slug.lower()).strip("_")
    if not package_name[:1].isalpha():
        package_name = "pkg_" + package_name
    # Don't shadow stdlib/tooling modules (e.g. a folder named "py" or "json").
    if package_name in RESERVED_MODULE_NAMES or package_name in getattr(sys, "stdlib_module_names", ()):
        package_name += "_pkg"
    return package_name


def renderText(text, values):
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def iterProjectFiles(root_dir):
    """Relative posix paths of the project's files, skipping build/vendor/tool dirs."""
    for dir_path, dir_names, file_names in os.walk(root_dir):
        dir_names[:] = [d for d in dir_names if d not in SKIPPED_DIRS]
        for file_name in file_names:
            yield Path(dir_path, file_name).relative_to(root_dir).as_posix()


def matchGlob(relative_path, pattern):
    # fnmatch's * also matches "/", so "src/**/*.ts" -> "src/*.ts" covers every depth.
    return any(fnmatch.fnmatch(relative_path, p) for p in {pattern, pattern.replace("**/", "")})


def findTool(tool_name, ros_distro=None):
    if shutil.which(tool_name):
        return True
    return bool(ros_distro) and (Path("/opt/ros") / ros_distro / "bin" / tool_name).exists()


def loadWorkspace(target_dir):
    workspace_file = target_dir / ".claude" / "workspace.json"
    if not workspace_file.exists():
        sys.exit(f"No {workspace_file}: run /setup <stacks> (scripts/setup.sh) in this workspace first.")
    return json.loads(workspace_file.read_text())


class Report:
    def __init__(self, root_dir):
        self.root_dir = root_dir
        self.created, self.kept, self.merged = [], [], []

    def relative(self, path):
        return os.path.relpath(path, self.root_dir)

    def show(self):
        for label, items in (("created", self.created), ("merged", self.merged), ("kept (already existed, not modified)", self.kept)):
            if items:
                print(f"  {label}: " + ", ".join(self.relative(p) for p in items))


def copyMissing(source_dir, dest_dir, values, report):
    """Copy a template tree, creating only files that do not exist yet."""
    if not source_dir.is_dir():
        return
    for source_path in sorted(source_dir.rglob("*")):
        if source_path.is_dir():
            continue
        dest_path = dest_dir / renderText(source_path.relative_to(source_dir).as_posix(), values)
        if dest_path.exists():
            report.kept.append(dest_path)
            continue
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_path.write_text(renderText(source_path.read_text(), values))
        if os.access(source_path, os.X_OK) or source_path.suffix == ".sh":
            dest_path.chmod(0o755)
        report.created.append(dest_path)


# ---------------------------------------------------------------- mandatory-test checkers
def checkCppTests(root_dir):
    cmake_files = [root_dir / p for p in iterProjectFiles(root_dir) if p.endswith("CMakeLists.txt")]
    if not cmake_files:
        return ["no CMakeLists.txt found"]
    cmake_text = "\n".join(p.read_text(errors="ignore") for p in cmake_files)
    problems = []
    if not re.search(r"\bGTest\b|gtest", cmake_text):
        problems.append("GoogleTest is not used (find_package(GTest) / FetchContent googletest)")
    if not re.search(r"gtest_discover_tests|gtest_add_tests|\badd_test\s*\(", cmake_text):
        problems.append("no test registered with ctest (gtest_discover_tests)")
    if not any(re.match(r"(.*/)?tests?/.*\.(cpp|cc)$", p) for p in iterProjectFiles(root_dir)):
        problems.append("no test sources in tests/")
    return problems


LINT_TEST_FILES = {"test_flake8.py", "test_pep257.py", "test_copyright.py", "test_xmllint.py"}


def checkRosPackages(root_dir):
    src_dir = root_dir / "src"
    package_files = sorted(src_dir.rglob("package.xml")) if src_dir.is_dir() else []
    package_files = [p for p in package_files if not SKIPPED_DIRS.intersection(p.relative_to(root_dir).parts)]
    if not package_files:
        return ["no ROS packages under src/"]
    problems = []
    for package_file in package_files:
        package_dir = package_file.parent
        package_xml = package_file.read_text(errors="ignore")
        name_match = re.search(r"<name>\s*([^<\s]+)\s*</name>", package_xml)
        package_name = name_match.group(1) if name_match else package_dir.name
        type_match = re.search(r"<build_type>\s*([^<\s]+)\s*</build_type>", package_xml)
        build_type = type_match.group(1) if type_match else "ament_cmake"
        test_dir = package_dir / "test"
        test_files = sorted(test_dir.rglob("*")) if test_dir.is_dir() else []
        unit_tests = [p for p in test_files if p.is_file() and p.name not in LINT_TEST_FILES
                      and (p.suffix in {".cpp", ".cc"} or (p.suffix == ".py" and p.name.startswith("test")))]
        executables = []
        if build_type == "ament_python":
            if not {"test_flake8.py", "test_pep257.py"} <= {p.name for p in test_files}:
                problems.append(f"{package_name}: missing ament lint tests (test/test_flake8.py, test/test_pep257.py)")
            module_dir = package_dir / package_name
            has_code = module_dir.is_dir() and any(
                p.name != "__init__.py" or p.stat().st_size > 0 for p in module_dir.rglob("*.py"))
            setup_file = package_dir / "setup.py"
            if setup_file.exists():
                executables = re.findall(r"['\"]\s*([\w\-]+)\s*=\s*[\w.]+:\w+", setup_file.read_text(errors="ignore"))
        else:
            cmake_file = package_dir / "CMakeLists.txt"
            cmake_text = cmake_file.read_text(errors="ignore") if cmake_file.exists() else ""
            if "ament_lint_auto" not in cmake_text:
                problems.append(f"{package_name}: no ament_lint_auto lint tests in CMakeLists.txt")
            has_code = any(p.suffix in {".cpp", ".cc", ".py"} and "test" not in p.relative_to(package_dir).parts[:1]
                           and p.parts[-2] != "launch" for p in package_dir.rglob("*") if p.is_file())
            executables = [e for e in re.findall(r"add_executable\(\s*([\w\-]+)", cmake_text)]
        if has_code and not unit_tests:
            problems.append(f"{package_name}: has code but no unit tests in test/")
        # One launch smoke test per package that has nodes (not one per node).
        launch_tests = [p for p in test_files if p.suffix == ".py" and "launch" in p.name]
        if executables and not launch_tests:
            problems.append(f"{package_name}: has nodes ({', '.join(executables)}) but no launch smoke test "
                            f"(test/test_{package_name}_launch.py)")
    return problems


CHECKERS = {"cppTests": checkCppTests, "rosPackages": checkRosPackages}


def checkConfig(root_dir, config_check):
    file_path = root_dir / config_check["file"]
    if not file_path.exists():
        return f"MISSING {config_check['file']}"
    missing_items = [s for s in config_check.get("contains", []) if s not in file_path.read_text(errors="ignore")]
    if config_check.get("json_keys"):
        try:
            data = json.loads(file_path.read_text())
        except json.JSONDecodeError:
            return f"{config_check['file']}: not valid JSON"
        for dotted_key in config_check["json_keys"]:
            node = data
            for key_part in dotted_key.split("."):
                node = node.get(key_part) if isinstance(node, dict) else None
            if node is None:
                missing_items.append(dotted_key)
    return f"{config_check['file']}: missing {', '.join(missing_items)}" if missing_items else None


# ---------------------------------------------------------------- setup
def cmdSetup(args):
    target_dir = Path(args.dir or os.getcwd()).expanduser().resolve()
    if target_dir in (Path.home().resolve(), Path("/")):
        sys.exit(f"Refusing to set up {target_dir}: cd into a project folder first.")
    if not target_dir.is_dir():
        sys.exit(f"{target_dir} is not a directory (setup never creates the workspace folder).")
    unknown_stacks = [s for s in args.stacks if s not in availableStacks()]
    if unknown_stacks:
        sys.exit(f"Unknown stack(s): {', '.join(unknown_stacks)}. Available: {', '.join(availableStacks())}")

    workspace_file = target_dir / ".claude" / "workspace.json"
    workspace = json.loads(workspace_file.read_text()) if workspace_file.exists() else {}
    project_slug = workspace.get("project") or toSlug(target_dir.name)
    values = {
        "PROJECT": project_slug,
        "PKG": workspace.get("pkg") or toPackageName(project_slug),
        "ROS_DISTRO": args.ros_distro or workspace.get("ros_distro") or os.environ.get("ROS_DISTRO") or "jazzy",
    }
    stacks = list(dict.fromkeys(workspace.get("stacks", []) + args.stacks))
    # In a ROS workspace, src/<pkg>/ is the ROS package, so the plain Python package gets a suffix.
    values["PY_PKG"] = values["PKG"] + "_py" if "ros" in stacks else values["PKG"]
    report = Report(target_dir)

    # Decide per stack, before anything is copied, whether the folder already has code for it.
    project_files = list(iterProjectFiles(target_dir))
    has_code = {
        s: any(matchGlob(f, g) for f in project_files for g in loadStack(s).get("source_globs", []))
        for s in args.stacks
    }

    # 1. CLAUDE.md: base part once, then each missing stack section (marker based).
    claude_md = target_dir / "CLAUDE.md"
    original_text = claude_md.read_text() if claude_md.exists() else ""
    new_text = original_text or renderText((TEMPLATES_DIR / "_base" / "CLAUDE.md.part").read_text(), values)
    for stack_name in args.stacks:
        if f"<!-- stack:{stack_name} -->" not in new_text:
            stack_part = renderText((TEMPLATES_DIR / stack_name / "CLAUDE.md.part").read_text(), values)
            new_text = new_text.rstrip("\n") + "\n\n" + stack_part
    if new_text != original_text:
        claude_md.write_text(new_text if new_text.endswith("\n") else new_text + "\n")
        (report.merged if original_text else report.created).append(claude_md)
    else:
        report.kept.append(claude_md)

    # 2. .claude/settings.json: existing + base + stacks, unioned (never removes anything).
    settings_file = target_dir / ".claude" / "settings.json"
    settings_before = settings_file.read_text() if settings_file.exists() else None
    merged_settings = mergeFiles(
        [settings_file, TEMPLATES_DIR / "_base/.claude/settings.json"]
        + [TEMPLATES_DIR / s / ".claude/settings.json" for s in args.stacks]
    )
    settings_after = json.dumps(merged_settings, indent=2) + "\n"
    settings_file.parent.mkdir(parents=True, exist_ok=True)
    if settings_before != settings_after:
        settings_file.write_text(settings_after)
        (report.merged if settings_before else report.created).append(settings_file)
    else:
        report.kept.append(settings_file)

    # 3. Missing files only: hooks, project skills, scaffold (config + mandatory tests), example code.
    copyMissing(TEMPLATES_DIR / "_base" / "scaffold", target_dir, values, report)
    for stack_name in args.stacks:
        stack_dir = TEMPLATES_DIR / stack_name
        copyMissing(stack_dir / ".claude" / "hooks", target_dir / ".claude" / "hooks", values, report)
        copyMissing(stack_dir / ".claude" / "skills", target_dir / ".claude" / "skills", values, report)
        copyMissing(stack_dir / "scaffold", target_dir, values, report)
        if not has_code[stack_name]:
            copyMissing(stack_dir / "example", target_dir, values, report)

    # 4. .gitignore: append missing lines.
    gitignore_file = target_dir / ".gitignore"
    existing_lines = gitignore_file.read_text().splitlines() if gitignore_file.exists() else []
    wanted_lines = []
    for part_file in [TEMPLATES_DIR / "_base/gitignore.part"] + [TEMPLATES_DIR / s / "gitignore.part" for s in stacks]:
        if part_file.exists():
            wanted_lines += [line for line in part_file.read_text().splitlines() if line.strip()]
    missing_lines = [line for line in dict.fromkeys(wanted_lines) if line not in existing_lines]
    if missing_lines:
        block = ([] if GITIGNORE_MARK in existing_lines else [GITIGNORE_MARK]) + missing_lines
        prefix = "\n" if existing_lines and existing_lines[-1].strip() else ""
        with gitignore_file.open("a") as gitignore_handle:
            gitignore_handle.write(prefix + "\n".join(block) + "\n")
        (report.merged if existing_lines else report.created).append(gitignore_file)

    # 5. Record the workspace.
    workspace.update({
        "project": project_slug,
        "pkg": values["PKG"],
        "stacks": stacks,
        "created": workspace.get("created") or date.today().isoformat(),
    })
    if "ros" in stacks:
        workspace["ros_distro"] = values["ROS_DISTRO"]
    workspace_file.write_text(json.dumps(workspace, indent=2) + "\n")

    # ------------------------------------------------------------ report
    print(f"Workspace: {target_dir}\nStacks: {', '.join(stacks)}\n")
    print("Files:")
    report.show()
    print("\nExample code:")
    for stack_name in args.stacks:
        state = ("existing code found: not added" if has_code[stack_name]
                 else "no existing code: example code + tests added")
        print(f"  [{stack_name}] {state}")

    config_lines = []
    for stack_name in args.stacks:
        for config_check in loadStack(stack_name).get("config_checks", []):
            problem = checkConfig(target_dir, config_check)
            if problem:
                config_lines.append(f"  [{stack_name}] {problem}\n      → {config_check['hint']}")
    if config_lines:
        print("\nConfig to complete in existing files:")
        print("\n".join(config_lines))
    else:
        print("\nConfig: OK")

    print("\nMandatory tests:")
    for stack_name in args.stacks:
        for mandatory_test in loadStack(stack_name).get("mandatory_tests", []):
            if "checker" in mandatory_test:
                problems = CHECKERS[mandatory_test["checker"]](target_dir)
            else:
                match_count = sum(matchGlob(f, mandatory_test["path"]) for f in iterProjectFiles(target_dir))
                min_count = mandatory_test.get("min_count", 1)
                problems = [] if match_count >= min_count else [f"{mandatory_test['path']}: found {match_count}, need ≥ {min_count}"]
            status = "OK     " if not problems else "MISSING"
            print(f"  {status} [{stack_name}] {mandatory_test['desc']}")
            for problem in problems:
                print(f"          - {problem}")

    printMissingTools(stacks, values["ROS_DISTRO"])

    print("\nNext steps:")
    print("  - Complete anything marked MISSING above, then run /check (scripts/check.sh) until it passes.")
    print("  - Fill in Purpose/Layout in CLAUDE.md.")
    if not (target_dir / ".git").exists():
        print("  - Git is yours: run `git init` when you are ready (Claude will not).")
    print("  - Once the repo is hosted: /add-workflow github|gitlab")


def printMissingTools(stacks, ros_distro):
    seen_tools, missing_lines = set(), []
    for stack_name in stacks:
        for tool in loadStack(stack_name).get("tools", []):
            if tool["cmd"] in seen_tools:
                continue
            seen_tools.add(tool["cmd"])
            if not findTool(tool["cmd"], ros_distro):
                kind = "required" if tool.get("required") else "optional"
                missing_lines.append(f"  {tool['cmd']} ({kind}, {stack_name}: {tool['needed_for']})\n      install: {tool['install']}")
    if missing_lines:
        print("\nMissing tools (install them yourself; nothing was installed):")
        print("\n".join(missing_lines))
    else:
        print("\nTools: all found")


# ---------------------------------------------------------------- check
def cmdCheck(args):
    target_dir = Path(args.dir or os.getcwd()).expanduser().resolve()
    workspace = loadWorkspace(target_dir)
    ros_distro = workspace.get("ros_distro", "jazzy")
    stacks = args.stack or workspace.get("stacks", [])
    env = dict(os.environ, PRACTICES_DIR=str(REPO_ROOT))
    counts = {"PASS": 0, "FAIL": 0, "SKIPPED": 0}
    for stack_name in stacks:
        spec = loadStack(stack_name)
        install_hints = {t["cmd"]: t["install"] for t in spec.get("tools", [])}
        command_prefix = ""
        ros_missing = False
        if spec.get("ros"):
            setup_bash = Path("/opt/ros") / ros_distro / "setup.bash"
            command_prefix = f"source {setup_bash} && "
            ros_missing = not setup_bash.exists()
        passed_names = []
        for check in spec.get("checks", []):
            missing_tools = [t for t in check.get("needs", []) if not findTool(t, ros_distro)]
            if ros_missing:
                missing_tools = [f"ROS 2 {ros_distro} (/opt/ros/{ros_distro})"] + missing_tools
            if missing_tools:
                counts["SKIPPED"] += 1
                print(f"[{stack_name}] SKIPPED {check['name']}: missing {', '.join(missing_tools)}")
                for tool_name in missing_tools:
                    if tool_name in install_hints:
                        print(f"          install {tool_name}: {install_hints[tool_name]}")
                continue
            result = subprocess.run(["bash", "-c", command_prefix + check["cmd"]], cwd=target_dir, env=env,
                                    capture_output=True, text=True)
            if result.returncode == 0:
                counts["PASS"] += 1
                passed_names.append(check["name"])
            else:
                counts["FAIL"] += 1
                print(f"[{stack_name}] FAIL {check['name']} (exit {result.returncode})")
                # Strip ==== / ____ ruler padding and blank lines: they carry no information.
                output_lines = [re.sub(r"\s*[=_\-]{5,}\s*", " ", line).rstrip()
                                for line in (result.stdout + result.stderr).splitlines()]
                output_lines = [line for line in output_lines if line.strip()]
                for output_line in output_lines[-args.lines:]:
                    print(f"  | {output_line}")
        if passed_names:
            print(f"[{stack_name}] PASS: {', '.join(passed_names)}")
    for ci_file in (".github/workflows/ci.yml", ".gitlab-ci.yml"):
        if (target_dir / ci_file).exists():
            print(f"Note: {ci_file} exists; steps added to it by hand are not run here.")
    print(f"Summary: {counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIPPED']} skipped")
    if counts["FAIL"]:
        return EXIT_FAILED
    if counts["SKIPPED"]:
        print("NOT FULLY VERIFIED: install the missing tools to run the skipped checks.")
        return EXIT_UNVERIFIED
    return 0


# ---------------------------------------------------------------- workflow
def cmdWorkflow(args):
    target_dir = Path(args.dir or os.getcwd()).expanduser().resolve()
    workspace = loadWorkspace(target_dir)
    values = {
        "PROJECT": workspace.get("project", toSlug(target_dir.name)),
        "PKG": workspace.get("pkg", ""),
        "ROS_DISTRO": workspace.get("ros_distro", "jazzy"),
    }
    provider_dir = WORKFLOWS_DIR / args.provider
    chunks = [(provider_dir / "_header.yml").read_text()]
    used_stacks = []
    for stack_name in workspace.get("stacks", []):
        fragment = provider_dir / f"{stack_name}.yml"
        if fragment.exists():
            chunks.append(fragment.read_text())
            used_stacks.append(stack_name)
    if not used_stacks:
        sys.exit("No workflow templates match this workspace's stacks.")
    content = renderText("".join(chunks), values).rstrip("\n") + "\n"
    try:
        import yaml

        yaml.safe_load(content)
    except ImportError:
        pass
    dest_file = target_dir / (".github/workflows/ci.yml" if args.provider == "github" else ".gitlab-ci.yml")
    relative_dest = dest_file.relative_to(target_dir)
    if dest_file.exists() and dest_file.read_text() == content:
        print(f"{relative_dest} is already up to date.")
        return 0
    if dest_file.exists() and not args.replace:
        print(f"{relative_dest} already exists: not modified. Re-run with --replace to regenerate it "
              f"for stacks: {', '.join(used_stacks)} (the old file is kept as {relative_dest}.bak).")
        return 0
    if dest_file.exists():
        shutil.copyfile(dest_file, dest_file.with_name(dest_file.name + ".bak"))
    dest_file.parent.mkdir(parents=True, exist_ok=True)
    dest_file.write_text(content)
    print(f"Wrote {relative_dest} ({args.provider}) for stacks: {', '.join(used_stacks)}")
    print("Not committed: review it, then commit and push it yourself.")
    return 0


# ---------------------------------------------------------------- main
def main():
    parser = argparse.ArgumentParser(prog="practices", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub_parsers = parser.add_subparsers(dest="command", required=True)
    setup_parser = sub_parsers.add_parser("setup")
    setup_parser.add_argument("stacks", nargs="+")
    setup_parser.add_argument("--dir")
    setup_parser.add_argument("--ros-distro")
    setup_parser.set_defaults(handler=cmdSetup)
    check_parser = sub_parsers.add_parser("check")
    check_parser.add_argument("--dir")
    check_parser.add_argument("--stack", action="append")
    check_parser.add_argument("--lines", type=int, default=15)
    check_parser.set_defaults(handler=cmdCheck)
    workflow_parser = sub_parsers.add_parser("workflow")
    workflow_parser.add_argument("provider", choices=["github", "gitlab"])
    workflow_parser.add_argument("--dir")
    workflow_parser.add_argument("--replace", action="store_true")
    workflow_parser.set_defaults(handler=cmdWorkflow)
    sub_parsers.add_parser("list").set_defaults(handler=lambda _args: print("\n".join(availableStacks())))
    args = parser.parse_args()
    sys.exit(args.handler(args) or 0)


if __name__ == "__main__":
    main()
