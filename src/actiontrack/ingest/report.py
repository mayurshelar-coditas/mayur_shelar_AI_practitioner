"""Format the ingest report (ING-6). Plain text, one labelled line per count (design section 5)."""

from __future__ import annotations

from actiontrack.ingest.types import IngestReport


def format_report(report: IngestReport) -> str:
    """Return the report for stdout. It holds no warnings: those go to stderr (NFR-4)."""
    lines = [f"files read: {report.files_read}", f"files skipped: {len(report.skipped)}"]
    lines.extend(f"  - {skipped.name}: {skipped.reason}" for skipped in report.skipped)
    lines.extend(
        [
            f"files ignored (not .md): {report.files_ignored}",
            f"items found: {report.items_found}",
            f"new: {report.items_new}",
            f"merged: {report.items_merged}",
            f"unowned: {report.unowned}",
            f"ambiguous-owner: {report.ambiguous}",
            f"undated: {report.undated}",
            f"warnings: {len(report.warnings)}",
        ]
    )
    return "\n".join(lines) + "\n"
