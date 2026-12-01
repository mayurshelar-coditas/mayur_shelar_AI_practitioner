"""T-4: ``notes/`` is the golden corpus and must never change."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from conftest import NOTES_DIR, REPO_ROOT

MANIFEST = REPO_ROOT / "tests" / "corpus_manifest.json"


def current_hashes(folder: Path) -> dict[str, str]:
    """Return ``{file name: sha256}`` for every file directly inside ``folder``."""
    return {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(folder.iterdir())
        if path.is_file()
    }


def test_T_4_corpus_is_unchanged() -> None:
    expected = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert current_hashes(NOTES_DIR) == expected


def test_T_4_guard_detects_a_changed_file(tmp_path: Path) -> None:
    expected = json.loads(MANIFEST.read_text(encoding="utf-8"))
    copy = tmp_path / "notes"
    copy.mkdir()
    for path in NOTES_DIR.iterdir():
        (copy / path.name).write_bytes(path.read_bytes())
    (copy / "untitled.md").write_text("changed", encoding="utf-8")
    assert current_hashes(copy) != expected
