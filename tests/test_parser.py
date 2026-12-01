"""parser module: PARSE-1..6. Cases come from src/actiontrack/parser/test_cases.md."""

from __future__ import annotations

from pathlib import Path

import pytest

from actiontrack.parser import ItemKind, RawItem, parse_items
from conftest import NOTES_DIR

SKIPPED = {"2026-09-09-notes-final-v2.md", "scratch.md"}


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


def items(text: str, end_line: int = 0) -> list[RawItem]:
    return list(parse_items(text, end_line).items)


def fields(item: RawItem) -> tuple[str | None, str, str | None]:
    return (item.owner_phrase, item.task, item.due_phrase)


# --- A. markers and state -----------------------------------------------------------------

def test_PARSE_1_marker_variants() -> None:
    one = items("- [ ] Sam to share the VPN guide")  # TC-PARSE-01
    assert len(one) == 1 and one[0].kind is ItemKind.CHECKBOX and one[0].checked is False
    assert one[0].line == 1 and fields(one[0]) == ("Sam", "share the VPN guide", None)
    assert len(items("* [ ] Sam to cut cloud costs")) == 1  # TC-PARSE-04
    assert len(items("+ [ ] Meera to share the forecast")) == 1  # TC-PARSE-05
    for line in ["[ ] Sam to x", "1. [ ] Sam to x", "- [] Sam to x", "- [y] Sam to x",
                 "- [-] Sam to x", "-[ ] Sam to x"]:  # TC-PARSE-07
        assert items(line) == [], line
    twice = items("a\nb\n- [ ] Sam to x\nc\nd\ne\n- [ ] Sam to x")  # TC-PARSE-12
    assert [item.line for item in twice] == [3, 7]
    crlf = items("- [ ] Sam to share the VPN guide\r\n")[0]  # TC-PARSE-13
    assert fields(crlf) == ("Sam", "share the VPN guide", None)
    assert "\r" not in crlf.raw_line and "\r" not in crlf.task
    for blank in ["", "\n\n  \n", "just prose\nmore prose"]:  # TC-PARSE-71
        result = parse_items(blank)
        assert result.items == () and result.warnings == ()
    long_task = "x" * 20_000  # TC-PARSE-73
    long_item = items(f"- [ ] Sam to {long_task}")[0]
    assert long_item.task == long_task
    assert items("\n" * 50 + "- [ ] Sam to x")[0].line == 51  # TC-PARSE-74


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        case("TC-PARSE-02", "- [x] Rahul to set up the staging environment", [True]),
        case("TC-PARSE-03", "- [X] Karan to approve the Q4 cloud spend", [True]),
        case("TC-PARSE-06", "* [x] Sam to cut costs\n+ [X] Meera to share it", [True, True]),
        case("TC-PARSE-14", "- [x] Sam to x\n- [ ] Sam to y", [True, False]),
    ],
)
def test_PARSE_6_checked_state(text: str, expected: list[bool]) -> None:
    assert [item.checked for item in items(text)] == expected
    assert not any(hasattr(item, "done_at") or hasattr(item, "date") for item in items(text))


def test_PARSE_1_any_heading_any_depth() -> None:
    assert len(items("## Afternoon: people and process\n- [ ] Priya to own the hiring plan")) == 1  # 10
    assert len(items("- [ ] Priya to own the hiring plan")) == 1  # TC-PARSE-11
    assert items("---\ntags:\n- [ ] x\n---\n", end_line=4) == []  # TC-PARSE-72


def test_PARSE_1_nested_items_are_separate() -> None:
    for indent in ["  ", "    ", "\t"]:  # TC-PARSE-08
        assert len(items(f"{indent}- [ ] Sam to x")) == 1
    nested = items("- [ ] Meera to finalise targets by Oct 3rd\n  - [ ] Karan to validate targets by Oct 5th")
    assert [item.line for item in nested] == [1, 2]  # TC-PARSE-09
    assert nested[0].task == "finalise targets" and nested[1].due_phrase == "Oct 5th"


# --- B. exclusion zones --------------------------------------------------------------------

