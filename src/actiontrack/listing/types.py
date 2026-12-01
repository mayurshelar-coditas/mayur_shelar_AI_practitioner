"""Types and errors of the listing module (LIST-1..6, OWN-7). Pure data."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from actiontrack.status import Status
from actiontrack.store import OwnerKind, SourceValue

STATUS_VALUES = ("open", "done", "overdue")


class ListUsageError(Exception):
    """A bad ``list`` option. ``cli`` maps it to exit code 2 (LIST-5, NFR-3)."""


class InvalidStatus(ListUsageError):
    """``--status`` is not one of ``open``, ``done`` or ``overdue`` (LIST-5)."""

    def __init__(self, text: str) -> None:
        super().__init__(f"invalid --status {text!r}: use one of {', '.join(STATUS_VALUES)}")
        self.text = text


class InvalidDueBefore(ListUsageError):
    """``--due-before`` is not a valid ``YYYY-MM-DD`` date (LIST-5)."""

    def __init__(self, text: str) -> None:
        super().__init__(f"invalid --due-before {text!r}: expected YYYY-MM-DD")
        self.text = text


@dataclass(frozen=True)
class ListRow:
    """One row of ``list``: the single source of both the text and the JSON output (LIST-1, LIST-6).

    ``status`` is derived with the injected "today" and never stored (STAT-1).
    ``owner_label`` is what the text shows: a name, ``(unassigned)``, a group name, or an
    ambiguous label that names every candidate (OWN-7, Q3).
    """

    id: int
    status: Status
    owner: str | None
    owner_kind: OwnerKind
    candidates: tuple[str, ...]
    owner_label: str
    task: str
    due: date | None
    sources: tuple[SourceValue, ...]
