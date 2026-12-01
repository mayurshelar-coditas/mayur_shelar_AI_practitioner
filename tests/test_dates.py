"""dates module: DUE-1..5. Cases come from src/actiontrack/dates/test_cases.md.

``W`` in an expected column means: date ``None``, raw phrase kept, exactly one warning.
A row marked *corpus* uses a phrase that really occurs in ``notes/`` with the real meeting
date; ``test_DUE_corpus_phrases_all_have_table_rows`` depends on that.
"""

from __future__ import annotations

import re
import shutil
from datetime import date
from pathlib import Path

import pytest

from actiontrack.dates import Resolved, resolve_due
from actiontrack.metadata import extract_metadata
from actiontrack.parser import parse_items
from actiontrack.status import FixedClock
from conftest import NOTES_DIR

D = date.fromisoformat
W = "W"


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


def resolve(phrase: str | None, meeting: str | None) -> Resolved:
    return resolve_due(phrase, D(meeting) if meeting else None)


def check(phrase: str | None, meeting: str | None, expected: str | None) -> Resolved:
    found = resolve(phrase, meeting)
    if expected == W:
        assert found.date is None and found.warning is not None, (phrase, meeting, found)
    else:
        assert found.date == (D(expected) if expected else None), (phrase, meeting, found)
    assert found.raw == phrase
    return found


