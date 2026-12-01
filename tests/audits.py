"""Static-audit helpers (T-6). Each audit takes source text and returns violations.

They are tested on synthetic sources first and then run on the real ``src/`` tree.
"""

from __future__ import annotations

import ast
import re
from collections.abc import Iterator
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parent.parent / "src" / "actiontrack"

_CLOCK_METHODS = {"today", "now", "utcnow"}
_TIME_FUNCTIONS = {"time", "time_ns"}


def iter_sources(root: Path) -> Iterator[Path]:
    """Yield every Python file under ``root`` in sorted order."""
    yield from sorted(root.rglob("*.py"))


def module_of(path: Path, root: Path = SRC_ROOT) -> str:
    """Return the top-level module folder name of ``path`` ('' for the package root)."""
    relative = path.relative_to(root)
    return relative.parts[0] if len(relative.parts) > 1 else ""


def find_clock_reads(source: str) -> list[int]:
    """Return line numbers of calls that read the system clock (NFR-1).

    Matches on what a name is bound to, not on the name itself, so an aliased
    ``from datetime import date as d`` followed by ``d.today()`` is found, and an
    injected ``clock.today()`` is not.
    """
    tree = ast.parse(source)
    datetime_modules: set[str] = set()
    time_modules: set[str] = set()
    datetime_classes: set[str] = set()
    time_functions: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "datetime":
                    datetime_modules.add(alias.asname or alias.name)
                if alias.name == "time":
                    time_modules.add(alias.asname or alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module == "datetime":
            for alias in node.names:
                if alias.name in {"date", "datetime"}:
                    datetime_classes.add(alias.asname or alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module == "time":
            for alias in node.names:
                if alias.name in _TIME_FUNCTIONS:
                    time_functions.add(alias.asname or alias.name)
    lines: list[int] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Name) and func.id in time_functions:
            lines.append(node.lineno)
        elif isinstance(func, ast.Attribute):
            owner = func.value
            if func.attr in _CLOCK_METHODS and isinstance(owner, ast.Name):
                if owner.id in datetime_classes:
                    lines.append(node.lineno)
            elif func.attr in _CLOCK_METHODS and isinstance(owner, ast.Attribute):
                if isinstance(owner.value, ast.Name) and owner.value.id in datetime_modules:
                    lines.append(node.lineno)
            elif func.attr in _TIME_FUNCTIONS and isinstance(owner, ast.Name):
                if owner.id in time_modules:
                    lines.append(node.lineno)
    return sorted(lines)


def find_print_or_exit(source: str) -> list[int]:
    """Return line numbers of ``print``, ``sys.exit``, ``exit``, ``quit`` or ``raise SystemExit``."""
    tree = ast.parse(source)
    lines: list[int] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in {"print", "exit", "quit"}:
                lines.append(node.lineno)
            elif (
                isinstance(func, ast.Attribute)
                and func.attr == "exit"
                and isinstance(func.value, ast.Name)
                and func.value.id == "sys"
            ):
                lines.append(node.lineno)
        elif isinstance(node, ast.Raise) and node.exc is not None:
            target = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
            if isinstance(target, ast.Name) and target.id == "SystemExit":
                lines.append(node.lineno)
    return sorted(lines)


def find_imports_of(source: str, names: set[str]) -> list[int]:
    """Return line numbers that import any top-level module in ``names``."""
    tree = ast.parse(source)
    lines: list[int] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(alias.name.split(".")[0] in names for alias in node.names):
                lines.append(node.lineno)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            if node.module.split(".")[0] in names:
                lines.append(node.lineno)
    return sorted(lines)


def find_nonliteral_sql(source: str) -> list[int]:
    """Return line numbers of ``execute``-style calls whose SQL is not a string literal (S-2)."""
    tree = ast.parse(source)
    lines: list[int] = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in {"execute", "executemany", "executescript"}
        ):
            first = node.args[0] if node.args else None
            literal = isinstance(first, ast.Constant) and isinstance(first.value, str)
            if not literal:
                lines.append(node.lineno)
    return sorted(lines)


_SQL_PAGING = re.compile(r"\b(LIMIT|OFFSET)\b", re.IGNORECASE)


def find_paging(source: str) -> list[int]:
    """Return line numbers with SQL ``LIMIT``/``OFFSET`` or a constant slice like ``[:50]`` (LIST-4)."""
    tree = ast.parse(source)
    lines: list[int] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if _SQL_PAGING.search(node.value):
                lines.append(node.lineno)
        elif isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Slice):
            upper = node.slice.upper
            if isinstance(upper, ast.Constant) and isinstance(upper.value, int):
                lines.append(node.lineno)
    return sorted(lines)


def actiontrack_imports(source: str, own_module: str) -> set[str]:
    """Return the other ``actiontrack`` modules imported by ``source`` (A-2).

    Handles ``import actiontrack.x``, ``from actiontrack.x import y``,
    ``from actiontrack import x`` and relative imports that climb out of ``own_module``.
    """
    tree = ast.parse(source)
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                parts = alias.name.split(".")
                if parts[0] == "actiontrack" and len(parts) > 1:
                    found.add(parts[1])
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                parts = node.module.split(".")
                if parts[0] == "actiontrack":
                    if len(parts) > 1:
                        found.add(parts[1])
                    else:
                        found.update(alias.name for alias in node.names)
            elif node.level == 2:
                # "from ..x import y" inside actiontrack/<module>/file.py
                if node.module:
                    found.add(node.module.split(".")[0])
                else:
                    found.update(alias.name for alias in node.names)
    found.discard(own_module)
    return found
