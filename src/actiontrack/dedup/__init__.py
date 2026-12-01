"""Merge repeated items across meetings (DUP-1..5, DUE-6)."""

from actiontrack.dedup.merge import merge
from actiontrack.dedup.normalise import identity_key, normalise_task
from actiontrack.dedup.types import (
    DedupWarning,
    MergedItem,
    MergeResult,
    Occurrence,
    OwnerKind,
    OwnerRef,
    Source,
)

__all__ = [
    "DedupWarning",
    "MergeResult",
    "MergedItem",
    "Occurrence",
    "OwnerKind",
    "OwnerRef",
    "Source",
    "identity_key",
    "merge",
    "normalise_task",
]