# (id, meeting date, phrase, expected, corpus?)
PHRASE_ROWS: list[tuple[str, str, str, str, bool]] = [
    ("TC-DUE-01", "2026-09-01", "2026-09-08", "2026-09-08", False),
    ("TC-DUE-02", "2026-09-18", "2026-09-25", "2026-09-25", True),
    ("TC-DUE-03", "2026-09-30", "2026-10-09", "2026-10-09", True),
    ("TC-DUE-08", "2026-09-03", "10 Sep", "2026-09-10", True),
    ("TC-DUE-09", "2026-09-14", "18 Sep", "2026-09-18", True),
    ("TC-DUE-10", "2026-09-21", "25 Sep", "2026-09-25", True),
    ("TC-DUE-11", "2026-09-24", "2 Oct", "2026-10-02", True),
    ("TC-DUE-12", "2026-09-30", "Oct 3rd", "2026-10-03", True),
    ("TC-DUE-13", "2026-09-30", "Oct 5th", "2026-10-05", True),
    ("TC-DUE-14", "2026-09-30", "7 Oct", "2026-10-07", True),
    ("TC-DUE-15", "2026-09-30", "15 October", "2026-10-15", True),
    ("TC-DUE-16", "2026-10-02", "12 Oct", "2026-10-12", True),
    ("TC-DUE-17", "2026-10-05", "9 Oct", "2026-10-09", True),
    ("TC-DUE-18", "2026-10-09", "23 Oct", "2026-10-23", True),
    ("TC-DUE-19", "2026-10-12", "15 Oct", "2026-10-15", True),
    ("TC-DUE-20", "2026-09-29", "9 Oct", "2026-10-09", True),
    ("TC-DUE-21", "2026-09-14", "Wed 16 Sep", "2026-09-16", True),
    *[("TC-DUE-22", "2026-09-03", p, "2026-09-10", False)
      for p in ["10 sep", "10 SEP", "Sep 10", "10 September"]],
    *[("TC-DUE-23", "2026-09-30", p, e, False) for p, e in [
        ("Oct 1st", "2026-10-01"), ("Oct 2nd", "2026-10-02"), ("Oct 3rd", "2026-10-03"),
        ("Oct 4th", "2026-10-04"), ("Oct 11th", "2026-10-11"), ("Oct 22nd", "2026-10-22"),
        ("OCT 3RD", "2026-10-03")]],
    ("TC-DUE-25", "2028-01-10", "29 Feb", "2028-02-29", False),
    ("TC-DUE-27", "2026-09-01", "Sept 5", "2026-09-05", False),
    ("TC-DUE-71", "2026-09-02", "tomorrow", "2026-09-03", True),
    ("TC-DUE-72", "2026-09-10", "tomorrow", "2026-09-11", True),
    ("TC-DUE-73", "2026-09-21", "EOD tomorrow", "2026-09-22", True),
    ("TC-DUE-74", "2026-09-30", "tomorrow", "2026-10-01", True),
    ("TC-DUE-75", "2026-10-06", "tomorrow", "2026-10-07", True),
    ("TC-DUE-76", "2026-10-07", "tomorrow", "2026-10-08", True),
    ("TC-DUE-77", "2026-10-14", "tomorrow", "2026-10-15", True),
    ("TC-DUE-78", "2026-10-08", "EOD", "2026-10-08", True),
    ("TC-DUE-79", "2026-10-10", "EOD", "2026-10-10", True),
    *[("TC-DUE-80", "2026-09-08", p, "2026-09-08", False) for p in ["today", "Today", "TODAY"]],
    ("TC-DUE-81", "2026-12-31", "tomorrow", "2027-01-01", False),
    ("TC-DUE-82", "2028-02-28", "tomorrow", "2028-02-29", False),
    ("TC-DUE-90", "2026-09-03", "end of next week", "2026-09-11", True),
    ("TC-DUE-91", "2026-09-08", "end of next week", "2026-09-18", False),
    ("TC-DUE-92", "2026-09-13", "end of next week", "2026-09-18", False),
    ("TC-DUE-93", "2026-09-14", "end of next week", "2026-09-25", False),
    ("TC-DUE-94", "2026-12-30", "end of next week", "2027-01-08", False),
    ("TC-DUE-95", "2026-09-30", "mid-October", "2026-10-15", True),
    ("TC-DUE-96", "2026-09-30", "Mid-October", "2026-10-15", False),
    ("TC-DUE-96", "2026-09-30", "mid-october", "2026-10-15", False),
    ("TC-DUE-97", "2026-10-20", "mid-October", "2026-10-15", False),
    ("TC-DUE-100", "2026-09-14", "end of month", "2026-09-30", True),
    ("TC-DUE-101", "2026-02-10", "end of month", "2026-02-28", False),
    ("TC-DUE-102", "2028-02-10", "end of month", "2028-02-29", False),
    ("TC-DUE-103", "2026-12-31", "end of month", "2026-12-31", False),
    ("TC-DUE-104", "2026-04-10", "end of month", "2026-04-30", False),
    ("TC-DUE-105", "2026-09-30", "End of Month", "2026-09-30", False),
    # Corpus phrases added to test_cases.md as TC-DUE-127 to 148 (found by the corpus guard).
    ("TC-DUE-127", "2026-09-01", "2026-09-08", "2026-09-08", True),
    ("TC-DUE-128", "2026-09-08", "Friday", "2026-09-11", True),
    ("TC-DUE-129", "2026-09-10", "2026-09-14", "2026-09-14", True),
    ("TC-DUE-130", "2026-09-16", "2026-09-21", "2026-09-21", True),
    ("TC-DUE-131", "2026-09-16", "Friday", "2026-09-18", True),
    ("TC-DUE-132", "2026-09-17", "2026-09-22", "2026-09-22", True),
    ("TC-DUE-133", "2026-09-17", "Monday", "2026-09-21", True),
    ("TC-DUE-134", "2026-09-22", "2026-09-25", "2026-09-25", True),
    ("TC-DUE-135", "2026-09-24", "Friday", "2026-09-25", True),
    ("TC-DUE-136", "2026-09-25", "2026-10-02", "2026-10-02", True),
    ("TC-DUE-137", "2026-09-28", "2026-10-01", "2026-10-01", True),
    ("TC-DUE-138", "2026-09-29", "2026-10-05", "2026-10-05", True),
    ("TC-DUE-139", "2026-09-30", "2026-10-02", "2026-10-02", True),
    ("TC-DUE-140", "2026-10-01", "2026-10-06", "2026-10-06", True),
    ("TC-DUE-141", "2026-10-01", "Friday", "2026-10-02", True),
    ("TC-DUE-142", "2026-10-02", "2026-10-09", "2026-10-09", True),
    ("TC-DUE-143", "2026-10-06", "2026-10-14", "2026-10-14", True),
    ("TC-DUE-144", "2026-10-08", "2026-10-09", "2026-10-09", True),
    ("TC-DUE-145", "2026-10-08", "9 Oct", "2026-10-09", True),
    ("TC-DUE-146", "2026-10-09", "2026-10-16", "2026-10-16", True),
    ("TC-DUE-147", "2026-10-12", "2026-10-30", "2026-10-30", True),
    ("TC-DUE-148", "2026-10-13", "2026-10-20", "2026-10-20", True),
]


