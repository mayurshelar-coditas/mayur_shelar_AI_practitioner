"""List and read the notes of a folder (ING-1, ING-2, ING-8). The only file reading in ingest."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from actiontrack.ingest.errors import FolderNotFound, NotADirectory
from actiontrack.ingest.types import SkippedFile


@dataclass(frozen=True)
class NoteFile:
    """A readable note: its file name and decoded text."""

    name: str
    text: str


@dataclass(frozen=True)
class Collected:
    """The readable notes, the skipped files with reasons, and how many files were ignored."""

    notes: tuple[NoteFile, ...]
    skipped: tuple[SkippedFile, ...]
    ignored: int


def _read(path: Path) -> NoteFile | SkippedFile:
    """Read one file as strict UTF-8, or say why it was skipped (ING-2)."""
    try:
        data = path.read_bytes()
    except OSError:
        return SkippedFile(path.name, "unreadable")
    if not data:
        return SkippedFile(path.name, "empty")
    if b"\x00" in data:
        return SkippedFile(path.name, "binary")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return SkippedFile(path.name, "not valid UTF-8")
    return NoteFile(path.name, text.removeprefix("﻿"))


def collect_notes(folder: Path) -> Collected:
    """Read every ``*.md`` directly inside ``folder`` (ING-1, D-ING-2).

    Other files are counted as ignored. Sub-folders are not entered and not counted (Q5).
    A bad file is skipped with a reason and never aborts the run (ING-2). A missing or
    non-directory ``folder`` raises (ING-8).
    """
    if not folder.exists():
        raise FolderNotFound(folder)
    if not folder.is_dir():
        raise NotADirectory(folder)
    notes: list[NoteFile] = []
    skipped: list[SkippedFile] = []
    ignored = 0
    for path in sorted(folder.iterdir(), key=lambda entry: entry.name):
        if path.is_dir():
            continue
        if not path.name.lower().endswith(".md"):
            ignored += 1
            continue
        result = _read(path)
        if isinstance(result, NoteFile):
            notes.append(result)
        else:
            skipped.append(result)
    return Collected(tuple(notes), tuple(skipped), ignored)
