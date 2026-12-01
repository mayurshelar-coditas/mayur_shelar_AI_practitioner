"""Convert between the pure modules' types and the store's (design D-1). Pure."""

from __future__ import annotations

from collections.abc import Iterable

from actiontrack.dedup import MergedItem, OwnerRef
from actiontrack.owners import Ambiguous, Group, Person
from actiontrack.store import ItemInput, OwnerValue, SourceValue


def owner_value(owner: OwnerRef) -> OwnerValue:
    """Convert a ``dedup`` owner to the store's owner value."""
    return OwnerValue(owner.kind, owner.name, owner.candidates)


def owner_ref_of(owner: object) -> OwnerRef:
    """Convert an ``owners`` result to the owner value ``dedup`` uses (design D-1)."""
    if isinstance(owner, Person):
        return OwnerRef.person(owner.full_name)
    if isinstance(owner, Group):
        return OwnerRef.group(owner.name)
    if isinstance(owner, Ambiguous):
        return OwnerRef.ambiguous(*owner.candidates)
    return OwnerRef.unassigned()


def to_store_inputs(items: Iterable[MergedItem]) -> list[ItemInput]:
    """Convert merged items to what ``Store.save`` takes, keeping their order (DUP-6)."""
    return [
        ItemInput(
            key=item.key,
            owner=owner_value(item.owner),
            group_ref=item.group_ref,
            task=item.task,
            due=item.due,
            raw_due=item.raw_due,
            due_history=item.due_history,
            done=item.done,
            done_at=item.done_at,
            sources=tuple(
                SourceValue(s.file, s.line, s.meeting_date, s.meeting_title, s.checked)
                for s in item.sources
            ),
            collaborators=tuple(owner_value(c) for c in item.collaborators),
        )
        for item in items
    ]
