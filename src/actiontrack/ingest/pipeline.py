"""Turn notes into occurrences: metadata, parser, owners, dates (ING-5, OWN-2, OWN-6, OWN-7, DUE-1).

Pure. The roster is built from every note before any owner is resolved, so a note with no
attendee list can still resolve ``Sam`` through the other notes (OWN-2).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date

from actiontrack.dates import resolve_due
from actiontrack.dedup import Occurrence, Source
from actiontrack.ingest.collect import NoteFile
from actiontrack.ingest.convert import owner_ref_of
from actiontrack.ingest.types import IngestWarning
from actiontrack.metadata import MeetingMetadata, extract_metadata
from actiontrack.owners import Unassigned, build_roster, resolve
from actiontrack.parser import RawItem, parse_items


@dataclass(frozen=True)
class Built:
    """Occurrences in processing order, the warnings so far, and the order of the notes."""

    occurrences: tuple[Occurrence, ...]
    warnings: tuple[IngestWarning, ...]
    order: tuple[str, ...]


def _chronological(
    notes: Sequence[NoteFile], metas: Mapping[str, MeetingMetadata]
) -> list[NoteFile]:
    """Order by meeting date, then file name; a wholly unknown date goes last (ING-5, D-ING-1)."""
    def key(note: NoteFile) -> tuple[bool, date, str]:
        known = metas[note.name].date
        return (known is None, known or date.min, note.name)

    return sorted(notes, key=key)


def _located(file: str, line: int | None, message: str) -> str:
    return f"{file}:{line}: {message}" if line is not None else f"{file}: {message}"


def _item_occurrences(
    note: NoteFile,
    meta: MeetingMetadata,
    item: RawItem,
    roster: Sequence[str],
    aliases: Mapping[str, str] | None,
    warnings: list[IngestWarning],
) -> list[Occurrence]:
    """Resolve one parsed item into one occurrence per owner (OWN-6)."""
    result = resolve(item.owner_phrase, meta.attendees, roster, aliases)
    for owner_warning in result.warnings:
        warnings.append(IngestWarning(owner_warning.code, note.name, item.line,
                                      _located(note.name, item.line, owner_warning.message)))
    task = item.task
    only = result.owners[0]
    if len(result.owners) == 1 and isinstance(only, Unassigned) and only.raw_phrase is not None:
        task = item.body  # D-PARSE-1: the candidate was not an owner, so the whole text is the task
    due = resolve_due(item.due_phrase, meta.date)
    if due.warning is not None:
        warnings.append(IngestWarning(due.warning.code, note.name, item.line,
                                      _located(note.name, item.line, due.warning.message)))
    group_ref = f"{note.name}:{item.line}" if len(result.owners) > 1 else None
    source = Source(note.name, item.line, meta.date, meta.title, item.checked)
    collaborators = tuple(owner_ref_of(c) for c in result.collaborators)
    return [
        Occurrence(owner=owner_ref_of(owner), task=task, due=due.date, raw_due=due.raw,
                   checked=item.checked, source=source, group_ref=group_ref,
                   collaborators=collaborators)
        for owner in result.owners
    ]


def build_occurrences(
    notes: Sequence[NoteFile],
    roster_names: Sequence[str] = (),
    aliases: Mapping[str, str] | None = None,
) -> Built:
    """Run the pure modules over every readable note (ING-5, OWN-2, OWN-6, OWN-7, DUE-1)."""
    metas = {note.name: extract_metadata(note.name, note.text) for note in notes}
    roster = build_roster([meta.attendees for meta in metas.values()], roster_names)
    ordered = _chronological(notes, metas)
    warnings: list[IngestWarning] = []
    occurrences: list[Occurrence] = []
    for note in ordered:
        meta = metas[note.name]
        for meta_warning in meta.warnings:
            warnings.append(IngestWarning(meta_warning.code, note.name, None, meta_warning.message))
        parsed = parse_items(note.text, meta.end_line)
        for parse_warning in parsed.warnings:
            text = _located(note.name, parse_warning.line, parse_warning.message)
            warnings.append(IngestWarning(parse_warning.code, note.name, parse_warning.line, text))
        for item in parsed.items:
            occurrences.extend(_item_occurrences(note, meta, item, roster, aliases, warnings))
    return Built(tuple(occurrences), tuple(warnings), tuple(note.name for note in ordered))