@pytest.mark.parametrize(
    ("meeting", "phrase", "expected"),
    [pytest.param(m, p, e, id=f"{i}:{p}") for i, m, p, e, _ in PHRASE_ROWS],
)
def test_DUE_2_phrase_table(meeting: str, phrase: str, expected: str) -> None:
    check(phrase, meeting, expected)


def test_DUE_2_weekday_mismatch_in_a_day_month_phrase_warns_and_trusts_the_date() -> None:
    found = resolve("Thu 16 Sep", "2026-09-14")  # TC-DUE-28
    assert found.date == D("2026-09-16")
    assert found.warning is not None and found.warning.code == "weekday-mismatch"
    assert resolve("Wed 16 Sep", "2026-09-14").warning is None  # TC-DUE-21


# --- D. weekday phrases: strictly after the meeting ----------------------------------------------

WEEKDAY_ROWS: list[tuple[str, str, str, str]] = [
    ("TC-DUE-39", "2026-09-01", "Friday", "2026-09-04"), ("TC-DUE-40", "2026-09-01", "Thursday", "2026-09-03"),
    ("TC-DUE-41", "2026-09-03", "Monday", "2026-09-07"), ("TC-DUE-42", "2026-09-08", "Wed", "2026-09-09"),
    ("TC-DUE-43", "2026-09-09", "Friday", "2026-09-11"), ("TC-DUE-44", "2026-09-15", "Thursday", "2026-09-17"),
    ("TC-DUE-45", "2026-09-15", "Friday", "2026-09-18"), ("TC-DUE-46", "2026-09-18", "Mon", "2026-09-21"),
    ("TC-DUE-47", "2026-09-18", "Wednesday", "2026-09-23"), ("TC-DUE-48", "2026-09-21", "Friday", "2026-09-25"),
    ("TC-DUE-49", "2026-09-22", "Thursday", "2026-09-24"), ("TC-DUE-50", "2026-09-22", "Wednesday", "2026-09-23"),
    ("TC-DUE-51", "2026-09-23", "Thursday", "2026-09-24"), ("TC-DUE-52", "2026-09-24", "Monday", "2026-09-28"),
    ("TC-DUE-53", "2026-09-25", "Monday", "2026-09-28"), ("TC-DUE-54", "2026-09-28", "Wednesday", "2026-09-30"),
    ("TC-DUE-55", "2026-09-28", "Friday", "2026-10-02"), ("TC-DUE-56", "2026-09-29", "Thursday", "2026-10-01"),
    ("TC-DUE-57", "2026-09-30", "Friday", "2026-10-02"), ("TC-DUE-58", "2026-10-02", "Wednesday", "2026-10-07"),
    ("TC-DUE-59", "2026-10-03", "Friday", "2026-10-09"), ("TC-DUE-60", "2026-10-06", "Thursday", "2026-10-08"),
    ("TC-DUE-61", "2026-10-09", "Monday", "2026-10-12"), ("TC-DUE-62", "2026-10-10", "Tuesday", "2026-10-13"),
    ("TC-DUE-63", "2026-10-12", "Wednesday", "2026-10-14"), ("TC-DUE-64", "2026-10-13", "Friday", "2026-10-16"),
    ("TC-DUE-65", "2026-09-18", "Friday", "2026-09-25"), ("TC-DUE-66", "2026-09-08", "Tuesday", "2026-09-15"),
    ("TC-DUE-67", "2026-12-30", "Friday", "2027-01-01"),
    *[("TC-DUE-68", "2026-09-08", p, "2026-09-11") for p in
      ["friday", "FRIDAY", "Fri", "Friday.", "Friday!", "  Friday  "]],
    *[("TC-DUE-69", "2026-09-08", p, e) for p, e in [
        ("Mon", "2026-09-14"), ("Tue", "2026-09-15"), ("Wed", "2026-09-09"), ("Thu", "2026-09-10"),
        ("Fri", "2026-09-11"), ("Sat", "2026-09-12"), ("Sun", "2026-09-13")]],
]


