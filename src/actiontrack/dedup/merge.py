"""Merge occurrences into items (DUP-1..5, DUE-6). Pure and deterministic."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date

from actiontrack.dedup.normalise import identity_key
from actiontrack.dedup.types import (
    DedupWarning,
    MergedItem,
    MergeResult,
    Occurrence,
    OwnerRef,
)


def _order(occurrence: Occurrence) -> tuple[bool, date, str, int, str, str, tuple[str, ...], str]:
    """Meeting date, file name, line; an unknown date sorts last (D-DUP-3).

    The fan-out of ``A & B`` gives two occurrences on the same line, so owner and task break
    the tie: the result never depends on the order the caller passed them in (C-6).
    """
    source = occurrence.source
    owner = occurrence.owner
    known = source.meeting_date
    return (known is None, known or date.min, source.file, source.line,
            owner.kind, owner.name or "", owner.candidates, occurrence.task)


def _final_due(group: list[Occurrence]) -> tuple[date | None, str | None, tuple[date, ...]]:
    """The due date of the latest occurrence that has one wins; earlier different dates are history
    (DUE-6, D-DUP-1)."""
    dated = [occurrence for occurrence in group if occurrence.due is not None]
    if not dated:
        raws = [occurrence.raw_due for occurrence in group if occurrence.raw_due]
        return None, (raws[-1] if raws else None), ()
    winner = dated[-1]
    history: list[date] = []
    for occurrence in dated[:-1]:
        if occurrence.due != winner.due and occurrence.due not in history and occurrence.due:
            history.append(occurrence.due)
    return winner.due, winner.raw_due, tuple(history)


def _reopened_warning(group: list[Occurrence]) -> DedupWarning | None:
    """Warn when an unchecked occurrence follows a checked one; the item stays done (DUP-3, Q8)."""
    first_checked = next((i for i, o in enumerate(group) if o.checked), None)
    if first_checked is None:
        return None
    later_open = next((o for o in group[first_checked + 1:] if not o.checked), None)
    if later_open is None:
        return None
    checked = group[first_checked]
    return DedupWarning(
        "reopened-looking",
        f"{group[0].task!r} was checked in {checked.source.file} but appears unchecked in "
        f"{later_open.source.file}; it stays done",
    )


def _collaborators(group: list[Occurrence]) -> tuple[OwnerRef, ...]:
    seen: list[OwnerRef] = []
    for occurrence in group:
        for collaborator in occurrence.collaborators:
            if collaborator not in seen:
                seen.append(collaborator)
    return tuple(seen)


def merge(occurrences: Iterable[Occurrence]) -> MergeResult:
    """Merge occurrences that have the same identity into items (DUP-1..5, DUE-6).

    The input order never matters: occurrences are sorted by (meeting date, file, line)
    first. Different people never merge (DUP-4), ambiguous and resolved owners stay
    separate (D-DUP-2), and similar-but-unequal tasks stay separate (DUP-5). Items are
    returned in order of first appearance. Every occurrence stays a source (DUP-2).
    """
    groups: dict[tuple[str, ...], list[Occurrence]] = {}
    for occurrence in sorted(occurrences, key=_order):
        key = identity_key(occurrence.owner, occurrence.task, occurrence.raw_due)
        groups.setdefault(key, []).append(occurrence)
    items: list[MergedItem] = []
    warnings: list[DedupWarning] = []
    for key, group in groups.items():
        due, raw_due, history = _final_due(group)
        first_checked = next((o for o in group if o.checked), None)
        reopened = _reopened_warning(group)
        if reopened is not None:
            warnings.append(reopened)
        items.append(
            MergedItem(
                key=key,
                owner=group[0].owner,
                task=group[0].task,
                due=due,
                raw_due=raw_due,
                due_history=history,
                done=first_checked is not None,
                done_at=first_checked.source.meeting_date if first_checked else None,
                sources=tuple(o.source for o in group),
                group_ref=group[0].group_ref,
                collaborators=_collaborators(group),
            )
        )
    return MergeResult(tuple(items), tuple(warnings))
