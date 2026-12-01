"""Result types of the owners module (OWN-1..9). A small closed set of frozen dataclasses.

A name and a marker can never be confused: a person is ``Person``, a group is ``Group``,
no owner is ``Unassigned`` and an unresolved first name is ``Ambiguous`` (C-4).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Person:
    """A resolved person, by canonical full name (OWN-2)."""

    full_name: str


@dataclass(frozen=True)
class Group:
    """A group owner (``Everyone`` or ``Team``). It never fans out to attendees (OWN-5, Q7)."""

    name: str


@dataclass(frozen=True)
class Unassigned:
    """No owner (OWN-7). ``raw_phrase`` keeps the text of a phrase that matched nobody."""

    raw_phrase: str | None = field(default=None, compare=False)


@dataclass(frozen=True)
class Ambiguous:
    """Two or more people match and nothing qualifies the name (OWN-3).

    Holds the candidates only, stored sorted, so there is no "best guess" to read.
    """

    candidates: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "candidates", tuple(sorted(set(self.candidates))))


Owner = Person | Group | Unassigned | Ambiguous


@dataclass(frozen=True)
class OwnerWarning:
    """A phrase that could not be resolved (D-OWN-6). The message names the phrase."""

    code: str
    message: str


@dataclass(frozen=True)
class Resolution:
    """The result for one owner phrase: owners (one per person for ``A & B``), collaborators
    (from ``X (with Y)``) and warnings (OWN-6, OWN-7)."""

    owners: tuple[Owner, ...]
    collaborators: tuple[Person | Ambiguous, ...]
    warnings: tuple[OwnerWarning, ...]


class OwnerError(Exception):
    """Base class of errors for the ``--owner`` argument. ``cli`` maps them to exit codes."""


class AmbiguousOwner(OwnerError):
    """The argument matches more than one roster person (OWN-8, exit code 2).

    Carries the sorted candidates only: no picked person, no union (FUP-5).
    """

    def __init__(self, text: str, candidates: tuple[str, ...]) -> None:
        names = ", ".join(candidates)
        super().__init__(f"{text!r} matches more than one person ({names}); use the full name")
        self.candidates = tuple(sorted(candidates))


class UnknownOwner(OwnerError):
    """The argument matches nobody (D-OWN-3, exit code 1)."""

    def __init__(self, text: str) -> None:
        super().__init__(f"no person named {text!r}; check the spelling or use the full name")
        self.text = text
