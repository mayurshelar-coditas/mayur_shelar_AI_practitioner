"""dedup module: DUP-1..5, DUE-6, OWN-9. Cases come from src/actiontrack/dedup/test_cases.md."""

from __future__ import annotations

import random
from datetime import date

import pytest

from actiontrack.dedup import (
    MergedItem,
    Occurrence,
    OwnerRef,
    Source,
    identity_key,
    merge,
    normalise_task,
)
from pipeline_support import corpus_occurrences

D = date.fromisoformat


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


def occ(owner: OwnerRef, task: str, *, due: str | None = None, checked: bool = False,
        file: str = "a.md", line: int = 1, meeting: str | None = "2026-09-01",
        raw: str | None = None, group_ref: str | None = None) -> Occurrence:
    return Occurrence(owner, task, D(due) if due else None, raw, checked,
                      Source(file, line, D(meeting) if meeting else None, None), group_ref)


PN, PS = OwnerRef.person("Priya Nair"), OwnerRef.person("Priya Shah")
RM, RV = OwnerRef.person("Rahul Mehta"), OwnerRef.person("Rahul Verma")


def items_of(*occurrences: Occurrence) -> list[MergedItem]:
    return list(merge(occurrences).items)


# --- A. normalisation ----------------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("task", "due", "expected"),
    [
        case("TC-DUP-01", "send the revised quote to Acme", "Friday", "send revised quote to acme"),
        case("TC-DUP-02", "send revised quote to Acme", None, "send revised quote to acme"),
        case("TC-DUP-03", "Send, the REVISED quote to Acme!", None, "send revised quote to acme"),
        case("TC-DUP-04", "estimate the SSO work", None, "estimate sso work"),
        case("TC-DUP-05", "finalise the welcome-email copy", None, "finalise welcomeemail copy"),
        case("TC-DUP-06", "book the renewal call with Acme's CTO", None, "book renewal call with acmes cto"),
        case("TC-DUP-07", "collect 5 customer quotes for the landing page", None,
             "collect 5 customer quotes for landing page"),
        case("TC-DUP-08", "review another theme for data", None, "review another theme for data"),
        case("TC-DUP-09", "  freeze   invoice\tedits  ", None, "freeze invoice edits"),
        case("TC-DUP-10", "send revised quote to Acme by Friday", "Friday", "send revised quote to acme"),
        case("TC-DUP-11", "send revised quote to Acme — by Friday", "Friday", "send revised quote to acme"),
        case("TC-DUP-13", "", None, ""),
        case("TC-DUP-13", "the a an", None, ""),
    ],
)
def test_DUP_1_normalisation_table(task: str, due: str | None, expected: str) -> None:
    assert normalise_task(task, due) == expected


def test_DUP_1_example_pair_is_one_item() -> None:
    a = occ(PN, "send revised quote to Acme by Friday", raw="Friday", file="a.md")  # TC-DUP-12
    b = occ(PN, "send revised quote to Acme — by Friday", raw="Friday", file="b.md", meeting="2026-09-08")
    assert len(items_of(a, b)) == 1
    assert identity_key(PN, a.task, "Friday") == identity_key(PN, b.task, "Friday")
    same = items_of(occ(PN, "send revised quote to Acme"),  # TC-DUP-14
                    occ(PN, "send revised quote to Acme", file="b.md", meeting="2026-09-08"))
    assert len(same) == 1 and len(same[0].sources) == 2
    amb = OwnerRef.ambiguous("Priya Nair", "Priya Shah")  # TC-DUP-17
    assert len(items_of(occ(amb, "sign off the cutover checklist"),
                        occ(amb, "sign off the cutover checklist", file="b.md", meeting="2026-09-08"))) == 1
    assert len(items_of(occ(OwnerRef.unassigned(), "update the CRM notes"),  # TC-DUP-20
                        occ(OwnerRef.unassigned(), "update the CRM notes", file="b.md"))) == 1
    everyone = OwnerRef.group("Everyone")  # TC-DUP-21
    assert len(items_of(occ(everyone, "review the prototype"),
                        occ(everyone, "review the prototype", file="b.md"))) == 1
    fan = items_of(  # TC-DUP-28, TC-DUP-29
        occ(OwnerRef.person("Anita Desai"), "agree on the component API", group_ref="g1", line=12),
        occ(RM, "agree on the component API", group_ref="g1", line=12),
        occ(RM, "agree on the component API", file="b.md", meeting="2026-09-08"),
    )
    assert len(fan) == 2 and {i.group_ref for i in fan} == {"g1"}
    anita = next(i for i in fan if i.owner.name == "Anita Desai")
    rahul = next(i for i in fan if i.owner.name == "Rahul Mehta")
    assert len(anita.sources) == 1 and len(rahul.sources) == 2


