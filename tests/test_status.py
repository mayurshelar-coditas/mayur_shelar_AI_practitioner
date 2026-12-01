"""status module: STAT-1, STAT-2, NFR-1. Cases come from src/actiontrack/status/test_cases.md."""

from __future__ import annotations

import dataclasses
from datetime import date
from itertools import product
from pathlib import Path

import pytest

from actiontrack.status import (
    FixedClock,
    InvalidToday,
    Status,
    SystemClock,
    days_overdue,
    derive_status,
    parse_today,
)
from audits import SRC_ROOT, find_clock_reads, iter_sources, module_of

D = date.fromisoformat


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


@pytest.mark.parametrize(
    ("done", "due", "today", "expected"),
    [
        case("TC-STAT-01", True, "2026-09-10", "2026-09-11", Status.DONE),
        case("TC-STAT-02", True, None, "2026-09-11", Status.DONE),
        case("TC-STAT-03", True, "2026-09-10", "2026-09-09", Status.DONE),
        case("TC-STAT-04", False, None, "2026-09-11", Status.OPEN),
        case("TC-STAT-05", False, "2026-09-10", "2026-09-09", Status.OPEN),
        case("TC-STAT-06", False, "2026-09-10", "2026-09-10", Status.OPEN),
        case("TC-STAT-07", False, "2026-09-10", "2026-09-11", Status.OVERDUE),
        case("TC-STAT-08", False, "2026-12-31", "2027-01-01", Status.OVERDUE),
        case("TC-STAT-09", False, "2026-02-28", "2026-03-01", Status.OVERDUE),
        case("TC-STAT-10", False, "2028-02-29", "2028-03-01", Status.OVERDUE),
    ],
)
def test_STAT_1_truth_table(done: bool, due: str | None, today: str, expected: Status) -> None:
    assert derive_status(done, D(due) if due else None, D(today)) is expected


def test_STAT_1_truth_table_only_three_values_ever_returned() -> None:  # TC-STAT-11
    dates = [D("2026-09-09"), D("2026-09-10"), D("2026-09-11")]
    results = {
        derive_status(done, due, today)
        for done, due, today in product([True, False], [None, *dates], dates)
    }
    assert results <= {Status.OPEN, Status.DONE, Status.OVERDUE}
    assert {s.value for s in Status} == {"open", "done", "overdue"}


def test_STAT_1_due_today_is_open() -> None:  # TC-STAT-06
    assert derive_status(False, D("2026-09-10"), D("2026-09-10")) is Status.OPEN


def test_STAT_1_no_due_never_overdue() -> None:  # TC-STAT-04
    assert derive_status(False, None, D("2999-01-01")) is Status.OPEN


def test_STAT_1_done_beats_overdue() -> None:  # TC-STAT-01
    assert derive_status(True, D("2026-09-10"), D("2026-09-11")) is Status.DONE


@pytest.mark.parametrize(
    ("due", "today", "expected"),
    [
        case("TC-STAT-12", "2026-09-10", "2026-09-11", 1),
        case("TC-STAT-13", "2026-09-10", "2026-10-10", 30),
        case("TC-STAT-14", "2026-02-28", "2026-03-01", 1),
        case("TC-STAT-15", "2028-02-28", "2028-03-01", 2),
        case("TC-STAT-16", "2026-12-31", "2027-01-01", 1),
    ],
)
def test_STAT_1_days_overdue(due: str, today: str, expected: int) -> None:
    assert days_overdue(D(due), D(today)) == expected


@pytest.mark.parametrize(
    ("due", "today"),
    [
        case("TC-STAT-17", "2026-09-10", "2026-09-10"),
        case("TC-STAT-18", "2026-09-11", "2026-09-10"),
    ],
)
def test_STAT_1_days_overdue_rejects_items_not_overdue(due: str, today: str) -> None:
    with pytest.raises(ValueError):
        days_overdue(D(due), D(today))


@pytest.mark.parametrize(
    ("text", "expected"),
    [case("TC-STAT-19", "2026-09-08", date(2026, 9, 8)), case("TC-STAT-20", "2028-02-29", date(2028, 2, 29))],
)
def test_STAT_2_parse_today_valid(text: str, expected: date) -> None:
    assert parse_today(text) == expected


@pytest.mark.parametrize(
    "bad",
    ["2026-9-8", "09/08/2026", "2026-02-30", "2026-13-01", "", " 2026-09-08", "2026-09-08 ",
     "tomorrow", "20260908", "2026-09-08T00:00"],
    ids=lambda text: "TC-STAT-21:" + (text or "empty"),
)
def test_STAT_2_parse_today_valid_and_invalid(bad: str) -> None:
    with pytest.raises(InvalidToday) as info:
        parse_today(bad)
    assert "YYYY-MM-DD" in str(info.value)
    assert repr(bad) in str(info.value) or bad in str(info.value)


def test_NFR_1_fixed_clock_is_stable() -> None:  # TC-STAT-22, TC-STAT-24
    clock = FixedClock(date(2026, 10, 15))
    assert [clock.today() for _ in range(3)] == [date(2026, 10, 15)] * 3
    with pytest.raises(dataclasses.FrozenInstanceError):
        clock.value = date(2000, 1, 1)  # type: ignore[misc]


def test_STAT_2_system_clock_returns_date() -> None:  # TC-STAT-23
    assert isinstance(SystemClock().today(), date)  # the type only, never the value


# --- static audit: the system clock is read only inside status (NFR-1) ------------------

@pytest.mark.parametrize(
    ("source", "lines"),
    [
        case("TC-STAT-25", "from datetime import date\nx = date.today()\n", [2]),
        case("TC-STAT-26", "from datetime import datetime\nx = datetime.now()\n", [2]),
        case("TC-STAT-27", "import datetime\nx = datetime.datetime.utcnow()\n", [2]),
        case("TC-STAT-28", "import time\nx = time.time()\n", [2]),
        case("TC-STAT-29", "from datetime import date as d\nx = d.today()\n", [2]),
        case("TC-STAT-30", "from datetime import date\nimport time\nx = date(2026, 1, 1)\n", []),
        case("TC-STAT-30", "def f(clock):\n    return clock.today()\n", []),
    ],
)
def test_NFR_1_no_system_clock_outside_status_audit_finds_violations(
    source: str, lines: list[int]
) -> None:
    assert find_clock_reads(source) == lines


def test_NFR_1_no_system_clock_outside_status() -> None:
    violations = [
        f"{path.relative_to(SRC_ROOT)}:{line}"
        for path in iter_sources(SRC_ROOT)
        if module_of(path) != "status"
        for line in find_clock_reads(path.read_text(encoding="utf-8"))
    ]
    assert violations == []  # TC-STAT-31, TC-STAT-32


def test_NFR_1_the_one_allowed_place_reads_the_clock() -> None:
    clock_source = (SRC_ROOT / "status" / "clock.py").read_text(encoding="utf-8")
    assert find_clock_reads(clock_source)  # proves the audit sees the real reader
