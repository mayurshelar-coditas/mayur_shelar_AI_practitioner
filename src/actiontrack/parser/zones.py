"""Exclusion-zone tracker (PARSE-2): blockquotes, fenced code and HTML comments.

One small state machine, separate from the splitting. A line inside a zone is dropped
before any checkbox test: nothing is "fixed up" afterwards. Inline code needs no zone of its
own: an item must start with a list marker, so a backtick at the start of a line never
begins one, and inline code after the marker belongs to that item.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from actiontrack.parser.types import ParseWarning

_FENCE_OPEN = re.compile(r"[ \t]*(`{3,}|~{3,})(.*)")
_QUOTE = re.compile(r"[ \t]*>")
_COMMENT_OPEN = "<!--"
_COMMENT_CLOSE = "-->"


@dataclass(frozen=True)
class VisibleLine:
    """A line that is outside every zone. ``text`` has HTML comment spans removed."""

    number: int
    text: str
    raw: str


def _is_closing_fence(line: str, marker: str) -> bool:
    stripped = line.strip()
    return (
        len(stripped) >= len(marker)
        and stripped == stripped[0] * len(stripped)
        and stripped[0] == marker[0]
    )


def _strip_comments(text: str) -> tuple[str, bool]:
    """Remove complete ``<!-- ... -->`` spans. Return the text and whether one is left open."""
    visible: list[str] = []
    position = 0
    while True:
        start = text.find(_COMMENT_OPEN, position)
        if start == -1:
            visible.append(text[position:])
            return "".join(visible), False
        visible.append(text[position:start])
        end = text.find(_COMMENT_CLOSE, start + len(_COMMENT_OPEN))
        if end == -1:
            return "".join(visible), True
        position = end + len(_COMMENT_CLOSE)


def visible_lines(
    lines: list[str], first_line: int = 1
) -> tuple[list[VisibleLine], list[ParseWarning]]:
    """Return the lines outside every zone, and warnings for zones that never close (PARSE-2).

    ``first_line`` is the 1-based number of the first line to consider; earlier lines (the
    metadata block) are skipped. An unclosed fence or comment swallows the rest of the file
    and is reported, because guessing where it ended would be a guess (D-8).
    """
    visible: list[VisibleLine] = []
    warnings: list[ParseWarning] = []
    fence: str | None = None
    fence_line = 0
    in_comment = False
    comment_line = 0
    for number, raw in enumerate(lines, start=1):
        if number < first_line:
            continue
        if fence is not None:
            if _is_closing_fence(raw, fence):
                fence = None
            continue
        text = raw
        if in_comment:
            end = raw.find(_COMMENT_CLOSE)
            if end == -1:
                continue
            in_comment = False
            text = raw[end + len(_COMMENT_CLOSE):]
        text, opened = _strip_comments(text)
        if opened:
            in_comment, comment_line = True, number
        if _QUOTE.match(text):
            continue
        opener = _FENCE_OPEN.fullmatch(text)
        if opener is not None and not (opener.group(1)[0] == "`" and "`" in opener.group(2)):
            fence, fence_line = opener.group(1), number
            continue
        visible.append(VisibleLine(number, text, raw))
    if fence is not None:
        warnings.append(
            ParseWarning(
                "unclosed-fence", fence_line,
                f"line {fence_line}: code fence is never closed; the rest of the file "
                "is ignored",
            )
        )
    if in_comment:
        warnings.append(
            ParseWarning(
                "unclosed-comment", comment_line,
                f"line {comment_line}: HTML comment is never closed; the rest of the file "
                "is ignored",
            )
        )
    return visible, warnings
