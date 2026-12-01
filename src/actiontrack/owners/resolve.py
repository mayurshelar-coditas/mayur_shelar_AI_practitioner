"""Resolve owner phrases and the ``--owner`` argument (OWN-1..9, FUP-5, Q3). Pure."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence

from actiontrack.owners.matching import QueryKind, matches, parse_query, tokens_of, unique_names
from actiontrack.owners.types import (
    Ambiguous,
    AmbiguousOwner,
    Group,
    Owner,
    OwnerWarning,
    Person,
    Resolution,
    Unassigned,
    UnknownOwner,
)

_GROUPS = {"everyone": "Everyone", "team": "Team"}
_UNASSIGNED = {"someone", "tbd"}
_SUPPORTER = re.compile(r"(.*?)\s*\(\s*with\s+(.+?)\s*\)\s*", re.IGNORECASE)


def build_roster(
    attendee_lists: Iterable[Sequence[str]], config_names: Iterable[str]
) -> tuple[str, ...]:
    """Return every attendee of every note plus the config names, de-duplicated and sorted (OWN-2).

    The result does not depend on the order of the inputs.
    """
    names: list[str] = [name for names_ in attendee_lists for name in names_]
    names.extend(config_names)
    return tuple(unique_names(names))


def _candidates(phrase: str, attendees: Sequence[str], roster: Sequence[str]) -> list[str]:
    """Attendees first; the roster only when no attendee matches (OWN-2)."""
    query = parse_query(phrase)
    if query is None:
        return []
    found = unique_names([name for name in attendees if matches(query, name)])
    if found:
        return found
    return unique_names([name for name in roster if matches(query, name)])


def _fold_aliases(aliases: Mapping[str, str] | None) -> dict[tuple[str, ...], str]:
    return {tokens_of(phrase): target for phrase, target in (aliases or {}).items()}


def _resolve_single(
    phrase: str,
    attendees: Sequence[str],
    roster: Sequence[str],
    aliases: dict[tuple[str, ...], str],
) -> tuple[Owner, OwnerWarning | None]:
    text = phrase.strip()
    word = text.casefold()
    if word in _GROUPS:
        return Group(_GROUPS[word]), None
    if word in _UNASSIGNED or not text:
        return Unassigned(), None
    found = _candidates(text, attendees, roster)
    if len(found) == 1:
        return Person(found[0]), None
    if len(found) > 1:
        query = parse_query(text)
        bare = query is not None and query.kind is QueryKind.FIRST_NAME
        target = aliases.get(tokens_of(text)) if bare else None
        if target is not None and target in found:  # D-OWN-2, D-11: only a real candidate
            return Person(target), None
        return Ambiguous(tuple(found)), None
    return (
        Unassigned(raw_phrase=phrase),
        OwnerWarning(
            "owner-not-in-roster", f"owner {phrase!r} matches nobody in the meeting or the roster"
        ),
    )


def resolve(
    phrase: str | None,
    attendees: Sequence[str],
    roster: Sequence[str],
    aliases: Mapping[str, str] | None = None,
) -> Resolution:
    """Resolve one raw owner phrase to owners and collaborators (OWN-1..7, Q3).

    ``attendees`` are the meeting's attendees; ``roster`` is every known person (see
    ``build_roster``). The call is stateless: naming one person on another line never
    changes what a bare first name means (OWN-4). Unknown input is ``Unassigned``, never
    the closest name (C-4).
    """
    if phrase is None or not phrase.strip():
        return Resolution((Unassigned(),), (), ())
    folded = _fold_aliases(aliases)
    main = phrase.strip()
    collaborators: list[Person | Ambiguous] = []
    warnings: list[OwnerWarning] = []
    supporter = _SUPPORTER.fullmatch(main)
    if supporter is not None:
        main = supporter.group(1)
        for part in supporter.group(2).split("&"):
            owner, warning = _resolve_single(part, attendees, roster, folded)
            if isinstance(owner, (Person, Ambiguous)):
                collaborators.append(owner)
            else:  # D-12: a collaborator who is nobody is only a warning
                warnings.append(warning or OwnerWarning(
                    "owner-not-in-roster", f"collaborator {part.strip()!r} is not a person"))
    owners: list[Owner] = []
    for part in main.split("&"):
        owner, warning = _resolve_single(part, attendees, roster, folded)
        owners.append(owner)
        if warning is not None:
            warnings.append(warning)
    return Resolution(tuple(owners), tuple(collaborators), tuple(warnings))


def resolve_argument(text: str, roster: Sequence[str]) -> Person:
    """Resolve the ``--owner`` / ``followup`` argument against the roster (OWN-8, FUP-5).

    Accepts a full name, or a first name that matches exactly one roster person,
    case-insensitively. More than one match raises ``AmbiguousOwner`` with the sorted
    candidates. Nobody raises ``UnknownOwner``. Qualifier forms such as ``Priya N.`` are not
    accepted (D-OWN-3).
    """
    wanted = tokens_of(text)
    if not wanted or text.strip().endswith("."):
        raise UnknownOwner(text)
    names = unique_names(list(roster))
    exact = [name for name in names if tokens_of(name) == wanted]
    if exact:
        return Person(exact[0])
    if len(wanted) == 1:
        first = [name for name in names if tokens_of(name)[0] == wanted[0]]
        if len(first) == 1:
            return Person(first[0])
        if len(first) > 1:
            raise AmbiguousOwner(text, tuple(first))
    raise UnknownOwner(text)