# --- B. who is the same item ------------------------------------------------------------------------------

def test_DUP_4_same_first_name_different_people_not_merged() -> None:
    assert len(items_of(occ(PN, "write the test plan"), occ(PS, "write the test plan"))) == 2  # TC-DUP-15
    assert len(items_of(occ(RM, "write the test plan"), occ(RV, "write the test plan"))) == 2  # TC-DUP-16
    a1 = OwnerRef.ambiguous("Priya Nair", "Priya Shah")
    a2 = OwnerRef.ambiguous("Rahul Mehta", "Rahul Verma")
    assert len(items_of(occ(a1, "x"), occ(a2, "x"))) == 2  # TC-DUP-18
    assert len(items_of(occ(OwnerRef.group("Everyone"), "x"), occ(OwnerRef.group("Team"), "x"))) == 2  # 22


def test_OWN_9_ambiguous_never_merges_with_resolved() -> None:  # TC-DUP-19
    amb = OwnerRef.ambiguous("Priya Nair", "Priya Shah")
    found = items_of(occ(amb, "send the slides"), occ(PN, "send the slides", file="b.md"))
    assert len(found) == 2 and {i.owner.kind for i in found} == {"ambiguous", "person"}


@pytest.mark.parametrize(
    ("owner", "first", "second"),
    [
        case("TC-DUP-23", OwnerRef.person("Anita Desai"), "share first wireframes", "share updated wireframes"),
        case("TC-DUP-24", RV, "estimate SSO work", "start SSO spike"),
        case("TC-DUP-25", OwnerRef.person("Lena Fischer"), "collect 5 customer quotes for the landing page",
             "publish the customer quotes"),
        case("TC-DUP-27", PN, "send quote", "send the quote now"),
    ],
)
def test_DUP_5_similar_tasks_not_merged(owner: OwnerRef, first: str, second: str) -> None:
    assert len(items_of(occ(owner, first), occ(owner, second, file="b.md"))) == 2


def test_DUP_5_similar_tasks_by_different_people_not_merged() -> None:  # TC-DUP-26
    found = items_of(occ(OwnerRef.person("Anita Desai"), "finalise the welcome-email copy"),
                     occ(PS, "review the welcome email for accessibility", file="b.md"))
    assert len(found) == 2


# --- C. merged status ----------------------------------------------------------------------------------------

def codes_of(boxes: str) -> list[str]:
    occurrences = [
        occ(PN, "task", checked=(c == "x"), file=f"{n}.md", meeting=f"2026-09-0{n + 1}")
        for n, c in enumerate(boxes)
    ]
    return [w.code for w in merge(occurrences).warnings]


@pytest.mark.parametrize(
    ("boxes", "done"),
    [case("TC-DUP-30", " x", True), case("TC-DUP-31", "xx", True), case("TC-DUP-32", "  ", False),
     case("TC-DUP-33", "x", True)],
)
def test_DUP_3_latest_checked_is_done(boxes: str, done: bool) -> None:
    item = items_of(*[occ(PN, "task", checked=(c == "x"), file=f"{n}.md", meeting=f"2026-09-0{n + 1}")
                      for n, c in enumerate(boxes)])[0]
    assert item.done is done and codes_of(boxes) == []


def test_DUP_3_same_meeting_date_order_follows_the_file_name() -> None:  # TC-DUP-37
    first = merge([occ(PN, "t", checked=True, file="a.md"), occ(PN, "t", file="b.md")])
    assert first.items[0].done and [w.code for w in first.warnings] == ["reopened-looking"]
    second = merge([occ(PN, "t", file="a.md"), occ(PN, "t", checked=True, file="b.md")])
    assert second.items[0].done and second.warnings == ()


