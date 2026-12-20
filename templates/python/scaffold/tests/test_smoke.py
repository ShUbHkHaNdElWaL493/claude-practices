"""Mandatory smoke test (claude_practices): every module of the project's packages imports cleanly.

It finds the packages by itself (under src/ if that exists, otherwise at the project root), so it
works for any layout. It catches syntax errors, broken imports and import-time crashes in modules
that have no tests of their own yet.
"""

import importlib
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCE_ROOT = PROJECT_ROOT / "src" if (PROJECT_ROOT / "src").is_dir() else PROJECT_ROOT
EXCLUDED_DIRS = {"tests", "test", "docs", "build", "install", "log", "node_modules", "scripts"}


def findModuleNames() -> list[str]:
    module_names = []
    for package_dir in sorted(SOURCE_ROOT.iterdir()):
        if (
            not (package_dir / "__init__.py").is_file()
            or package_dir.name in EXCLUDED_DIRS
            or package_dir.name.startswith(".")
        ):
            continue
        for module_path in sorted(package_dir.rglob("*.py")):
            relative_parts = module_path.relative_to(SOURCE_ROOT).with_suffix("").parts
            if relative_parts[-1] == "__main__":
                continue
            if relative_parts[-1] == "__init__":
                relative_parts = relative_parts[:-1]
            module_names.append(".".join(relative_parts))
    return module_names


MODULE_NAMES = findModuleNames()


@pytest.mark.parametrize("module_name", MODULE_NAMES or [None])
def testModuleImports(module_name):
    if module_name is None:
        pytest.skip("no Python packages found")
    if str(SOURCE_ROOT) not in sys.path:
        sys.path.insert(0, str(SOURCE_ROOT))
    importlib.import_module(module_name)
