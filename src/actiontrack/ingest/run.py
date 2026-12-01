"""Run ``actiontrack ingest <folder>`` (ING-1..8). Orchestrates the pure modules and the store."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

from actiontrack.dedup import merge
from actiontrack.ingest.collect import collect_notes
from actiontrack.ingest.convert import to_store_inputs
from actiontrack.ingest.pipeline import build_occurrences
from actiontrack.ingest.types import IngestReport, IngestWarning
from actiontrack.store import Store


def ingest_folder(
    folder: Path,
    store_path: Path,
    *,
    roster_names: Sequence[str] = (),
    aliases: Mapping[str, str] | None = None,
    dry_run: bool = False,
) -> IngestReport:
    """Read the notes in ``folder``, update the store and return the report (ING-1..8).

    ``roster_names`` and ``aliases`` come from ``config`` and are passed in as values (A-3).
    A missing folder raises before the store is touched (ING-8). With ``dry_run`` the store
    is opened read-only, never created, and the report is the same (ING-7). The result does
    not depend on the clock: due dates come from the meeting date (NFR-1).
    """
    collected = collect_notes(folder)
    built = build_occurrences(collected.notes, roster_names, aliases)
    merged = merge(built.occurrences)
    inputs = to_store_inputs(merged.items)
    if dry_run:
        with Store.open(store_path, read_only=True) as store:
            saved = store.plan(inputs)
    else:
        with Store.open(store_path) as store:
            saved = store.save(inputs)
    warnings = [
        IngestWarning(
            "file-skipped", skipped.name, None, f"skipped {skipped.name}: {skipped.reason}"
        )
        for skipped in collected.skipped
    ]
    warnings.extend(built.warnings)
    warnings.extend(
        IngestWarning(w.code, "", None, w.message) for w in merged.warnings
    )
    items = merged.items
    return IngestReport(
        files_read=len(collected.notes),
        skipped=collected.skipped,
        files_ignored=collected.ignored,
        items_found=len(built.occurrences),
        items_new=saved.new,
        items_merged=len(built.occurrences) - len(items),
        unowned=sum(item.owner.kind == "unassigned" for item in items),
        ambiguous=sum(item.owner.kind == "ambiguous" for item in items),
        undated=sum(any(s.meeting_date is None for s in item.sources) for item in items),
        warnings=tuple(warnings),
        processing_order=built.order,
    )
