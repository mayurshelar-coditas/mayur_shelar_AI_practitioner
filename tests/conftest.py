"""Shared fixtures (PRJ-T5). Nothing here reads the real date, the network or a shared file."""

from __future__ import annotations

import shutil
from collections.abc import Callable, Mapping
from datetime import date
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
NOTES_DIR = REPO_ROOT / "notes"
EXAMPLE_TODAY = date(2026, 10, 15)


@pytest.fixture
def notes_dir() -> Path:
    """The real corpus. Read-only: tests must copy before changing anything (T-4)."""
    return NOTES_DIR


@pytest.fixture
def corpus(tmp_path: Path) -> Path:
    """A temporary copy of the real ``notes/`` folder that a test may edit freely."""
    target = tmp_path / "corpus"
    shutil.copytree(NOTES_DIR, target)
    return target


@pytest.fixture
def make_folder(tmp_path: Path) -> Callable[[Mapping[str, str | bytes]], Path]:
    """Build a temporary notes folder from ``{filename: text or bytes}``."""
    counter = {"n": 0}

    def build(files: Mapping[str, str | bytes]) -> Path:
        counter["n"] += 1
        folder = tmp_path / f"folder{counter['n']}"
        folder.mkdir()
        for name, content in files.items():
            path = folder / name
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8", newline="")
        return folder

    return build


@pytest.fixture
def store_path(tmp_path: Path) -> Path:
    """A path for a store file inside a private temporary directory."""
    return tmp_path / "store" / "actiontrack.db"


@pytest.fixture
def copy_note(tmp_path: Path) -> Callable[[str], Path]:
    """Copy one note from ``notes/`` into a fresh temporary folder and return the folder."""

    def copy(name: str) -> Path:
        folder = tmp_path / ("one_" + name.replace(".", "_"))
        folder.mkdir()
        shutil.copy(NOTES_DIR / name, folder / name)
        return folder

    return copy
