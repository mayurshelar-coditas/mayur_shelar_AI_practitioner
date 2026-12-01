"""Split an item's text into owner phrase, task and due phrase (PARSE-3, PARSE-5).

Pure string work. It does not decide who an owner is (``owners``) or what a due phrase
means (``dates``); it only finds the boundaries (D-PARSE-1, D-PARSE-3, D-PARSE-6).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# A separator introduces a due phrase only when what follows contains a digit or a date
# word. The list is closed and mirrors the phrases `dates` knows (design D-7); `parser`
# may not import `dates` (A-2).
_DATE_HINT = re.compile(
    r"\d"
    r"|\b(?:monday|mon|tuesday|tue|wednesday|wed|thursday|thu|friday|fri|saturday|sat|sunday|sun)\b"
    r"|\b(?:january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug"
    r"|september|sept|sep|october|oct|november|nov|december|dec)\b"
    r"|\b(?:tomorrow|today|eod|next)\b|\bend of\b|\bmid-",
    re.IGNORECASE,
)
_SEPARATOR = re.compile(r"\s(?:by|on|from)\s|\s*[—–]\s*|\s-\s|,\s+", re.IGNORECASE)
_BARE_TRAILING = re.compile(r"\s(EOD tomorrow|EOD|tomorrow|today)$", re.IGNORECASE)
_TRAILING_CONNECTORS = re.compile(r"(?:\s*[—–,;]|\s+-)+\s*$")
_HANDLE = re.compile(r"(@[\w.-]+):\s*(.*)")
_OWNER_SEPARATOR = " to "


@dataclass(frozen=True)
class SplitItem:
    """The parts of one item text. ``body`` is the text without the due phrase."""

    owner_phrase: str | None
    task: str
    due_phrase: str | None
    body: str


def split_due(text: str) -> tuple[str, str | None]:
    """Return ``(text without the due phrase, raw due phrase or None)`` (PARSE-5).

    The last separator whose following text looks like a date introduces the due phrase.
    Earlier separators (``by 10%``) stay in the task. Without a separator, a bare trailing
    ``tomorrow``, ``today``, ``EOD`` or ``EOD tomorrow`` is the due phrase (D-PARSE-6).
    """
    best: tuple[int, str] | None = None
    for start in range(len(text)):
        # Try every position: separators may overlap ("— by Friday" holds two of them).
        match = _SEPARATOR.match(text, start)
        if match is None:
            continue
        after = text[match.end():].strip()
        if after and _DATE_HINT.search(after):
            best = (start, after)
    if best is not None:
        before = _TRAILING_CONNECTORS.sub("", text[: best[0]]).strip()
        return before, best[1]
    bare = _BARE_TRAILING.search(text)
    if bare is not None:
        return text[: bare.start()].strip(), bare.group(1)
    return text.strip(), None


def split_owner(body: str) -> tuple[str | None, str]:
    """Return ``(owner phrase candidate or None, task)`` for a text without a due phrase.

    The owner ends at the first `` to `` or at ``@handle:`` (PARSE-5, D-PARSE-6). The
    result is only a candidate: ``owners`` validates it (D-PARSE-1).
    """
    handle = _HANDLE.fullmatch(body)
    if handle is not None and handle.group(2).strip():
        return handle.group(1), handle.group(2).strip()
    head, separator, tail = body.partition(_OWNER_SEPARATOR)
    if separator and head.strip() and tail.strip():
        return head.strip(), tail.strip()
    return None, body.strip()


def split_text(text: str) -> SplitItem:
    """Split the text after a checkbox marker or ``ACTION:`` into its parts (PARSE-3, PARSE-5)."""
    body, due = split_due(text.strip())
    owner, task = split_owner(body)
    return SplitItem(owner, task, due, body)
