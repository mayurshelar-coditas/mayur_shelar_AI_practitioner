"""Result types of the parser (PARSE-1..6). Pure data, no I/O."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ItemKind(str, Enum):
    """How an item was written in the note (PARSE-1, PARSE-4)."""

    CHECKBOX = "checkbox"
    TABLE = "table"
    ACTION = "action"


@dataclass(frozen=True)
class RawItem:
    """One action-item line, split but not interpreted (PARSE-1, 3, 5).

    ``owner_phrase`` is only a candidate: ``owners`` decides whether it is a person
    (D-PARSE-1). ``body`` is the item's wording without the due phrase, including the owner
    part, so the whole text stays available when the candidate is rejected (PARSE-3).
    ``checked`` carries no date: the caller attaches the note's meeting date (PARSE-6).
    """

    line: int
    kind: ItemKind
    checked: bool
    owner_phrase: str | None
    task: str
    due_phrase: str | None
    raw_line: str
    body: str


@dataclass(frozen=True)
class ParseWarning:
    """A problem found while parsing; ``line`` is the 1-based line it concerns."""

    code: str
    line: int
    message: str


@dataclass(frozen=True)
class ParseResult:
    """All items of a note in file order, and the warnings."""

    items: tuple[RawItem, ...]
    warnings: tuple[ParseWarning, ...]
