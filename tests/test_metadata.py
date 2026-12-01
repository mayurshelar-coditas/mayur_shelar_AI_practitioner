"""metadata module: META-1..5. Cases come from src/actiontrack/metadata/test_cases.md."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pytest

from actiontrack.metadata import DateSource, MeetingMetadata, extract_metadata
from conftest import NOTES_DIR

D = date.fromisoformat


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


def codes(meta: MeetingMetadata) -> list[str]:
    return [warning.code for warning in meta.warnings]


# --- A. meeting-date formats ---------------------------------------------------------------

@pytest.mark.parametrize(
    ("text", "expected", "source", "warning_codes"),
    [
        case("TC-META-01", "Date: 2026-09-08", "2026-09-08", DateSource.HEADER, []),
        case("TC-META-02", "Date: 9 September 2026", "2026-09-09", DateSource.HEADER, []),
        case("TC-META-03", "Date: 1 September 2026", "2026-09-01", DateSource.HEADER, []),
        case("TC-META-04", "Date: Monday, 14 September 2026", "2026-09-14", DateSource.HEADER, []),
        case("TC-META-05", "Date: 9 SEPTEMBER 2026", "2026-09-09", DateSource.HEADER, []),
        case("TC-META-06", "Date: 2026-09-08   ", "2026-09-08", DateSource.HEADER, []),
        case("TC-META-07", "---\ndate: 2026-09-16\n---\n", "2026-09-16", DateSource.HEADER, []),
        case("TC-META-08", "---\ndate: 16 September 2026\n---\n", "2026-09-16", DateSource.HEADER, []),
        case("TC-META-11", "Date: 9 Sep 2026", None, DateSource.UNKNOWN, ["date-unknown"]),
        case("TC-META-39", "---\ndate: 2026-09-16\n---\n\nDate: 2026-01-01\n", "2026-09-16",
             DateSource.HEADER, []),
        case("TC-META-41", "Date: 2026-09-08\r\nAttendees: A B, C D\r\n", "2026-09-08",
             DateSource.HEADER, []),
    ],
)
def test_META_1_date_formats(
    text: str, expected: str | None, source: DateSource, warning_codes: list[str]
) -> None:
    meta = extract_metadata("x.md", text)
    assert meta.date == (D(expected) if expected else None)
    assert meta.date_source is source
    assert codes(meta) == warning_codes
    assert "\r" not in repr(meta.attendees) + (meta.title or "")


def test_META_1_crlf_leaves_no_carriage_return() -> None:  # TC-META-41
    meta = extract_metadata("x.md", "Date: 2026-09-08\r\nAttendees: A B, C D\r\n")
    assert meta.attendees == ("A B", "C D")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        case("TC-META-09", "Date: Tuesday, 14 September 2026", "2026-09-14"),
        case("TC-META-10", "Date: Monday, 15 September 2026", "2026-09-15"),
    ],
)
def test_META_1_weekday_mismatch_warns_and_trusts_date(text: str, expected: str) -> None:
    meta = extract_metadata("a-note.md", text)
    assert meta.date == D(expected) and meta.date_source is DateSource.HEADER
    assert codes(meta) == ["weekday-mismatch"]
    message = meta.warnings[0].message
    assert "a-note.md" in message and expected in message
    assert text.split(",")[0].split(": ")[1] in message


# --- B/C. unparseable dates and the filename fallback --------------------------------------

@pytest.mark.parametrize(
    ("text", "filename", "expected"),
    [
        case("TC-META-12", "Date: 2026-02-30", "2026-09-10-x.md", "2026-09-10"),
        case("TC-META-14", "Date:", "2026-09-05-x.md", "2026-09-05"),
        case("TC-META-16", "Date: sometime last week", "2026-10-03-sales-pipeline.md", "2026-10-03"),
        case("TC-META-18", "# Meeting: no date line", "2026-09-05-x.md", "2026-09-05"),
        case("TC-META-21", "Date: sometime", "2026-09-10.md", "2026-09-10"),
        case("TC-META-21", "Date: sometime", "2026-09-10_x.md", "2026-09-10"),
    ],
)
def test_META_2_filename_fallback_warns(text: str, filename: str, expected: str) -> None:
    meta = extract_metadata(filename, text)
    assert meta.date == D(expected) and meta.date_source is DateSource.FILENAME
    assert codes(meta) == ["date-fallback-filename"]
    assert filename in meta.warnings[0].message


def test_META_2_filename_fallback_names_the_bad_text() -> None:  # TC-META-16
    meta = extract_metadata("2026-10-03-sales-pipeline.md", "Date: sometime last week")
    assert "sometime last week" in meta.warnings[0].message


def test_META_2_header_wins_over_filename() -> None:  # TC-META-20
    meta = extract_metadata("2026-09-01-x.md", "Date: 2026-09-08")
    assert meta.date == D("2026-09-08") and meta.warnings == ()


@pytest.mark.parametrize(
    ("text", "filename"),
    [
        case("TC-META-13", "Date: 2026-13-45", "x.md"),
        case("TC-META-15", "Date: 31 February 2026", "x.md"),
        case("TC-META-17", "Date: sometime last week", "notes.md"),
        case("TC-META-19", "Date: sometime", "x-2026-09-10.md"),
    ],
)
def test_META_2_unknown_when_no_filename_date(text: str, filename: str) -> None:
    meta = extract_metadata(filename, text)
    assert meta.date is None and meta.date_source is DateSource.UNKNOWN
    assert codes(meta) == ["date-unknown"]
    assert filename in meta.warnings[0].message


# --- D. attendees ---------------------------------------------------------------------------

FIVE = ("Priya Nair", "Rahul Mehta", "Anita Desai", "Sam Okafor", "Meera Iyer")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        case("TC-META-22", "Attendees: Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer", FIVE),
        case("TC-META-23", "---\nattendees: [Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer]\n---\n", FIVE),
        case("TC-META-24", "Attendees:  Anita Desai ,  Lena Fischer ,", ("Anita Desai", "Lena Fischer")),
        case("TC-META-29", "Attendees: Anita Desai, Anita Desai", ("Anita Desai", "Anita Desai")),
    ],
)
def test_META_3_header_and_front_matter_attendees_match(text: str, expected: tuple[str, ...]) -> None:
    assert extract_metadata("x.md", text).attendees == expected


@pytest.mark.parametrize(
    "text",
    [
        case("TC-META-25", "# Meeting: X\nDate: 2026-09-08\n"),
        case("TC-META-26", "Attendees:\n"),
        case("TC-META-27", "---\nattendees: []\n---\n"),
        case("TC-META-28", "---\ntitle: T\n---\n"),
    ],
)
def test_META_3_missing_attendees_is_empty(text: str) -> None:
    assert extract_metadata("x.md", text).attendees == ()


# --- E/F. title, shapes, end line, robustness ------------------------------------------------

@pytest.mark.parametrize(
    ("text", "expected", "end_line"),
    [
        case("TC-META-30", "# Meeting: Quote portal kickoff", "Quote portal kickoff", 1),
        case("TC-META-31", "---\ntitle: Team standup\n---\n", "Team standup", 3),
        case("TC-META-32", "# Meeting: Incident review: billing double-charge",
             "Incident review: billing double-charge", 1),
        case("TC-META-33", "Date: 2026-09-08", None, 1),
        case("TC-META-34", "---\ntitle: T\ndate: 2026-09-16\nattendees: [A B]\n---\n", "T", 5),
        case("TC-META-35", "# Meeting: X\nDate: 2026-09-08\nAttendees: A B\n\n- [ ] Sam to x", "X", 3),
    ],
)
def test_META_4_title_both_shapes(text: str, expected: str | None, end_line: int) -> None:
    meta = extract_metadata("x.md", text)
    assert meta.title == expected
    assert meta.end_line == end_line
    assert [w for w in codes(meta) if w != "date-unknown"] == []


@pytest.mark.parametrize(
    "text",
    [
        case("TC-META-36", "- [ ] Sam to chase the vendor\n"),
        case("TC-META-37", "a\nb\nc\nd\ne\nf\n---\ndate: 2026-09-08\n---\n"),
        case("TC-META-38", "---\ndate: 2026-09-08\n- [ ] Sam to x\n"),
    ],
)
def test_META_5_untitled_note(text: str) -> None:
    meta = extract_metadata("x.md", text)
    assert meta.end_line == 0 and meta.date is None and meta.attendees == ()


@pytest.mark.parametrize(
    "text",
    [case("TC-META-40", ""), case("TC-META-40", "\n\n\n"), case("TC-META-40", "---"),
     case("TC-META-40", "x" * 10_000), case("TC-META-40", "a\x00b\nDate: \x00")],
    ids=["TC-META-40:empty", "TC-META-40:newlines", "TC-META-40:dashes", "TC-META-40:long-line",
         "TC-META-40:nul-byte"],
)
def test_META_5_untitled_note_never_raises(text: str) -> None:
    meta = extract_metadata("2026-09-05-x.md", text)
    assert meta.date in (None, D("2026-09-05"))


# --- G. golden corpus ---------------------------------------------------------------------

def readable_notes() -> dict[str, str]:
    notes: dict[str, str] = {}
    for path in sorted(NOTES_DIR.glob("*.md")):
        data = path.read_bytes()
        if data and b"\x00" not in data:
            notes[path.name] = data.decode("utf-8")
    return notes


def test_META_golden_corpus_rows() -> None:
    notes = readable_notes()
    assert len(notes) == 33  # TC-META-51: 35 .md files minus the empty and the binary one
    metas = {name: extract_metadata(name, text) for name, text in notes.items()}

    kickoff = metas["2026-09-01-quote-portal-kickoff.md"]  # TC-META-42
    assert (kickoff.date, kickoff.date_source) == (D("2026-09-01"), DateSource.HEADER)
    assert kickoff.title == "Quote portal kickoff" and kickoff.end_line == 3
    assert kickoff.attendees == ("Priya Nair", "Rahul Mehta", "Anita Desai", "Sam Okafor")

    qa = metas["2026-09-09-qa-standup.md"]  # TC-META-43
    assert qa.date == D("2026-09-09") and qa.title == "QA and billing standup"
    assert qa.attendees == ("Rahul Verma", "Priya Shah", "Karan Joshi")

    design = metas["2026-09-14-onboarding-flow-design.md"]  # TC-META-44
    assert design.date == D("2026-09-14") and design.warnings == ()

    standup = metas["2026-09-16-standup.md"]  # TC-META-45
    assert (standup.date, standup.title, standup.end_line) == (D("2026-09-16"), "Team standup", 5)
    assert standup.attendees == ("Anita Desai", "Lena Fischer", "Meera Iyer")

    standup30 = metas["2026-09-30-standup.md"]  # TC-META-46
    assert standup30.date == D("2026-09-30")
    assert standup30.attendees == ("Priya Nair", "Sam Okafor", "Karan Joshi")

    no_attendees = metas["2026-09-23-standup.md"]  # TC-META-47
    assert (no_attendees.date, no_attendees.attendees, no_attendees.end_line) == (D("2026-09-23"), (), 2)

    sales = metas["2026-10-03-sales-pipeline.md"]  # TC-META-48
    assert (sales.date, sales.date_source) == (D("2026-10-03"), DateSource.FILENAME)
    assert codes(sales) == ["date-fallback-filename"]
    assert sales.attendees == ("Meera Iyer", "Lena Fischer")

    untitled = metas["untitled.md"]  # TC-META-49
    assert (untitled.date, untitled.date_source, untitled.attendees) == (None, DateSource.UNKNOWN, ())
    assert untitled.title is None and untitled.end_line == 0 and codes(untitled) == ["date-unknown"]

    for name, meta in metas.items():  # TC-META-50
        if name in {"2026-10-03-sales-pipeline.md", "untitled.md"}:
            continue
        leading = re.match(r"\d{4}-\d{2}-\d{2}", name)
        assert leading is not None and meta.date == D(leading.group(0)), name
        assert meta.date_source is DateSource.HEADER and meta.warnings == (), name