@pytest.mark.parametrize(
    ("meeting", "phrase", "expected"),
    [pytest.param(m, p, e, id=f"{i}:{p.strip()}") for i, m, p, e in WEEKDAY_ROWS],
)
def test_DUE_2_weekday_strictly_after(meeting: str, phrase: str, expected: str) -> None:
    check(phrase, meeting, expected)


NEXT_ROWS = [
    ("TC-DUE-83", "2026-10-05", "next Tuesday", "2026-10-13"), ("TC-DUE-84", "2026-09-08", "next Tuesday", "2026-09-15"),
    ("TC-DUE-85", "2026-09-13", "next Tuesday", "2026-09-15"), ("TC-DUE-86", "2026-09-14", "next Tuesday", "2026-09-22"),
    ("TC-DUE-87", "2026-09-14", "next Monday", "2026-09-21"), ("TC-DUE-88", "2026-09-16", "next Friday", "2026-09-25"),
    ("TC-DUE-89", "2026-09-08", "Next tuesday", "2026-09-15"), ("TC-DUE-89", "2026-09-08", "NEXT TUESDAY", "2026-09-15"),
]


@pytest.mark.parametrize(
    ("meeting", "phrase", "expected"),
    [pytest.param(m, p, e, id=f"{i}:{p}") for i, m, p, e in NEXT_ROWS],
)
def test_DUE_2_next_weekday_means_following_calendar_week(meeting: str, phrase: str, expected: str) -> None:
    check(phrase, meeting, expected)


# --- C. year roll-over -------------------------------------------------------------------------

ROLL_ROWS = [
    ("TC-DUE-29", "2026-12-10", "10 Sep", "2026-09-10"), ("TC-DUE-30", "2026-12-10", "15 Mar", "2027-03-15"),
    ("TC-DUE-31", "2026-12-10", "11 Jun", "2026-06-11"), ("TC-DUE-32", "2026-12-10", "10 Jun", "2026-06-10"),
    ("TC-DUE-33", "2026-12-10", "9 Jun", "2027-06-09"), ("TC-DUE-34", "2026-08-31", "28 Feb", "2026-02-28"),
    ("TC-DUE-35", "2026-09-30", "3 Oct", "2026-10-03"), ("TC-DUE-36", "2026-01-05", "20 Dec", "2026-12-20"),
    ("TC-DUE-37", "2026-12-29", "3 Jan", "2027-01-03"), ("TC-DUE-38", "2028-03-31", "29 Feb", "2028-02-29"),
    ("TC-DUE-98", "2026-12-10", "mid-March", "2027-03-15"),
]


@pytest.mark.parametrize(
    ("meeting", "phrase", "expected"),
    [pytest.param(m, p, e, id=i) for i, m, p, e in ROLL_ROWS],
)
def test_DUE_4_year_roll_over(meeting: str, phrase: str, expected: str) -> None:
    check(phrase, meeting, expected)


