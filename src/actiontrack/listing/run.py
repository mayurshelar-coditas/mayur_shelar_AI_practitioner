"""Run ``actiontrack list`` (LIST-1..6). Returns the stdout text; ``cli`` prints it."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date

from actiontrack.listing.render import (
    EMPTY_STORE_MESSAGE,
    NO_MATCH_MESSAGE,
    render_json,
    render_text,
)
from actiontrack.listing.rows import select_rows
from actiontrack.store import Store


def run_list(
    store: Store,
    today: date,
    *,
    owner: str | None = None,
    status: str | None = None,
    due_before: str | None = None,
    extra_names: Sequence[str] = (),
    as_json: bool = False,
) -> str:
    """Return the output of ``list`` (LIST-1..6).

    Bad options raise typed errors that ``cli`` maps to exit codes: ``InvalidStatus`` and
    ``InvalidDueBefore`` (2), ``AmbiguousOwner`` (2), ``UnknownOwner`` (1). With nothing to
    show, text mode returns a clear message and JSON mode returns ``[]`` (LIST-5, D-LIST-1,
    D-LIST-3). ``today`` is injected so the result is deterministic (NFR-1).
    """
    rows = select_rows(
        store, today, owner=owner, status=status, due_before=due_before, extra_names=extra_names
    )
    if as_json:
        return render_json(rows)
    if not rows:
        empty = not store.get_all()
        return (EMPTY_STORE_MESSAGE if empty else NO_MATCH_MESSAGE) + "\n"
    return render_text(rows)
