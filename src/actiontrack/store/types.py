"""Plain data objects and errors of the store (NFR-2, DUP-6). No cursors, no rows leak out."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

OwnerKind = Literal["person", "group", "ambiguous", "unassigned"]


class StoreError(Exception):
    """A problem with the store file or a save. ``cli`` maps it to exit code 1 (NFR-3)."""


class ReadOnlyError(StoreError):
    """A write was attempted on a read-only handle used for a dry run (ING-7)."""


class ItemNotFound(StoreError):
    """No item has this id (DONE-2)."""

    def __init__(self, item_id: int) -> None:
        super().__init__(f"no item with id {item_id}; run actiontrack list to see the ids")
        self.item_id = item_id


@dataclass(frozen=True)
class OwnerValue:
    """An owner as stored: kind, name (for a person or group) and candidates (for ambiguous)."""

    kind: OwnerKind
    name: str | None = None
    candidates: tuple[str, ...] = ()


@dataclass(frozen=True)
class SourceValue:
    """One note occurrence of an item (DUP-2)."""

    file: str
    line: int
    meeting_date: date | None
    meeting_title: str | None
    checked: bool


@dataclass(frozen=True)
class ItemInput:
    """What ``save`` takes: a merged item. ``key`` is the identity tuple built by ``dedup``."""

    key: tuple[str, ...]
    owner: OwnerValue
    group_ref: str | None
    task: str
    due: date | None
    raw_due: str | None
    due_history: tuple[date, ...]
    done: bool
    done_at: date | None
    sources: tuple[SourceValue, ...]
    collaborators: tuple[OwnerValue, ...] = ()


@dataclass(frozen=True)
class Item:
    """A stored item. ``done_manual`` is true when ``done`` was marked by hand (STAT-3)."""

    id: int
    key: tuple[str, ...]
    owner: OwnerValue
    group_ref: str | None
    task: str
    due: date | None
    raw_due: str | None
    due_history: tuple[date, ...]
    done: bool
    done_at: date | None
    done_manual: bool
    sources: tuple[SourceValue, ...]
    collaborators: tuple[OwnerValue, ...]


@dataclass(frozen=True)
class SaveResult:
    """How many items a save created, changed and left alone (ING-3)."""

    new: int
    updated: int
    unchanged: int


@dataclass(frozen=True)
class MarkedDone:
    """``mark_done`` changed the item (DONE-1)."""

    item_id: int


@dataclass(frozen=True)
class AlreadyDone:
    """``mark_done`` found the item already done: nothing changed (DONE-1)."""

    item_id: int


@dataclass(frozen=True)
class DraftRecord:
    """A follow-up draft that was created for an owner (FUP-7)."""

    owner: str
    item_hash: str
    draft_id: str
    created: date
