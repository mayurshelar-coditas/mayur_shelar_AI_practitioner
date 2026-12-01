"""Build, filter and sort ``list`` rows (LIST-1, LIST-2, LIST-3, OWN-7, OWN-8). Pure."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from datetime import date

from actiontrack.listing.types import (
    STATUS_VALUES,
    InvalidDueBefore,
    InvalidStatus,
    ListRow,
)
from actiontrack.owners import resolve_argument
from actiontrack.status import InvalidToday, Status, derive_status, parse_today
from actiontrack.store import Item, Store


def owner_label(item: Item) -> str:
    """Return the owner text of a row (OWN-7, D-LIST-2)."""
    owner = item.owner
    if owner.kind == "unassigned":
        return "(unassigned)"
    if owner.kind == "ambiguous":
        firsts = {name.split()[0] for name in owner.candidates}
        prefix = f"{next(iter(firsts))} " if len(firsts) == 1 else ""
        return f"{prefix}(ambiguous: {' | '.join(owner.candidates)})"
    return owner.name or "(unassigned)"


def _row(item: Item, today: date) -> ListRow:
    return ListRow(
        id=item.id,
        status=derive_status(item.done, item.due, today),
        owner=item.owner.name if item.owner.kind in {"person", "group"} else None,
        owner_kind=item.owner.kind,
        candidates=item.owner.candidates,
        owner_label=owner_label(item),
        task=item.task,
        due=item.due,
        sources=item.sources,
    )


def _sort_key(row: ListRow) -> tuple[bool, date, int]:
    """Due date ascending, no due date last, then id (LIST-3). The database order is never used."""
    return (row.due is None, row.due or date.min, row.id)


def known_people(items: Iterable[Item], extra_names: Sequence[str]) -> list[str]:
    """The roster for ``--owner``: owners, ambiguity candidates and collaborators in the store,
    plus the config names (OWN-8)."""
    names: set[str] = set(extra_names)
    for item in items:
        for owner in (item.owner, *item.collaborators):
            if owner.kind == "person" and owner.name:
                names.add(owner.name)
            names.update(owner.candidates)
    return sorted(names)


def parse_status(text: str) -> Status:
    """Validate ``--status`` (LIST-5)."""
    if text not in STATUS_VALUES:
        raise InvalidStatus(text)
    return Status(text)


def parse_due_before(text: str) -> date:
    """Validate ``--due-before`` as ``YYYY-MM-DD`` (LIST-5)."""
    try:
        return parse_today(text)
    except InvalidToday as error:
        raise InvalidDueBefore(text) from error


def rows_from_items(
    items: Iterable[Item],
    today: date,
    *,
    owner: str | None = None,
    status: str | None = None,
    due_before: str | None = None,
    extra_names: Sequence[str] = (),
) -> list[ListRow]:
    """Filter, derive status and sort (LIST-2, LIST-3). Filters combine with AND.

    Options are validated first. ``--owner`` takes a full name or a first name that matches one
    roster person; a first name matching two raises ``AmbiguousOwner`` (OWN-8). Items whose
    ambiguity set contains the person are not included (D-OWN-5). ``--due-before`` is strictly
    before and excludes items without a due date.
    """
    wanted_status = parse_status(status) if status is not None else None
    cutoff = parse_due_before(due_before) if due_before is not None else None
    all_items = list(items)
    person = None
    if owner is not None:
        person = resolve_argument(owner, known_people(all_items, extra_names))
    rows: list[ListRow] = []
    for item in all_items:
        if person is not None and not (
            item.owner.kind == "person" and item.owner.name == person.full_name
        ):
            continue
        row = _row(item, today)
        if wanted_status is not None and row.status is not wanted_status:
            continue
        if cutoff is not None and (row.due is None or row.due >= cutoff):
            continue
        rows.append(row)
    return sorted(rows, key=_sort_key)


def select_rows(
    store: Store,
    today: date,
    *,
    owner: str | None = None,
    status: str | None = None,
    due_before: str | None = None,
    extra_names: Sequence[str] = (),
) -> list[ListRow]:
    """Read every item from the store and return the matching rows (LIST-1..4). No paging."""
    return rows_from_items(
        store.get_all(), today, owner=owner, status=status, due_before=due_before,
        extra_names=extra_names,
    )
