"""Derived status of an item (STAT-1). Pure: it never reads the clock."""

from __future__ import annotations

from datetime import date
from enum import Enum


class Status(str, Enum):
    """The three statuses. They are mutually exclusive (Q9) and ``overdue`` is never stored."""

    OPEN = "open"
    DONE = "done"
    OVERDUE = "overdue"


def derive_status(done: bool, due: date | None, today: date) -> Status:
    """Return ``done``, ``overdue`` or ``open`` for an item (STAT-1).

    ``done`` wins over ``overdue``. An item due today is ``open``. An item with no due
    date is never overdue.
    """
    if done:
        return Status.DONE
    if due is not None and due < today:
        return Status.OVERDUE
    return Status.OPEN


def days_overdue(due: date, today: date) -> int:
    """Return how many days ``due`` is before ``today`` (used by FUP-2).

    Callers must only ask for overdue items, so a date that is not before ``today``
    raises ``ValueError`` instead of returning a misleading number (STAT-1).
    """
    if due >= today:
        raise ValueError(f"{due.isoformat()} is not before {today.isoformat()}: not overdue")
    return (today - due).days
