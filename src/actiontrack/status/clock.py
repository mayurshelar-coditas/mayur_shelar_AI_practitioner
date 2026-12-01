"""The clock: the only place in the code base that reads the system date (NFR-1)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Protocol

_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


class InvalidToday(ValueError):
    """Raised when a "today" override is not a valid ``YYYY-MM-DD`` date (STAT-2)."""


class Clock(Protocol):
    """Anything that can say what day it is. Injected, never imported as a global (A-3)."""

    def today(self) -> date:
        """Return today's date."""
        ...


@dataclass(frozen=True)
class FixedClock:
    """A clock that always returns the same date, for tests and ``--today`` (STAT-2, NFR-1)."""

    value: date

    def today(self) -> date:
        """Return the fixed date."""
        return self.value


class SystemClock:
    """The real clock. Only ``cli`` should create one (STAT-2)."""

    def today(self) -> date:
        """Return the system date."""
        return date.today()


def parse_today(text: str) -> date:
    """Parse a ``--today`` or ``ACTIONTRACK_TODAY`` value; only ``YYYY-MM-DD`` is valid (STAT-2)."""
    if _ISO_DATE.fullmatch(text) is None:
        raise InvalidToday(f"invalid date {text!r}: expected YYYY-MM-DD")
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise InvalidToday(f"invalid date {text!r}: expected YYYY-MM-DD") from error
