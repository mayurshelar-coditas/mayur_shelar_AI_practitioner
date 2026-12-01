"""T-6 static audits that belong to no single module: print/exit, secrets, forbidden constructs."""

from __future__ import annotations

import ast
import re

import pytest

from audits import SRC_ROOT, find_print_or_exit, iter_sources, module_of

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
_RESERVED = ("example.com", "example.org", "example.net")
_SECRET = re.compile(r"\b(sk-[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[0-9A-Z]{12,})")


@pytest.mark.parametrize(
    ("source", "lines"),
    [
        ("print('x')\n", [1]),
        ("import sys\nsys.exit(1)\n", [2]),
        ("raise SystemExit(2)\n", [1]),
        ("exit(1)\n", [1]),
        ("def f():\n    return 1\n", []),
    ],
    ids=["print", "sys.exit", "SystemExit", "exit", "clean"],
)
def test_T_6_print_and_exit_audit_finds_violations(source: str, lines: list[int]) -> None:
    assert find_print_or_exit(source) == lines


def test_T_6_print_and_exit_only_in_cli() -> None:
    violations = [
        f"{path.relative_to(SRC_ROOT)}:{line}"
        for path in iter_sources(SRC_ROOT)
        if module_of(path) != "cli"
        for line in find_print_or_exit(path.read_text(encoding="utf-8"))
    ]
    assert violations == []


def test_T_6_no_secrets_or_real_looking_emails_in_src_and_tests() -> None:
    problems: list[str] = []
    for root in (SRC_ROOT, SRC_ROOT.parent.parent / "tests"):
        for path in sorted(root.rglob("*.py")):
            text = path.read_text(encoding="utf-8")
            if _SECRET.search(text.replace('"sk-abc123"', "").replace('"ghp_abc123"', "")):
                problems.append(f"{path.name}: looks like a credential")
            for match in _EMAIL.finditer(text):
                domain = match.group(1).lower()
                if not (domain.endswith(_RESERVED) or domain.endswith(".invalid")):
                    problems.append(f"{path.name}: {match.group(0)}")
    assert problems == []


def test_T_6_no_forbidden_constructs_in_src() -> None:
    """C-8: bare except, mutable defaults, eval/exec/pickle, shell=True, wildcard imports."""
    problems: list[str] = []
    for path in iter_sources(SRC_ROOT):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        name = str(path.relative_to(SRC_ROOT))
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and (
                node.type is None or (isinstance(node.type, ast.Name) and node.type.id in {"Exception", "BaseException"})
            ):
                problems.append(f"{name}:{node.lineno}: broad except")
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for default in [*node.args.defaults, *node.args.kw_defaults]:
                    if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                        problems.append(f"{name}:{node.lineno}: mutable default argument")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
                problems.append(f"{name}:{node.lineno}: {node.func.id}")
            if isinstance(node, ast.ImportFrom) and any(alias.name == "*" for alias in node.names):
                problems.append(f"{name}:{node.lineno}: wildcard import")
            if isinstance(node, ast.keyword) and node.arg == "shell":
                problems.append(f"{name}: shell=")
            if isinstance(node, ast.Import) and any(alias.name == "pickle" for alias in node.names):
                problems.append(f"{name}:{node.lineno}: pickle")
    assert problems == []
