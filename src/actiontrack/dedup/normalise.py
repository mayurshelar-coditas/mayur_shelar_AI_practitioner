"""Task normalisation and the identity key (DUP-1).

Changing ``normalise_task`` changes which items merge, so it is a behaviour change that
needs a ``CHANGELOG.md`` line. No fuzzy matching, similarity scores or stemming (DUP-5).
"""

from __future__ import annotations

import re

from actiontrack.dedup.types import OwnerRef

_ARTICLES = frozenset({"a", "an", "the"})


def _remove_due_phrase(text: str, due_phrase: str) -> str:
    """Remove a trailing due phrase and the ``by``/``on``/``from``/dash that introduced it."""
    pattern = (
        r"(?:[\s—–,-]*\b(?:by|on|from)\b)?[\s—–,-]*"
        + re.escape(due_phrase.lower().strip())
        + r"[\s.!]*$"
    )
    match = re.search(pattern, text)
    return text[: match.start()] if match else text


def normalise_task(task: str, due_phrase: str | None = None) -> str:
    """Return the comparison form of a task (DUP-1).

    Lowercase; remove the due phrase if it is still in the text; delete punctuation (it is
    deleted, not replaced by a space, so ``welcome-email`` becomes ``welcomeemail``);
    remove the whole words ``a``, ``an``, ``the``; collapse whitespace.
    """
    text = task.lower().strip()
    if due_phrase and due_phrase.strip():
        text = _remove_due_phrase(text, due_phrase)
    text = "".join(char for char in text if char.isalnum() or char.isspace())
    return " ".join(word for word in text.split() if word not in _ARTICLES)


def identity_key(owner: OwnerRef, task: str, due_phrase: str | None = None) -> tuple[str, ...]:
    """Return the identity of an item: owner (or ambiguity set) and normalised task (DUP-1).

    The only place that builds keys. The fan-out group reference is not part of it, so two
    people of an ``A & B`` item stay two items (DUP-4).
    """
    return (
        owner.kind,
        owner.name or "",
        "|".join(owner.candidates),
        normalise_task(task, due_phrase),
    )
