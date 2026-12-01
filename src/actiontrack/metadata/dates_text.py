"""Parse the meeting-date formats of META-1. Explicit patterns only, never a guessing parser."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

# English names only: locale must never influence results (module practices).
MONTHS = (
    "january february march april may june july august september october november december"
).split()
WEEKDAYS = "monday tuesday wednesday thursday friday saturday sunday".split()

_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_DAY_MONTH_YEAR = re.compile(r"(?:([A-Za-z]+),\s*)?(\d{1,2}) ([A-Za-z]+) (\d{4})")
_FILENAME_DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?!\d)")


@dataclass(frozen=True)
class ParsedDate:
    """A meeting date and the weekday word that came with it, if any."""

    value: date
    weekday: str | None


def parse_meeting_date(text: str) -> ParsedDate | None:
    """Parse ``YYYY-MM-DD``, ``D Month YYYY`` or ``Weekday, D Month YYYY`` (META-1).

    Returns ``None`` for anything else, including impossible dates such as ``2026-02-30``
    and abbreviated months (D-META-3). It never raises.
    """
    cleaned = " ".join(text.split())
    iso = _ISO.fullmatch(cleaned)
    if iso:
        return _build(int(iso.group(1)), int(iso.group(2)), int(iso.group(3)), None)
    long_form = _DAY_MONTH_YEAR.fullmatch(cleaned)
    if long_form is None:
        return None
    weekday, day, month_name, year = long_form.groups()
    month_name = month_name.lower()
    if month_name not in MONTHS:
        return None
    if weekday is not None and weekday.lower() not in WEEKDAYS:
        return None
    return _build(int(year), MONTHS.index(month_name) + 1, int(day), weekday)


def _build(year: int, month: int, day: int, weekday: str | None) -> ParsedDate | None:
    try:
        return ParsedDate(date(year, month, day), weekday)
    except ValueError:
        return None


def filename_date(filename: str) -> date | None:
    """Return the leading ``YYYY-MM-DD`` of a file name, or ``None`` (META-2)."""
    match = _FILENAME_DATE.match(filename)
    if match is None:
        return None
    try:
        return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
    except ValueError:
        return None


def weekday_name(value: date) -> str:
    """Return the English weekday name of ``value`` (META-1 mismatch warning)."""
    return WEEKDAYS[value.weekday()].capitalize()