ZONE_CASES = [
    case("TC-PARSE-15", "> - [ ] Karan to refund affected customers by Friday", []),
    case("TC-PARSE-16", ">> - [ ] Sam to x\n>- [ ] Sam to x", []),
    case("TC-PARSE-17", "```\n- [ ] Owner to remediate finding by <date>\n```", []),
    case("TC-PARSE-18", "~~~\n- [ ] Sam to x\n~~~", []),
    case("TC-PARSE-19", "```md\n- [ ] Sam to x\n```", []),
    case("TC-PARSE-20", "```\n~~~\n- [ ] Sam to x\n~~~\n- [ ] Sam to y\n```", []),
    case("TC-PARSE-21", "```\nx\n```\n- [ ] Sam to share", [4]),
    case("TC-PARSE-22", "`- [ ] Sam to buy tokens`", []),
    case("TC-PARSE-23", "Use `- [ ] Sam to x` as the template", []),
    case("TC-PARSE-24", "- [ ] Sam to write docs, e.g. `- [ ] example`", [1]),
    case("TC-PARSE-25", "<!-- - [ ] Sam to buy hardware tokens for everyone by Friday  "
                        "(cut from the agenda, not agreed) -->", []),
    case("TC-PARSE-26", "<!--\n- [ ] Sam to hide this\n-->", []),
    case("TC-PARSE-27", "<!-- c -->\n- [ ] Sam to share", [2]),
    case("TC-PARSE-28", "note <!-- start\n- [ ] Sam to hide\nend -->", []),
    case("TC-PARSE-32", "```\n| Owner | Action | Due |\n|--|--|--|\n| A | B | C |\nACTION: Sam to x\n```", []),
    case("TC-PARSE-32", "> ACTION: Sam to x", []),
    case("TC-PARSE-32", "<!--\nACTION: Sam to x\n-->", []),
]


@pytest.mark.parametrize(("text", "lines"), ZONE_CASES)
def test_PARSE_2_blockquote_fence_inline_code_html_comment(text: str, lines: list[int]) -> None:
    assert [item.line for item in items(text)] == lines


@pytest.mark.parametrize(
    ("text", "code", "opener", "kept"),
    [
        case("TC-PARSE-29", "```\n- [ ] Sam to x", "unclosed-fence", 1, []),
        case("TC-PARSE-30", "<!--\n- [ ] Sam to x", "unclosed-comment", 1, []),
        case("TC-PARSE-31", "- [ ] Sam to first\n```\n- [ ] Sam to x", "unclosed-fence", 2, [1]),
    ],
)
def test_PARSE_2_unclosed_zone_warns(
    text: str, code: str, opener: int, kept: list[int]
) -> None:
    result = parse_items(text)
    assert [item.line for item in result.items] == kept
    assert [w.code for w in result.warnings] == [code]
    assert result.warnings[0].line == opener and str(opener) in result.warnings[0].message


# --- C. table rows and ACTION lines -----------------------------------------------------------

TABLE = "| Owner | Action | Due |\n|-------|--------|-----|\n| Anita | Refresh the brand kit | 2026-10-09 |"


def test_PARSE_4_table_row() -> None:
    row = items(TABLE)  # TC-PARSE-33
    assert len(row) == 1 and row[0].kind is ItemKind.TABLE and row[0].checked is False
    assert row[0].line == 3 and fields(row[0]) == ("Anita", "Refresh the brand kit", "2026-10-09")
    two = items(TABLE + "\n| Sam | Write docs | 2026-10-10 |")  # TC-PARSE-34
    assert [item.line for item in two] == [3, 4]
    spaced = items("| Owner | Action | Due |\n|--|--|--|\n|  Anita  |  Refresh the brand kit  |  2026-10-09  |")
    assert fields(spaced[0]) == ("Anita", "Refresh the brand kit", "2026-10-09")  # TC-PARSE-35
    empty_due = items("| Owner | Action | Due |\n|--|--|--|\n| Anita | Refresh it |  |")
    assert empty_due[0].due_phrase is None  # TC-PARSE-36
    assert items("| Name | Task |\n|--|--|\n| Anita | x |") == []  # TC-PARSE-37
    phrase = items("| Owner | Action | Due |\n|--|--|--|\n| Anita | x | by Friday |")
    assert phrase[0].due_phrase == "by Friday"  # TC-PARSE-38: passed through unchanged
    assert all(item.checked is False for item in items(TABLE))  # TC-PARSE-43


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        case("TC-PARSE-39", "ACTION: Karan to circulate the offsite summary",
             ("Karan", "circulate the offsite summary", None)),
        case("TC-PARSE-40", "ACTION: Karan to circulate the offsite summary tomorrow",
             ("Karan", "circulate the offsite summary", "tomorrow")),
        case("TC-PARSE-41", "ACTION: update the docs", (None, "update the docs", None)),
    ],
)
def test_PARSE_4_action_line(text: str, expected: tuple[str | None, str, str | None]) -> None:
    found = items(text)
    assert len(found) == 1 and found[0].kind is ItemKind.ACTION and found[0].checked is False
    assert found[0].line == 1 and fields(found[0]) == expected


def test_PARSE_4_action_line_is_case_sensitive_and_may_be_indented() -> None:  # TC-PARSE-42
    assert items("action: Karan to x") == []
    assert len(items("   ACTION: Karan to x")) == 1