@pytest.mark.parametrize("boxes", [case("TC-DUP-34", "x "), case("TC-DUP-35", " x "), case("TC-DUP-36", "x x")])
def test_DUP_3_earlier_checked_later_open_stays_done_and_warns(boxes: str) -> None:
    occurrences = [occ(PN, "send the slides", checked=(c == "x"), file=f"{n}.md", meeting=f"2026-09-0{n + 1}")
                   for n, c in enumerate(boxes)]
    result = merge(occurrences)
    assert result.items[0].done is True
    assert [w.code for w in result.warnings] == ["reopened-looking"]
    message = result.warnings[0].message
    assert "send the slides" in message
    first_checked = boxes.index("x")
    first_open_after = boxes.index(" ", first_checked)
    assert f"{first_checked}.md" in message and f"{first_open_after}.md" in message


# --- D. due date, history and sources ----------------------------------------------------------------------------

def due_item(rows: list[tuple[str, str | None]]) -> MergedItem:
    return items_of(*[occ(PN, "task", due=due, meeting=meeting, file=f"{meeting}.md") for meeting, due in rows])[0]


def test_DUE_6_latest_due_wins_history_kept() -> None:
    one = due_item([("2026-09-01", "2026-09-04"), ("2026-09-08", "2026-09-11")])  # TC-DUP-39
    assert one.due == D("2026-09-11") and one.due_history == (D("2026-09-04"),)
    flipped = merge([occ(PN, "task", due="2026-09-11", meeting="2026-09-08", file="b.md"),
                     occ(PN, "task", due="2026-09-04", meeting="2026-09-01", file="a.md")]).items[0]
    assert (flipped.due, flipped.due_history) == (one.due, one.due_history)  # TC-DUP-40
    earlier = due_item([("2026-09-01", "2026-09-20"), ("2026-09-08", "2026-09-12")])  # TC-DUP-41
    assert earlier.due == D("2026-09-12") and earlier.due_history == (D("2026-09-20"),)
    three = due_item([("2026-09-01", "2026-09-04"), ("2026-09-08", "2026-09-11"), ("2026-09-15", "2026-09-18")])
    assert three.due == D("2026-09-18") and three.due_history == (D("2026-09-04"), D("2026-09-11"))  # 42
    kept = due_item([("2026-09-01", "2026-09-04"), ("2026-09-08", None)])  # TC-DUP-43 (D-DUP-1)
    assert kept.due == D("2026-09-04") and kept.due_history == ()
    same = due_item([("2026-09-01", "2026-10-09"), ("2026-09-08", "2026-10-09")])  # TC-DUP-44
    assert same.due == D("2026-10-09") and same.due_history == ()
    none = due_item([("2026-09-01", None), ("2026-09-08", None)])  # TC-DUP-45
    assert none.due is None and none.due_history == ()


def test_DUP_2_all_sources_kept() -> None:
    three = items_of(occ(PN, "t", file="a.md", line=9, meeting="2026-09-01"),  # TC-DUP-46
                     occ(PN, "t", file="b.md", line=10, meeting="2026-09-08"),
                     occ(PN, "t", file="c.md", line=12, meeting="2026-09-15"))[0]
    assert [(s.file, s.line, s.meeting_date) for s in three.sources] == [
        ("a.md", 9, D("2026-09-01")), ("b.md", 10, D("2026-09-08")), ("c.md", 12, D("2026-09-15"))]
    same_note = items_of(occ(PN, "t", file="a.md", line=4), occ(PN, "t", file="a.md", line=9))[0]
    assert [(s.file, s.line) for s in same_note.sources] == [("a.md", 4), ("a.md", 9)]  # TC-DUP-47
    undated = items_of(occ(PN, "t", file="z.md", meeting=None), occ(PN, "t", file="a.md"))[0]  # TC-DUP-48
    assert [s.meeting_date for s in undated.sources] == [D("2026-09-01"), None]


# --- E. stability ---------------------------------------------------------------------------------------------------

def test_DUP_merge_is_idempotent() -> None:
    inputs = [occ(PN, "send revised quote to Acme"), occ(PN, "send revised quote to Acme", file="b.md",
                                                          meeting="2026-09-08")]
    assert merge(inputs) == merge(inputs)  # TC-DUP-50
    assert merge(inputs[:1] + inputs[1:]) == merge(inputs[1:] + inputs[:1])  # TC-DUP-51: input order never matters


