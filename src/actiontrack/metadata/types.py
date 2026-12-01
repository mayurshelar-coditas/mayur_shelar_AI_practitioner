"""Result types of the metadata module (META-1..5). Pure data, no I/O."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum


class DateSource(str, Enum):
    """Where the meeting date came from (META-1, META-2)."""

    HEADER = "header"
    FILENAME = "filename"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class MetadataWarning:
    """A problem found while reading metadata. The message names the file and the value."""

    code: str
    message: str


@dataclass(frozen=True)
class MeetingMetadata:
    """Meeting date, attendees and title of one note (META-1..5).

    ``end_line`` is the 1-based line where the metadata block ends, or 0 when the note has
    none, so ``parser`` can skip the block.
    """

    date: date | None
    date_source: DateSource
    attendees: tuple[str, ...]
    title: str | None
    end_line: int
    warnings: tuple[MetadataWarning, ...]
