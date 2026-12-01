"""Resolve a raw due phrase to an absolute date (DUE-1..5). Pure: it reads no clock.

A phrase matches a known pattern fully or not at all. Impossible dates (``31 Feb``) are
"unrecognised", never an exception. A new pattern needs its test row first.
"""

from __future__ import annotations

import calendar
import re
from datetime import date, timedelta

from actiontrack.dates.types import DueWarning, Resolved

MONTHS: dict[str, int] = {}
for _number, _name in enumerate(calendar.month_name):
    if _name:
        MONTHS[_name.lower()] = _number
        MONTHS[_name.lower()[:3]] = _number
MONTHS["sept"] = 9  # D-DUE-4: full names, three-letter forms and "Sept"
WEEKDAYS: dict[str, int] = {}
for _number, _name in enumerate(calendar.day_name):
    WEEKDAYS[_name.lower()] = _number
    WEEKDAYS[_name.lower()[:3]] = _number

_MONTH = "(" + "|".join(sorted(MONTHS, key=len, reverse=True)) + ")"
_WEEKDAY = "(" + "|".join(sorted(WEEKDAYS, key=len, reverse=True)) + ")"
_ORDINAL = r"(?:st|nd|rd|th)?"

_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_DAY_MONTH = re.compile(rf"(?:{_WEEKDAY} )?(\d{{1,2}}){_ORDINAL} {_MONTH}")
_MONTH_DAY = re.compile(rf"{_MONTH} (\d{{1,2}}){_ORDINAL}")
_WEEKDAY_ONLY = re.compile(_WEEKDAY)
_NEXT_WEEKDAY = re.compile(rf"next {_WEEKDAY}")
_MID_MONTH = re.compile(rf"mid-{_MONTH}")
_TRAILING_PUNCTUATION = ".,!;:?"


def _normalise(phrase: str) -> str:
    """Case-fold, collapse spaces and drop trailing punctuation. Never changes the meaning."""
    return " ".join(phrase.split()).lower().rstrip(_TRAILING_PUNCTUATION)


def _minus_six_months(value: date) -> date:
    """Return ``value`` minus 6 calendar months, clamping the day to the month length (D-DUE-1)."""
    month_index = value.year * 12 + (value.month - 1) - 6
    year, month = divmod(month_index, 12)
    month += 1
    return date(year, month, min(value.day, calendar.monthrange(year, month)[1]))


def _year_less(month: int, day: int, anchor: date) -> date | None:
    """Return the date for a year-less day and month (DUE-4), or ``None`` if impossible.

    The meeting's year is used. A result more than six months before the meeting rolls to
    the next year. The next leap year is never searched for.
    """
    try:
        candidate = date(anchor.year, month, day)
    except ValueError:
        return None
    if candidate < _minus_six_months(anchor):
        try:
            return date(anchor.year + 1, month, day)
        except ValueError:
            return None
    return candidate


def _next_week_monday(anchor: date) -> date:
    return anchor - timedelta(days=anchor.weekday()) + timedelta(days=7)


def _unrecognised(phrase: str) -> Resolved:
    return Resolved(
        None, phrase,
        DueWarning("due-unrecognised", f"due phrase {phrase!r} is not recognised; no due date set"),
    )


def _needs_anchor(phrase: str) -> Resolved:
    return Resolved(
        None, phrase,
        DueWarning(
            "due-needs-meeting-date",
            f"due phrase {phrase!r} is relative and the meeting date is unknown; no due date set",
        ),
    )


def _absolute_or_none(phrase: str, text: str) -> Resolved | None:
    """Handle ``YYYY-MM-DD``, which needs no anchor (DUE-2, DUE-5)."""
    match = _ISO.fullmatch(text)
    if match is None:
        return None
    try:
        year, month, day = (int(part) for part in match.groups())
        return Resolved(date(year, month, day), phrase, None)
    except ValueError:
        return _unrecognised(phrase)


def _is_known_pattern(text: str) -> bool:
    return bool(
        _DAY_MONTH.fullmatch(text) or _MONTH_DAY.fullmatch(text) or _WEEKDAY_ONLY.fullmatch(text)
        or _NEXT_WEEKDAY.fullmatch(text) or _MID_MONTH.fullmatch(text)
        or text in {"tomorrow", "eod tomorrow", "eod", "today", "end of next week", "end of month"}
    )


def resolve_due(phrase: str | None, anchor: date | None) -> Resolved:
    """Resolve ``phrase`` against the meeting date ``anchor`` (DUE-1..5).

    No phrase gives ``date=None, raw=None`` and no warning. An unrecognised phrase, or a
    relative phrase with an unknown meeting date, gives ``date=None``, keeps the raw phrase
    and returns a warning. It never guesses (DUE-5).
    """
    if phrase is None or not phrase.strip():
        return Resolved(None, None, None)
    text = _normalise(phrase)
    absolute = _absolute_or_none(phrase, text)
    if absolute is not None:
        return absolute
    if not _is_known_pattern(text):
        return _unrecognised(phrase)
    if anchor is None:
        return _needs_anchor(phrase)
    return _resolve_relative(phrase, text, anchor)


def _resolve_relative(phrase: str, text: str, anchor: date) -> Resolved:
    if text in {"tomorrow", "eod tomorrow"}:
        return Resolved(anchor + timedelta(days=1), phrase, None)
    if text in {"eod", "today"}:
        return Resolved(anchor, phrase, None)
    if text == "end of next week":
        return Resolved(_next_week_monday(anchor) + timedelta(days=4), phrase, None)
    if text == "end of month":
        last = calendar.monthrange(anchor.year, anchor.month)[1]
        return Resolved(date(anchor.year, anchor.month, last), phrase, None)
    if (match := _NEXT_WEEKDAY.fullmatch(text)) is not None:
        target = _next_week_monday(anchor) + timedelta(days=WEEKDAYS[match.group(1)])
        return Resolved(target, phrase, None)
    if (match := _WEEKDAY_ONLY.fullmatch(text)) is not None:
        ahead = (WEEKDAYS[match.group(1)] - anchor.weekday()) % 7 or 7  # strictly after
        return Resolved(anchor + timedelta(days=ahead), phrase, None)
    if (match := _MID_MONTH.fullmatch(text)) is not None:
        found = _year_less(MONTHS[match.group(1)], 15, anchor)
        return Resolved(found, phrase, None) if found else _unrecognised(phrase)
    return _resolve_day_month(phrase, text, anchor)


def _resolve_day_month(phrase: str, text: str, anchor: date) -> Resolved:
    weekday: str | None = None
    if (match := _DAY_MONTH.fullmatch(text)) is not None:
        weekday, day, month = match.group(1), int(match.group(2)), MONTHS[match.group(3)]
    else:
        month_day = _MONTH_DAY.fullmatch(text)
        assert month_day is not None  # _is_known_pattern guarantees one of the shapes
        day, month = int(month_day.group(2)), MONTHS[month_day.group(1)]
    found = _year_less(month, day, anchor)
    if found is None:
        return _unrecognised(phrase)
    if weekday is not None and WEEKDAYS[weekday] != found.weekday():
        return Resolved(
            found, phrase,
            DueWarning(
                "weekday-mismatch",
                f"due phrase {phrase!r}: {found.isoformat()} is a "
                f"{calendar.day_name[found.weekday()]}; using the date",
            ),
        )
    return Resolved(found, phrase, None)
