"""Extract meeting metadata from one note (META-1..5). Pure: no file access, no clock."""

from __future__ import annotations

import re
from dataclasses import dataclass

from actiontrack.metadata.dates_text import (
    WEEKDAYS,
    filename_date,
    parse_meeting_date,
    weekday_name,
)
from actiontrack.metadata.types import DateSource, MeetingMetadata, MetadataWarning

_LINE_BREAK = re.compile(r"\r\n|\n|\r")
_TITLE = re.compile(r"#\s*Meeting:\s*(.*)", re.IGNORECASE)
_DATE_LINE = re.compile(r"Date:\s*(.*)", re.IGNORECASE)
_ATTENDEES_LINE = re.compile(r"Attendees:\s*(.*)", re.IGNORECASE)
_FRONT_KEY = re.compile(r"([A-Za-z_][\w-]*)\s*:\s*(.*)")


@dataclass(frozen=True)
class _Fields:
    """The raw values found in a metadata block, before any interpretation."""

    title: str | None
    date_text: str | None
    attendees: tuple[str, ...]
    end_line: int


def split_lines(text: str) -> list[str]:
    """Split ``text`` into lines on LF, CRLF or CR, dropping a leading byte-order mark."""
    return _LINE_BREAK.split(text.removeprefix("﻿"))


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1].strip()
    return value


def _split_names(value: str) -> tuple[str, ...]:
    inner = value.strip()
    if inner.startswith("[") and inner.endswith("]"):
        inner = inner[1:-1]
    names = (_unquote(part) for part in inner.split(","))
    return tuple(name for name in names if name)


def _front_matter_fields(lines: list[str]) -> _Fields | None:
    """Read a leading ``---`` block of ``key: value`` lines (D-META-1).

    Returns ``None`` when the note has no front matter or it is never closed (D-8).
    """
    if not lines or lines[0].strip() != "---":
        return None
    closing = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if closing is None:
        return None
    title: str | None = None
    date_text: str | None = None
    attendees: tuple[str, ...] = ()
    for line in lines[1:closing]:
        match = _FRONT_KEY.fullmatch(line.strip())
        if match is None:
            continue
        key, value = match.group(1).lower(), match.group(2)
        if key == "title":
            title = _unquote(value) or None
        elif key == "date":
            date_text = _unquote(value)
        elif key == "attendees":
            attendees = _split_names(value)
    return _Fields(title, date_text, attendees, closing + 1)


def _header_fields(lines: list[str]) -> _Fields:
    """Read the leading run of ``# Meeting:``, ``Date:`` and ``Attendees:`` lines (META-1, 3, 4)."""
    title: str | None = None
    date_text: str | None = None
    attendees: tuple[str, ...] = ()
    end_line = 0
    for number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped and end_line == 0:
            continue
        if (match := _TITLE.fullmatch(stripped)) is not None:
            title = match.group(1).strip() or None
        elif (match := _DATE_LINE.fullmatch(stripped)) is not None:
            date_text = match.group(1).strip()
        elif (match := _ATTENDEES_LINE.fullmatch(stripped)) is not None:
            attendees = _split_names(match.group(1))
        else:
            break
        end_line = number
    return _Fields(title, date_text, attendees, end_line)


def extract_metadata(filename: str, text: str) -> MeetingMetadata:
    """Return the date, attendees and title of one note (META-1..5).

    Never raises: an unparseable or impossible date falls back to a leading ``YYYY-MM-DD``
    in the file name with a warning (META-2), otherwise the date is unknown.
    """
    lines = split_lines(text)
    fields = _front_matter_fields(lines) or _header_fields(lines)
    warnings: list[MetadataWarning] = []
    meeting_date = None
    source = DateSource.UNKNOWN
    parsed = parse_meeting_date(fields.date_text) if fields.date_text else None
    if parsed is not None:
        meeting_date, source = parsed.value, DateSource.HEADER
        actual = WEEKDAYS[meeting_date.weekday()]
        if parsed.weekday is not None and parsed.weekday.lower() != actual:
            warnings.append(
                MetadataWarning(
                    "weekday-mismatch",
                    f"{filename}: weekday {parsed.weekday} does not match "
                    f"{meeting_date.isoformat()} (a {weekday_name(meeting_date)}); using the date",
                )
            )
    else:
        reason = (
            f"Date {fields.date_text!r} is not a recognised meeting date"
            if fields.date_text
            else "no Date line"
        )
        fallback = filename_date(filename)
        if fallback is not None:
            meeting_date, source = fallback, DateSource.FILENAME
            warnings.append(
                MetadataWarning(
                    "date-fallback-filename",
                    f"{filename}: {reason}; using {fallback.isoformat()} from the file name",
                )
            )
        else:
            warnings.append(
                MetadataWarning(
                    "date-unknown",
                    f"{filename}: {reason} and the file name has no leading YYYY-MM-DD; "
                    "the meeting date is unknown",
                )
            )
    return MeetingMetadata(
        date=meeting_date,
        date_source=source,
        attendees=fields.attendees,
        title=fields.title,
        end_line=fields.end_line,
        warnings=tuple(warnings),
    )
