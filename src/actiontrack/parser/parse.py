"""Find action-item lines in a note (PARSE-1..6). Pure: it takes text and returns values."""

from __future__ import annotations

import re

from actiontrack.parser.split import split_text
from actiontrack.parser.types import ItemKind, ParseResult, RawItem
from actiontrack.parser.zones import VisibleLine, visible_lines

_LINE_BREAK = re.compile(r"\r\n|\n|\r")
_CHECKBOX = re.compile(r"[ \t]*[-*+][ \t]+\[([ xX])\][ \t]+(\S.*)")
_ACTION = re.compile(r"[ \t]*ACTION:[ \t]*(\S.*)")
_TABLE_ROW = re.compile(r"[ \t]*\|(.*)")
_TABLE_SEPARATOR = re.compile(r"[\s|:-]+")


def _cells(row: str) -> list[str]:
    inner = row.strip()
    inner = inner[1:] if inner.startswith("|") else inner
    inner = inner[:-1] if inner.endswith("|") else inner
    return [cell.strip() for cell in inner.split("|")]


def _is_separator(text: str) -> bool:
    return _TABLE_SEPARATOR.fullmatch(text.strip()) is not None


def _is_header(cells: list[str]) -> bool:
    return [cell.casefold() for cell in cells[:3]] == ["owner", "action", "due"]


def parse_items(text: str, metadata_end_line: int = 0) -> ParseResult:
    """Return the action items of a note in file order (PARSE-1..6).

    ``metadata_end_line`` is the last line of the metadata block, which is skipped.
    Items inside blockquotes, fenced code or HTML comments are never returned (PARSE-2).
    """
    lines = _LINE_BREAK.split(text.removeprefix("﻿"))
    visible, warnings = visible_lines(lines, metadata_end_line + 1)
    items: list[RawItem] = []
    in_table = False
    previous_number = 0
    for entry in visible:
        if entry.number != previous_number + 1:
            in_table = False  # a skipped zone line ends a table
        previous_number = entry.number
        row = _TABLE_ROW.fullmatch(entry.text)
        if row is not None:
            cells = _cells(entry.text)
            if _is_header(cells):
                in_table = True
            elif in_table and len(cells) >= 3 and not _is_separator(entry.text):
                items.append(_table_item(entry, cells))
            continue
        in_table = False
        item = _line_item(entry)
        if item is not None:
            items.append(item)
    return ParseResult(tuple(items), tuple(warnings))


def _line_item(entry: VisibleLine) -> RawItem | None:
    checkbox = _CHECKBOX.fullmatch(entry.text)
    if checkbox is not None:
        parts = split_text(checkbox.group(2))
        return RawItem(entry.number, ItemKind.CHECKBOX, checkbox.group(1) in "xX",
                       parts.owner_phrase, parts.task, parts.due_phrase, entry.raw, parts.body)
    action = _ACTION.fullmatch(entry.text)
    if action is not None:
        parts = split_text(action.group(1))
        return RawItem(entry.number, ItemKind.ACTION, False,
                       parts.owner_phrase, parts.task, parts.due_phrase, entry.raw, parts.body)
    return None


def _table_item(entry: VisibleLine, cells: list[str]) -> RawItem:
    owner, task, due = cells[0], cells[1], cells[2]
    return RawItem(entry.number, ItemKind.TABLE, False, owner or None, task, due or None,
                   entry.raw, task)
