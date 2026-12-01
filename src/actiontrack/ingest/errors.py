"""Typed fatal errors of ``ingest`` (ING-8). ``cli`` maps them to exit code 1."""

from __future__ import annotations

from pathlib import Path


class IngestFolderError(Exception):
    """The folder cannot be ingested at all (ING-8)."""


class FolderNotFound(IngestFolderError):
    """The folder does not exist."""

    def __init__(self, folder: Path) -> None:
        super().__init__(f"{folder}: no such folder; pass an existing directory")
        self.folder = folder


class NotADirectory(IngestFolderError):
    """The path exists but is not a directory."""

    def __init__(self, folder: Path) -> None:
        super().__init__(f"{folder}: not a directory; pass the folder that holds the notes")
        self.folder = folder
