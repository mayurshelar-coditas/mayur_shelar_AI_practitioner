"""Result types of the dates module (DUE-1, DUE-3, DUE-5). Pure data."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class DueWarning:
    """Why a phrase did not resolve cleanly (DUE-5). ``code`` is one of ``due-unrecognised``,
    ``due-needs-meeting-date`` or ``weekday-mismatch``."""

    code: str
    message: str


@dataclass(frozen=True)
class Resolved:
    """A due phrase resolved against the meeting date (DUE-1, DUE-3).

    ``date`` is an absolute date or ``None``; it is never relative text. ``raw`` is the
    phrase exactly as given, or ``None`` when there was no phrase.
    """

    date: date | None
    raw: str | None
    warning: DueWarning | None