# --- J. absent and unrecognised phrases ---------------------------------------------------------

UNRECOGNISED_ROWS: list[tuple[str, str, str]] = [
    ("TC-DUE-05", "2026-09-01", "2026-02-30"), ("TC-DUE-06", "2026-09-01", "2026-13-01"),
    ("TC-DUE-07", "2026-09-01", "2026-9-8"),
    *[("TC-DUE-24", "2026-09-03", p) for p in ["31 Feb", "30 Feb", "31 Apr", "31 Sep"]],
    ("TC-DUE-26", "2026-09-01", "29 Feb"),
    *[("TC-DUE-70", "2026-09-08", p) for p in ["Thurs", "Tues", "Weds"]],
    ("TC-DUE-99", "2026-09-30", "mid-Foo"),
    ("TC-DUE-108", "2026-10-14", "for November"), ("TC-DUE-109", "2026-10-14", "November"),
    *[("TC-DUE-110", "2026-09-08", p) for p in
      ["soon", "ASAP", "next sprint", "Q4", "end of the quarter", "sometime", "10%"]],
    *[("TC-DUE-111", "2026-09-08", p) for p in
      ["Friday afternoon", "Friday or Monday", "next Tuesday morning"]],
    ("TC-DUE-112", "2026-09-30", "results due 15 October"),
    ("TC-DUE-113", "2026-09-08", "by Friday"),
]


@pytest.mark.parametrize(
    ("meeting", "phrase"),
    [pytest.param(m, p, id=f"{i}:{p}") for i, m, p in UNRECOGNISED_ROWS],
)
def test_DUE_5_unrecognised_is_null_with_warning(meeting: str, phrase: str) -> None:
    found = check(phrase, meeting, W)
    assert found.warning is not None and found.warning.code == "due-unrecognised"
    assert phrase in found.warning.message


@pytest.mark.parametrize("phrase", [None, "", "   "], ids=["TC-DUE-106", "TC-DUE-107:empty", "TC-DUE-107:blank"])
def test_DUE_5_absent_phrase_has_no_warning(phrase: str | None) -> None:
    found = resolve(phrase, "2026-09-08")
    assert found.date is None and found.raw is None and found.warning is None


# --- K. unknown meeting date -----------------------------------------------------------------------

@pytest.mark.parametrize(
    "phrase",
    ["Friday", "tomorrow", "EOD", "today", "next Tuesday", "end of next week", "mid-October",
     "end of month", "10 Sep", "Oct 3rd", "Wed 16 Sep"],
    ids=lambda p: f"TC-DUE-115..117:{p}",
)
def test_DUE_5_relative_without_anchor_is_null(phrase: str) -> None:
    found = check(phrase, None, W)
    assert found.warning is not None and found.warning.code == "due-needs-meeting-date"


def test_DUE_5_unrecognised_without_anchor_gives_exactly_one_warning() -> None:  # TC-DUE-118
    found = resolve("soon", None)
    assert found.date is None and found.warning is not None
    assert found.warning.code == "due-unrecognised"


@pytest.mark.parametrize("meeting", [None, "2026-09-01"], ids=["TC-DUE-04:no-anchor", "TC-DUE-119:anchor"])
def test_DUE_5_absolute_without_anchor_resolves(meeting: str | None) -> None:
    found = resolve("2026-10-09", meeting)
    assert found.date == D("2026-10-09") and found.warning is None


# --- L. stored form ------------------------------------------------------------------------------------

ALL_PHRASE_CASES: list[tuple[str, str | None]] = (
    [(m, p) for _, m, p, _, _ in PHRASE_ROWS]
    + [(m, p) for _, m, p, _ in WEEKDAY_ROWS]
    + [(m, p) for _, m, p, _ in NEXT_ROWS]
    + [(m, p) for _, m, p, _ in ROLL_ROWS]
    + [(m, p) for _, m, p in UNRECOGNISED_ROWS]
)


