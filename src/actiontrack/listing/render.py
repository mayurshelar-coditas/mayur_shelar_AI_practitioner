"""Text and JSON output of ``list`` from the same rows (LIST-1, LIST-4, LIST-5, LIST-6)."""

from __future__ import annotations

import json

from actiontrack.listing.types import ListRow

NO_MATCH_MESSAGE = "No items match the given filters."
EMPTY_STORE_MESSAGE = "No items found. Run actiontrack ingest <folder> first."
_HEADER = "ID\tSTATUS\tOWNER\tTASK\tDUE\tSOURCES"


def _cell(text: str) -> str:
    """Keep a value on one tab-separated line. The text is otherwise never shortened (LIST-4)."""
    return " ".join(text.replace("\t", " ").split("\n"))


def render_text(rows: list[ListRow]) -> str:
    """Return a header and one tab-separated line per row, all untruncated (LIST-1, LIST-4)."""
    lines = [_HEADER]
    for row in rows:
        sources = "; ".join(f"{source.file}:{source.line}" for source in row.sources)
        lines.append(
            "\t".join(
                [
                    str(row.id),
                    row.status.value,
                    _cell(row.owner_label),
                    _cell(row.task),
                    row.due.isoformat() if row.due else "-",
                    _cell(sources),
                ]
            )
        )
    return "\n".join(lines) + "\n"


def row_to_json(row: ListRow) -> dict[str, object]:
    """Return the JSON object of one row (LIST-6)."""
    return {
        "id": row.id,
        "status": row.status.value,
        "owner": row.owner,
        "owner_kind": row.owner_kind,
        "candidates": list(row.candidates),
        "task": row.task,
        "due": row.due.isoformat() if row.due else None,
        "sources": [
            {
                "file": source.file,
                "line": source.line,
                "meeting_date": source.meeting_date.isoformat() if source.meeting_date else None,
            }
            for source in row.sources
        ],
    }


def render_json(rows: list[ListRow]) -> str:
    """Return the rows as one JSON array. An empty result is ``[]`` (LIST-6, D-LIST-1)."""
    return json.dumps([row_to_json(row) for row in rows], indent=2, ensure_ascii=False) + "\n"