# --- D/E. splitting -----------------------------------------------------------------------------

SPLIT_ROWS = [
    case("TC-PARSE-44", "Priya to send the revised quote to Acme by Friday",
         ("Priya", "send the revised quote to Acme", "Friday")),
    case("TC-PARSE-45", "Priya N. to send revised quote to Acme — by Friday",
         ("Priya N.", "send revised quote to Acme", "Friday")),
    case("TC-PARSE-46", "Rahul to set up the staging environment by 2026-09-08",
         ("Rahul", "set up the staging environment", "2026-09-08")),
    case("TC-PARSE-47", "Sam to confirm cloud budget with finance",
         ("Sam", "confirm cloud budget with finance", None)),
    case("TC-PARSE-48", "Karan to freeze invoice edits from 9 Oct",
         ("Karan", "freeze invoice edits", "9 Oct")),
    case("TC-PARSE-49", "Meera to demo the portal to Acme on 2026-10-14",
         ("Meera", "demo the portal to Acme", "2026-10-14")),
    case("TC-PARSE-50", "Anita to finalise the welcome-email copy by Wed 16 Sep",
         ("Anita", "finalise the welcome-email copy", "Wed 16 Sep")),
    case("TC-PARSE-51", "Sam to propose the on-call rotation by mid-October",
         ("Sam", "propose the on-call rotation", "mid-October")),
    case("TC-PARSE-52", "Lena to collect 5 customer quotes for the landing page by end of month",
         ("Lena", "collect 5 customer quotes for the landing page", "end of month")),
    case("TC-PARSE-53", "Karan to book rooms, snacks and a projector by Friday",
         ("Karan", "book rooms, snacks and a projector", "Friday")),
    case("TC-PARSE-54", "Lena (with Priya) to collect user feedback on the prototype by 2026-09-25",
         ("Lena (with Priya)", "collect user feedback on the prototype", "2026-09-25")),
    case("TC-PARSE-55", "Anita & Rahul to agree on the component API by Wednesday",
         ("Anita & Rahul", "agree on the component API", "Wednesday")),
    case("TC-PARSE-56", "Everyone to review the prototype before the next review",
         ("Everyone", "review the prototype before the next review", None)),
    case("TC-PARSE-57", "Someone to update the CRM notes", ("Someone", "update the CRM notes", None)),
    case("TC-PARSE-58", "Sam to share the VPN guide   ", ("Sam", "share the VPN guide", None)),
    case("TC-PARSE-59", "Karan to refund affected customers", ("Karan", "refund affected customers", None)),
    case("TC-PARSE-60", "Meera to ask Acme for their procurement contact",
         ("Meera", "ask Acme for their procurement contact", None)),
    case("TC-PARSE-61", "Lena to pull Acme's usage report for the last 6 months by tomorrow",
         ("Lena", "pull Acme's usage report for the last 6 months", "tomorrow")),
    case("TC-PARSE-63", "Sam to schedule cutover for Saturday 10 Oct",
         ("Sam", "schedule cutover for Saturday 10 Oct", None)),
    case("TC-PARSE-64", "Lena to schedule the quarterly business review for November",
         ("Lena", "schedule the quarterly business review for November", None)),
    case("TC-PARSE-65", "@anita: audit colour contrast on the dashboard by Mon",
         ("@anita", "audit colour contrast on the dashboard", "Mon")),
    case("TC-PARSE-66", "Lena to run the customer survey, results due 15 October",
         ("Lena", "run the customer survey", "results due 15 October")),
    case("TC-PARSE-67", "Sam to cut cloud costs by 10% — proposal by 2026-10-09",
         ("Sam", "cut cloud costs by 10% — proposal", "2026-10-09")),
    # The corpus line that a naive "on" separator would break (design D-7).
    case("TC-PARSE-85", "Meera to follow up on the demo", ("Meera", "follow up on the demo", None)),
]


@pytest.mark.parametrize(("text", "expected"), SPLIT_ROWS)
def test_PARSE_5_split_table(text: str, expected: tuple[str | None, str, str | None]) -> None:
    found = items(f"- [ ] {text}")
    assert len(found) == 1 and fields(found[0]) == expected
    assert found[0].raw_line == f"- [ ] {text}"  # TC-PARSE-62


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        case("TC-PARSE-68", "Book the venue", (None, "Book the venue", None)),
        case("TC-PARSE-69", "Update the wireframes to match the new brand",
             ("Update the wireframes", "match the new brand", None)),
        case("TC-PARSE-70", "***", (None, "***", None)),
    ],
)
def test_PARSE_3_free_form_line_kept_unowned(text: str, expected: tuple[str | None, str, str | None]) -> None:
    found = items(f"- [ ] {text}")
    assert len(found) == 1 and fields(found[0]) == expected
    assert found[0].body == text  # the whole wording stays available when `owners` rejects the owner