def test_DUE_3_always_absolute_iso() -> None:
    iso = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    for meeting, phrase in ALL_PHRASE_CASES:
        found = resolve(phrase, meeting)
        assert found.date is None or isinstance(found.date, date)  # TC-DUE-120
        if found.date is not None:
            assert iso.match(found.date.isoformat())
        assert found.raw == phrase  # TC-DUE-121: raw is the input, character for character
    padded = resolve("  Friday  ", "2026-09-08")  # TC-DUE-114
    assert padded.date == D("2026-09-11") and padded.raw == "  Friday  "
    assert resolve("FRIDAY!", "2026-09-08").raw == "FRIDAY!"
    first = resolve("Friday", "2026-09-08")  # TC-DUE-122: no clock involved
    for today in ("2020-01-01", "2030-12-31"):
        FixedClock(D(today))
        assert resolve("Friday", "2026-09-08") == first
    assert resolve("Friday", "2026-09-08").date == D("2026-09-11")  # TC-DUE-123
    assert resolve("Friday", "2026-09-15").date == D("2026-09-18")


def test_DUE_1_resolved_date_and_raw_phrase_are_both_kept() -> None:  # TC-DUE-149
    resolved = resolve("Friday", "2026-09-08")
    assert (resolved.date, resolved.raw) == (D("2026-09-11"), "Friday")
    unresolved = resolve("for November", "2026-10-14")
    assert (unresolved.date, unresolved.raw) == (None, "for November")


# --- M. corpus guard --------------------------------------------------------------------------------------

CORPUS_ROWS = {(m, p) for _, m, p, _, corpus in PHRASE_ROWS if corpus}
CORPUS_ROWS |= {(m, p) for i, m, p, _ in WEEKDAY_ROWS if int(i.split("-")[-1]) <= 64}
CORPUS_ROWS |= {(m, p) for i, m, p, _ in NEXT_ROWS if i == "TC-DUE-83"}
# Expected unresolved (TC-DUE-125): the parser hands these to `dates`, which must report them.
EXPECTED_UNRESOLVED = {("2026-09-30", "results due 15 October"), ("", "Friday")}


def corpus_pairs(folder: Path) -> set[tuple[str, str]]:
    """Return every distinct (meeting date, due phrase) the parser finds in ``folder``."""
    pairs: set[tuple[str, str]] = set()
    for path in sorted(folder.glob("*.md")):
        data = path.read_bytes()
        if not data or b"\x00" in data:
            continue
        text = data.decode("utf-8")
        meta = extract_metadata(path.name, text)
        for item in parse_items(text, meta.end_line).items:
            if item.due_phrase:
                pairs.add((meta.date.isoformat() if meta.date else "", item.due_phrase))
    return pairs


def unknown_phrases(folder: Path) -> set[tuple[str, str]]:
    return corpus_pairs(folder) - CORPUS_ROWS - EXPECTED_UNRESOLVED


def test_DUE_corpus_phrases_all_have_table_rows(tmp_path: Path) -> None:
    assert unknown_phrases(NOTES_DIR) == set()  # TC-DUE-124
    for meeting, phrase in EXPECTED_UNRESOLVED:  # TC-DUE-125: they really are unresolved
        found = resolve(phrase, meeting or None)
        assert found.date is None and found.warning is not None
    copy = tmp_path / "notes"
    shutil.copytree(NOTES_DIR, copy)
    (copy / "2026-10-20-new.md").write_text(
        "# Meeting: New\nDate: 2026-10-20\n\n- [ ] Sam to ship it by next Friday-ish\n", encoding="utf-8"
    )
    assert unknown_phrases(copy) == {("2026-10-20", "next Friday-ish")}  # TC-DUE-126