def test_DUP_merge_is_order_stable() -> None:
    base = corpus_occurrences()  # TC-DUP-49
    expected = merge(base)
    for seed in range(20):
        shuffled = list(base)
        random.Random(seed).shuffle(shuffled)
        assert merge(shuffled) == expected


# --- F. golden corpus -------------------------------------------------------------------------------------------------

GOLDEN: dict[tuple[str, str], tuple[bool, str | None, list[str], int]] = {
    ("Priya Nair", "send revised quote to acme"): (True, "2026-09-11", ["2026-09-04"], 3),  # 52
    ("Rahul Mehta", "set up staging environment"): (True, "2026-09-08", [], 2),  # 53
    ("Sam Okafor", "confirm cloud budget with finance"): (True, "2026-09-18", [], 3),  # 54
    ("Karan Joshi", "export last quarter invoices"): (True, "2026-09-10", [], 2),  # 55
    ("Rahul Verma", "review schema mapping doc"): (False, "2026-09-07", [], 2),  # 56
    ("Meera Iyer", "book renewal call with acmes cto"): (True, "2026-09-30", [], 3),  # 57
    ("Anita Desai", "finalise welcomeemail copy"): (True, "2026-09-25", ["2026-09-16"], 3),  # 58
    ("Priya Shah", "write acceptance tests for signup flow"): (True, "2026-09-18", [], 2),  # 59
    ("Rahul Verma", "estimate sso work"): (False, "2026-09-28", [], 2),  # 60
    ("Lena Fischer", "collect 5 customer quotes for landing page"): (False, "2026-10-02", ["2026-09-30"], 2),  # 61
    ("Anita Desai", "share updated wireframes"): (False, "2026-09-24", ["2026-09-17"], 2),  # 62
    ("Rahul Mehta", "fix pagination bug"): (False, "2026-09-23", [], 2),  # 63
    ("Meera Iyer", "send acme procurement form"): (True, "2026-09-25", [], 2),  # 64
    ("Priya Nair", "prepare renewal onepager"): (False, "2026-10-02", [], 2),  # 65
    ("Priya Nair", "notify customers about maintenance window"): (True, "2026-10-05", [], 2),  # 66
    ("Karan Joshi", "freeze invoice edits"): (False, "2026-10-09", [], 2),  # 67
    ("Karan Joshi", "approve q4 cloud spend"): (True, "2026-10-02", [], 2),  # 68
    ("Rahul Mehta", "deploy beta to staging"): (True, "2026-10-07", ["2026-10-02"], 3),  # 69
}


def test_DUP_golden_corpus_rows() -> None:
    result = merge(corpus_occurrences())
    items = result.items
    assert len(corpus_occurrences()) == 120 and len(items) == 97  # TC-DUP-74
    assert result.warnings == ()  # TC-DUP-38: no item in the corpus looks reopened
    multi = {(i.owner.name or "", normalise_task(i.task)): i for i in items if len(i.sources) > 1}
    assert len(multi) == 18 and sum(len(i.sources) == 1 for i in items) == 79
    assert set(multi) == set(GOLDEN)  # TC-DUP-52 .. 69: exactly these 18 items merged
    for key, (done, due, history, sources) in GOLDEN.items():
        item = multi[key]
        assert item.done is done, key
        assert (item.due.isoformat() if item.due else None) == due, key
        assert [h.isoformat() for h in item.due_history] == history, key
        assert len(item.sources) == sources, key
    done_merged = {key for key, value in GOLDEN.items() if value[0]}
    assert len(done_merged) == 11 and len(GOLDEN) - len(done_merged) == 7  # TC-DUP-70
    assert sum(i.done for i in items) == 13 and sum(i.done for i in items if len(i.sources) == 1) == 2
    ambiguous = [i for i in items if i.owner.kind == "ambiguous" and "sign off the cutover checklist" in i.task]
    assert len(ambiguous) == 1 and len(ambiguous[0].sources) == 1  # TC-DUP-71
    first = [i for i in items if i.owner.name == "Anita Desai" and "share first wireframes" in i.task]
    updated = [i for i in items if i.owner.name == "Anita Desai" and "share updated wireframes" in i.task]
    assert len(first) == 1 and len(updated) == 1 and first[0] is not updated[0]  # TC-DUP-72
    spike = [i for i in items if i.owner.name == "Rahul Verma" and "start SSO spike" in i.task]
    assert len(spike) == 1 and len(spike[0].sources) == 1  # TC-DUP-73