# --- G. golden corpus ----------------------------------------------------------------------------

def corpus_items(name: str) -> list[RawItem]:
    from actiontrack.metadata import extract_metadata

    text = (NOTES_DIR / name).read_text(encoding="utf-8")
    return items(text, extract_metadata(name, text).end_line)


EXPECTED_COUNTS = {
    "2026-09-02-standup.md": 2, "2026-09-03-billing-migration-sync.md": 4,
    "2026-09-08-quote-portal-weekly.md": 4, "2026-09-09-qa-standup.md": 2,
    "2026-09-10-acme-renewal-prep.md": 4, "2026-09-14-onboarding-flow-design.md": 4,
    "2026-09-15-quote-portal-weekly.md": 4, "2026-09-16-standup.md": 2,
    "2026-09-17-billing-migration-sync.md": 4, "2026-09-18-design-review.md": 5,
    "2026-09-22-quote-portal-weekly.md": 4, "2026-09-23-standup.md": 2,
    "2026-09-24-onboarding-flow-design.md": 4, "2026-09-25-qa-sync.md": 2,
    "2026-09-28-acme-renewal-checkin.md": 4, "2026-09-29-billing-cutover-planning.md": 4,
    "2026-09-30-standup.md": 2, "2026-10-01-quote-portal-weekly.md": 4,
    "2026-10-03-sales-pipeline.md": 2, "2026-10-05-onboarding-retro.md": 4,
    "2026-10-06-quote-portal-weekly.md": 4, "2026-10-07-standup.md": 2,
    "2026-10-08-billing-go-no-go.md": 4, "2026-10-10-sales-weekly.md": 3,
    "2026-10-12-billing-post-cutover.md": 4, "2026-10-13-quote-portal-weekly.md": 4,
    "2026-10-14-acme-renewal-wrapup.md": 4, "untitled.md": 2,
}


def test_PARSE_golden_corpus_rows() -> None:
    kickoff = corpus_items("2026-09-01-quote-portal-kickoff.md")  # TC-PARSE-75
    assert [i.line for i in kickoff] == [9, 10, 11, 12] and not any(i.checked for i in kickoff)
    assert [i.owner_phrase for i in kickoff] == ["Priya", "Rahul", "Anita", "Sam"]

    finance = corpus_items("2026-10-02-finance-sync.md")  # TC-PARSE-76
    assert [(i.owner_phrase, i.checked) for i in finance] == [
        ("Karan", True), ("Sam", False), ("Meera", False), ("Karan", False)]

    offsite = corpus_items("2026-09-30-q4-offsite.md")  # TC-PARSE-77
    assert len(offsite) == 9
    assert sum(i.kind is ItemKind.CHECKBOX for i in offsite) == 7
    table = [i for i in offsite if i.kind is ItemKind.TABLE]
    assert [fields(i) for i in table] == [("Anita", "Refresh the brand kit", "2026-10-09")]
    action = [i for i in offsite if i.kind is ItemKind.ACTION]
    assert [i.owner_phrase for i in action] == ["Karan"]

    incident = corpus_items("2026-09-21-incident-review.md")  # TC-PARSE-78
    assert [i.line for i in incident] == [14, 15, 16, 17]
    assert [i.owner_phrase for i in incident] == ["Sam", "Rahul", "Priya", "Karan"]
    assert sum("refund affected customers" in i.task for i in incident) == 1 and incident[3].line == 17

    security = corpus_items("2026-10-09-security-review.md")  # TC-PARSE-79, TC-PARSE-80
    assert len(security) == 4
    assert not any("remediate finding" in i.raw_line or "hardware tokens" in i.raw_line for i in security)
    revoke = [i for i in security if "revoke access" in i.task]
    assert len(revoke) == 1 and revoke[0].checked is True

    for name, count in EXPECTED_COUNTS.items():  # TC-PARSE-81
        assert len(corpus_items(name)) == count, name

    design = corpus_items("2026-09-18-design-review.md")  # TC-PARSE-83: never dropped
    assert any(i.raw_line.startswith("- [ ] @anita:") for i in design)

    billing = corpus_items("2026-09-17-billing-migration-sync.md")  # TC-PARSE-84
    assert [i.checked for i in billing] == [False, False, True, False]
    assert "export last quarter invoices" in billing[2].task

    total = 0  # TC-PARSE-82
    for path in sorted(NOTES_DIR.glob("*.md")):
        if path.name not in SKIPPED:
            total += len(corpus_items(path.name))
    assert total == 119
