"""A-2: a module may import only the modules in its row of the allowed table."""

from __future__ import annotations

from pathlib import Path

import pytest

from audits import SRC_ROOT, actiontrack_imports, iter_sources, module_of

ALLOWED: dict[str, set[str]] = {
    "cli": {"ingest", "listing", "done", "followup", "config", "status"},
    "ingest": {"metadata", "parser", "owners", "dates", "dedup", "store"},
    "listing": {"store", "status", "owners"},
    "done": {"store", "status"},
    "followup": {"store", "status", "owners", "config", "gmail"},
    "gmail": {"config"},
    "owners": {"config"},
    "store": {"config"},
    "metadata": set(),
    "parser": set(),
    "dates": set(),
    "dedup": set(),
    "status": set(),
    "config": set(),
}


def import_graph(root: Path) -> dict[str, set[str]]:
    """Return ``{module: modules it imports}`` for the source tree under ``root``."""
    graph: dict[str, set[str]] = {}
    for path in iter_sources(root):
        module = module_of(path, root)
        if not module:
            continue
        graph.setdefault(module, set()).update(actiontrack_imports(path.read_text("utf-8"), module))
    return graph


def violations(graph: dict[str, set[str]]) -> list[str]:
    """Return one message per import that is not in the allowed table."""
    messages: list[str] = []
    for module, imported in sorted(graph.items()):
        for other in sorted(imported - ALLOWED.get(module, set())):
            messages.append(f"{module} must not import {other}")
    return messages


def find_cycle(graph: dict[str, set[str]]) -> list[str] | None:
    """Return one import cycle as a list of module names, or None."""
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(node: str) -> list[str] | None:
        state[node] = 1
        stack.append(node)
        for nxt in sorted(graph.get(node, set())):
            if state.get(nxt, 0) == 1:
                return stack[stack.index(nxt):] + [nxt]
            if state.get(nxt, 0) == 0:
                found = visit(nxt)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None

    for module in sorted(graph):
        if state.get(module, 0) == 0:
            cycle = visit(module)
            if cycle:
                return cycle
    return None


def test_A_2_real_tree_respects_the_import_table() -> None:
    assert violations(import_graph(SRC_ROOT)) == []


def test_A_2_real_tree_has_no_import_cycle() -> None:
    assert find_cycle(import_graph(SRC_ROOT)) is None


@pytest.mark.parametrize(
    ("files", "expected"),
    [
        ({"dates/a.py": "from actiontrack.store import x\n"}, ["dates must not import store"]),
        ({"parser/a.py": "import actiontrack.owners\n"}, ["parser must not import owners"]),
        ({"parser/a.py": "from actiontrack import dates\n"}, ["parser must not import dates"]),
        ({"parser/a.py": "from ..dates import x\n"}, ["parser must not import dates"]),
        ({"ingest/a.py": "from actiontrack.store import x\n"}, []),
        ({"parser/a.py": "from .other import x\n"}, []),
    ],
    ids=["from-import", "plain-import", "from-package", "relative", "allowed", "same-module"],
)
def test_A_2_checker_detects_a_deliberate_violation(
    tmp_path: Path, files: dict[str, str], expected: list[str]
) -> None:
    for name, text in files.items():
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    assert violations(import_graph(tmp_path)) == expected


def test_A_2_cycle_detector_finds_a_cycle() -> None:
    assert find_cycle({"a": {"b"}, "b": {"c"}, "c": {"a"}}) == ["a", "b", "c", "a"]
    assert find_cycle({"a": {"b"}, "b": set()}) is None
