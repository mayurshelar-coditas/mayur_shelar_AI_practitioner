"""Report and warning types of ``ingest`` (ING-6). Pure data."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SkippedFile:
    """A file that was not read, and why (ING-2): ``empty``, ``binary``, ``not valid UTF-8``,
    or ``unreadable``."""

    name: str
    reason: str


@dataclass(frozen=True)
class IngestWarning:
    """One warning of a run. ``format`` gives the stderr line (NFR-4, E-3)."""

    code: str
    file: str
    line: int | None
    message: str

    def format(self) -> str:
        """Return the stderr text, which always names the file."""
        return f"warning: {self.message}"


@dataclass(frozen=True)
class IngestReport:
    """What a run did (ING-6, D-ING-4).

    ``items_found`` counts occurrences after fan-out and before merging. ``items_new`` counts
    items created in this run. ``items_merged`` counts occurrences folded into another's item.
    ``unowned``, ``ambiguous`` and ``undated`` count the merged items of the run.
    """

    files_read: int
    skipped: tuple[SkippedFile, ...]
    files_ignored: int
    items_found: int
    items_new: int
    items_merged: int
    unowned: int
    ambiguous: int
    undated: int
    warnings: tuple[IngestWarning, ...]
    processing_order: tuple[str, ...]
