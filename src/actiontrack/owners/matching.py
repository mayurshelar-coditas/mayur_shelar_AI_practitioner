"""Name matching on normalised tokens (OWN-1, OWN-4). No fuzzy or substring matching."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class QueryKind(Enum):
    """The shape of an owner phrase."""

    FIRST_NAME = "first name"
    QUALIFIED = "first name and last initial"
    FULL_NAME = "full name"


@dataclass(frozen=True)
class NameQuery:
    """A phrase turned into tokens: case-folded, ``@`` and trailing ``.`` removed."""

    kind: QueryKind
    tokens: tuple[str, ...]


def tokens_of(text: str) -> tuple[str, ...]:
    """Return the case-folded words of ``text`` with a leading ``@`` and trailing dots removed."""
    words = text.strip().lstrip("@").split()
    return tuple(word.rstrip(".").casefold() for word in words if word.rstrip("."))


def parse_query(phrase: str) -> NameQuery | None:
    """Classify an owner phrase (OWN-1), or return ``None`` if it has no name-like shape."""
    tokens = tokens_of(phrase)
    if not tokens:
        return None
    if len(tokens) == 1:
        return NameQuery(QueryKind.FIRST_NAME, tokens)
    if len(tokens) == 2 and len(tokens[1]) == 1:
        return NameQuery(QueryKind.QUALIFIED, tokens)
    return NameQuery(QueryKind.FULL_NAME, tokens)


def matches(query: NameQuery, full_name: str) -> bool:
    """Return whether ``full_name`` is a match for ``query`` (OWN-1, OWN-4)."""
    name_tokens = tokens_of(full_name)
    if not name_tokens:
        return False
    if query.kind is QueryKind.FIRST_NAME:
        return name_tokens[0] == query.tokens[0]
    if query.kind is QueryKind.QUALIFIED:
        return (
            len(name_tokens) >= 2
            and name_tokens[0] == query.tokens[0]
            and name_tokens[-1][0] == query.tokens[1]
        )
    return name_tokens == query.tokens


def unique_names(names: list[str] | tuple[str, ...]) -> list[str]:
    """Return ``names`` without duplicates (compared by tokens), sorted (C-6)."""
    seen: dict[tuple[str, ...], str] = {}
    for name in names:
        key = tokens_of(name)
        if key and (key not in seen or name < seen[key]):
            seen[key] = name
    return sorted(seen.values(), key=lambda name: (tokens_of(name), name))
