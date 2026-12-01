"""Test-only helper: run the pure modules over the real corpus to get dedup occurrences.

``ingest`` does this for real (and is tested separately against the same golden counts).
This copy exists so ``dedup`` can be tested before ``ingest`` is built, and stays small.
"""

from __future__ import annotations

from pathlib import Path

from actiontrack.dates import resolve_due
from actiontrack.dedup import Occurrence, OwnerRef, Source
from actiontrack.metadata import extract_metadata
from actiontrack.owners import Ambiguous, Group, Person, Unassigned, build_roster, resolve
from actiontrack.parser import parse_items
from conftest import NOTES_DIR


def readable_notes(folder: Path = NOTES_DIR) -> dict[str, str]:
    notes: dict[str, str] = {}
    for path in sorted(folder.glob("*.md")):
        data = path.read_bytes()
        if data and b"\x00" not in data:
            notes[path.name] = data.decode("utf-8")
    return notes


def owner_ref(owner: object) -> OwnerRef:
    if isinstance(owner, Person):
        return OwnerRef.person(owner.full_name)
    if isinstance(owner, Group):
        return OwnerRef.group(owner.name)
    if isinstance(owner, Ambiguous):
        return OwnerRef.ambiguous(*owner.candidates)
    assert isinstance(owner, Unassigned)
    return OwnerRef.unassigned()


def corpus_occurrences(folder: Path = NOTES_DIR) -> list[Occurrence]:
    """Return the occurrences of every readable note, in processing (date) order."""
    notes = readable_notes(folder)
    metas = {name: extract_metadata(name, text) for name, text in notes.items()}
    roster = build_roster([m.attendees for m in metas.values()], [])
    order = sorted(
        notes, key=lambda n: (metas[n].date is None, metas[n].date.isoformat() if metas[n].date else "", n)
    )
    occurrences: list[Occurrence] = []
    for name in order:
        meta = metas[name]
        for item in parse_items(notes[name], meta.end_line).items:
            result = resolve(item.owner_phrase, meta.attendees, roster)
            task = item.task
            if result.warnings and isinstance(result.owners[0], Unassigned) and item.owner_phrase:
                task = item.body
            due = resolve_due(item.due_phrase, meta.date)
            group_ref = f"{name}:{item.line}" if len(result.owners) > 1 else None
            for owner in result.owners:
                occurrences.append(
                    Occurrence(
                        owner=owner_ref(owner), task=task, due=due.date, raw_due=due.raw,
                        checked=item.checked,
                        source=Source(name, item.line, meta.date, meta.title, item.checked),
                        group_ref=group_ref,
                        collaborators=tuple(owner_ref(c) for c in result.collaborators),
                    )
                )
    return occurrences
