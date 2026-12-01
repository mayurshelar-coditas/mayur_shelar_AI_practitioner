"""Types of the dedup module (DUP-1..5, DUE-6). Pure data.

``dedup`` may import nothing from other modules (A-2), so it has its own small owner value.
``ingest`` converts between this and ``owners``' types in one place (design D-1).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

OwnerKind = Literal["person", "group", "ambiguous", "unassigned"]


@dataclass(frozen=True)
class OwnerRef:
    """A resolved owner as ``dedup`` sees it: a person, a group, unassigned, or an ambiguity set."""

    kind: OwnerKind
    name: str | None = None
    candidates: tuple[str, ...] = ()

    @staticmethod
    def person(full_name: str) -> OwnerRef:
        """A resolved person."""
        return OwnerRef("person", full_name)

    @staticmethod
    def group(name: str) -> OwnerRef:
        """A group owner such as ``Everyone`` or ``Team`` (OWN-5)."""
        return OwnerRef("group", name)

    @staticmethod
    def ambiguous(*candidates: str) -> OwnerRef:
        """An unresolved first name; candidates are stored sorted (OWN-3)."""
        return OwnerRef("ambiguous", None, tuple(sorted(set(candidates))))

    @staticmethod
    def unassigned() -> OwnerRef:
        """No owner (OWN-7)."""
        return OwnerRef("unassigned")


@dataclass(frozen=True)
class Source:
    """One appearance of an item in a note (DUP-2).

    ``meeting_date`` is ``None`` when unknown. ``checked`` is the box state of that line.
    """

    file: str
    line: int
    meeting_date: date | None
    meeting_title: str | None = None
    checked: bool = False


@dataclass(frozen=True)
class Occurrence:
    """One resolved item line from one note, before merging (DUP-1)."""

    owner: OwnerRef
    task: str
    due: date | None
    raw_due: str | None
    checked: bool
    source: Source
    group_ref: str | None = None
    collaborators: tuple[OwnerRef, ...] = ()


@dataclass(frozen=True)
class MergedItem:
    """One tracked item: all occurrences with the same identity (DUP-1, DUP-2, DUE-6).

    ``done_at`` is the meeting date of the earliest ticking occurrence (design D-4).
    ``due_history`` holds earlier due dates that differ from the final one, in meeting order.
    """

    key: tuple[str, ...]
    owner: OwnerRef
    task: str
    due: date | None
    raw_due: str | None
    due_history: tuple[date, ...]
    done: bool
    done_at: date | None
    sources: tuple[Source, ...]
    group_ref: str | None
    collaborators: tuple[OwnerRef, ...]


@dataclass(frozen=True)
class DedupWarning:
    """A warning about a merge, for example ``reopened-looking`` (DUP-3)."""

    code: str
    message: str


@dataclass(frozen=True)
class MergeResult:
    """Merged items in order of first appearance, and warnings."""

    items: tuple[MergedItem, ...]
    warnings: tuple[DedupWarning, ...]
