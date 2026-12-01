"""T-2 / NFR-6: every requirement ID in ``requirements.md`` has at least one test.

Two checks use the same checker:

* ``test_NFR_6_ids_of_completed_modules_have_tests`` runs in the normal suite. It covers
  the IDs owned by the modules built so far (extend ``COMPLETED_IDS`` as modules finish).
* ``test_NFR_6_every_requirement_id_has_a_test`` covers all IDs. It stays red until every
  module exists, so it carries the ``final`` marker and runs with ``pytest -m final``.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from conftest import REPO_ROOT

REQUIREMENTS = REPO_ROOT / "requirements.md"
TESTS_DIR = REPO_ROOT / "tests"
_ID_IN_REQUIREMENTS = re.compile(r"\*\*([A-Z]{2,5}-\d+)\b")
_ID_IN_TEST_NAME = re.compile(r"test_([A-Z]{2,5})_(\d+)_")


def requirement_ids(text: str) -> list[str]:
    """Return every requirement ID in ``text``, skipping lines marked ``[withdrawn]``."""
    ids: list[str] = []
    for line in text.splitlines():
        if "[withdrawn]" in line:
            continue
        for found in _ID_IN_REQUIREMENTS.findall(line):
            if found not in ids:
                ids.append(found)
    return ids


def ids_in_test_names(names: list[str]) -> set[str]:
    """Return the requirement IDs mentioned in test function names (``test_DUP_4_...``)."""
    found: set[str] = set()
    for name in names:
        match = _ID_IN_TEST_NAME.match(name)
        if match:
            found.add(f"{match.group(1)}-{match.group(2)}")
    return found


def collect_test_names(folder: Path) -> list[str]:
    """Return the names of all test functions defined in ``folder``."""
    names: list[str] = []
    for path in sorted(folder.glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("test_"):
                    names.append(node.name)
    return names


def uncovered(ids: list[str], names: list[str]) -> list[str]:
    """Return the IDs in ``ids`` that no test name mentions."""
    covered = ids_in_test_names(names)
    return [req for req in ids if req not in covered]


def _range(prefix: str, last: int) -> list[str]:
    return [f"{prefix}-{n}" for n in range(1, last + 1)]


# IDs owned by the modules built so far (status, config, metadata, parser, dates, owners,
# dedup, store, ingest, listing). Not yet: FUP-*, DONE-*, NFR-3/4/5/6/8 (cli, gmail, ...).
COMPLETED_IDS: list[str] = (
    _range("META", 5)
    + _range("PARSE", 6)
    + _range("OWN", 9)
    + _range("DUE", 6)
    + _range("DUP", 6)
    + _range("ING", 8)
    + _range("LIST", 6)
    + _range("STAT", 3)
    + ["NFR-1", "NFR-2", "NFR-7"]
)


def test_NFR_6_checker_flags_an_id_without_a_test() -> None:
    assert uncovered(["ING-1", "ZZZ-9"], ["test_ING_1_something"]) == ["ZZZ-9"]


def test_NFR_6_checker_skips_withdrawn_ids() -> None:
    text = "- **ING-1** keep\n- **ING-2** [withdrawn] dropped\n"
    assert requirement_ids(text) == ["ING-1"]


def test_NFR_6_a_fake_id_added_to_the_spec_would_fail() -> None:
    ids = requirement_ids(REQUIREMENTS.read_text(encoding="utf-8")) + ["ING-99"]
    assert "ING-99" in uncovered(ids, collect_test_names(TESTS_DIR))


def test_NFR_6_completed_ids_exist_in_the_requirements() -> None:
    known = set(requirement_ids(REQUIREMENTS.read_text(encoding="utf-8")))
    assert [req for req in COMPLETED_IDS if req not in known] == []


def test_NFR_6_ids_of_completed_modules_have_tests() -> None:
    assert uncovered(COMPLETED_IDS, collect_test_names(TESTS_DIR)) == []


@pytest.mark.final
def test_NFR_6_every_requirement_id_has_a_test() -> None:
    ids = requirement_ids(REQUIREMENTS.read_text(encoding="utf-8"))
    assert uncovered(ids, collect_test_names(TESTS_DIR)) == []
