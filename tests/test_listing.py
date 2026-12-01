"""listing module: LIST-1..6, OWN-7, OWN-8. Cases come from src/actiontrack/listing/test_cases.md.

``listing`` returns text and raises typed errors; ``cli`` maps them to exit codes (design D-13).
So "exit 2" is checked here as the typed error that ``cli`` maps to 2 (``InvalidStatus``,
``InvalidDueBefore``, ``AmbiguousOwner``) and "exit 1" as ``UnknownOwner``.
"""

from __future__ import annotations

import json
import random
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest

from actiontrack.ingest import ingest_folder
from actiontrack.listing import (
    EMPTY_STORE_MESSAGE,
    NO_MATCH_MESSAGE,
    InvalidDueBefore,
    InvalidStatus,
    ListRow,
    render_json,
    render_text,
    rows_from_items,
    run_list,
    select_rows,
)
from actiontrack.owners import AmbiguousOwner, UnknownOwner
from actiontrack.store import Item, ItemInput, OwnerValue, SourceValue, Store
from audits import SRC_ROOT, find_paging, iter_sources, module_of

D = date.fromisoformat
TODAY = D("2026-10-01")


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


# The seeded store S10 of the test-cases file.
S10: list[dict[str, object]] = [
    dict(owner=OwnerValue("person", "Priya Nair"), task="send revised quote to Acme", due="2026-09-11", done=True,
         files=["2026-09-01-quote-portal-kickoff.md:9", "2026-09-08-quote-portal-weekly.md:9"]),
    dict(owner=OwnerValue("person", "Rahul Mehta"), task="fix pagination bug", due="2026-09-23", done=False,
         files=["2026-09-22-quote-portal-weekly.md:12"]),
    dict(owner=OwnerValue("person", "Sam Okafor"), task="confirm cloud budget with finance", due=None, done=False,
         files=["2026-09-01-quote-portal-kickoff.md:12"]),
    dict(owner=OwnerValue("unassigned"), task="update the CRM notes", due=None, done=False,
         files=["2026-09-10-acme-renewal-prep.md:12"]),
    dict(owner=OwnerValue("group", "Everyone"), task="review the prototype before the next review", due=None,
         done=False, files=["2026-09-18-design-review.md:14"]),
    dict(owner=OwnerValue("ambiguous", None, ("Priya Nair", "Priya Shah")), task="sign off the cutover checklist",
         due="2026-09-21", done=False, files=["2026-09-17-billing-migration-sync.md:9"]),
    dict(owner=OwnerValue("person", "Karan Joshi"), task="freeze invoice edits", due="2026-10-09", done=False,
         files=["2026-09-29-billing-cutover-planning.md:12", "2026-10-08-billing-go-no-go.md:11"]),
    dict(owner=OwnerValue("person", "Priya Shah"), task="triage the open bug list", due="2026-09-28", done=False,
         files=["2026-09-25-qa-sync.md:9"]),
    dict(owner=OwnerValue("person", "Meera Iyer"), task="chase Orbit Labs", due="2026-10-09", done=False,
         files=["2026-10-03-sales-pipeline.md:6"]),
    dict(owner=OwnerValue("person", "Lena Fischer"), task="clean up duplicate leads", due=None, done=False,
         files=["2026-10-03-sales-pipeline.md:7"]),
]


def s10_inputs() -> list[ItemInput]:
    inputs: list[ItemInput] = []
    for n, row in enumerate(S10, start=1):
        owner = row["owner"]
        assert isinstance(owner, OwnerValue)
        sources = []
        for text in row["files"]:  # type: ignore[attr-defined]
            file, line = str(text).rsplit(":", 1)
            sources.append(SourceValue(file, int(line), D(file[:10]), None, bool(row["done"])))
        inputs.append(ItemInput(
            key=(owner.kind, owner.name or "", "|".join(owner.candidates), f"task{n}"), owner=owner,
            group_ref=None, task=str(row["task"]), due=D(str(row["due"])) if row["due"] else None, raw_due=None,
            due_history=(), done=bool(row["done"]), done_at=D("2026-09-15") if row["done"] else None,
            sources=tuple(sources)))
    return inputs


@pytest.fixture
def s10(store_path: Path) -> Iterator[Store]:
    store = Store.open(store_path)
    store.save(s10_inputs())
    yield store
    store.close()


def ids(rows: list[ListRow]) -> list[int]:
    return [row.id for row in rows]


def listing(store: Store, today: date = TODAY, **query: object) -> list[ListRow]:
    return select_rows(store, today, **query)  # type: ignore[arg-type]


def data_lines(text: str) -> list[list[str]]:
    if text.startswith("No items"):  # the empty-result message has no table
        return []
    lines = text.splitlines()
    assert lines[0].split("\t") == ["ID", "STATUS", "OWNER", "TASK", "DUE", "SOURCES"]
    return [line.split("\t") for line in lines[1:]]


# --- A. row content and status ---------------------------------------------------------------------------------

def test_LIST_1_row_fields(s10: Store, store_path: Path) -> None:
    rows = listing(s10)
    assert ids(rows) == [1, 6, 2, 8, 7, 9, 3, 4, 5, 10]  # TC-LIST-01
    text = data_lines(render_text(rows))
    assert len(text) == 10
    first = next(line for line in text if line[0] == "1")  # TC-LIST-02
    assert first[1:5] == ["done", "Priya Nair", "send revised quote to Acme", "2026-09-11"]
    assert first[5] == "2026-09-01-quote-portal-kickoff.md:9; 2026-09-08-quote-portal-weekly.md:9"
    seven = next(line for line in text if line[0] == "7")  # TC-LIST-03
    assert "2026-09-29-billing-cutover-planning.md:12" in seven[5] and "2026-10-08-billing-go-no-go.md:11" in seven[5]
    assert next(line for line in text if line[0] == "3")[4] == "-"
    statuses = {row.id: row.status.value for row in rows}  # TC-LIST-04
    assert statuses == {1: "done", 2: "overdue", 3: "open", 4: "open", 5: "open", 6: "overdue", 7: "open",
                        8: "overdue", 9: "open", 10: "open"}
    for today, overdue in [("2026-09-20", []), ("2026-09-23", [6]), ("2026-09-24", [6, 2]),
                           ("2026-10-10", [6, 2, 8, 7, 9])]:  # TC-LIST-05 to 08
        found = listing(s10, D(today))
        assert [r.id for r in found if r.status.value == "overdue"] == overdue
        assert next(r for r in found if r.id == 1).status.value == "done"
    on_due_date = listing(s10, D("2026-09-23"))  # TC-LIST-06: due today is open
    assert {r.id: r.status.value for r in on_due_date}[2] == "open"
    long_task = "x" * 500  # TC-LIST-11
    with Store.open(store_path.parent / "long.db") as other:
        other.save([ItemInput(key=("unassigned", "", "", "long"), owner=OwnerValue("unassigned"), group_ref=None,
                              task=long_task, due=None, raw_due=None, due_history=(), done=False, done_at=None,
                              sources=(SourceValue("a.md", 1, D("2026-09-01"), None, False),))])
        output = render_text(listing(other))
    assert long_task in output and "..." not in output and "…" not in output


def test_OWN_7_unassigned_label(s10: Store) -> None:
    labels = {row.id: row.owner_label for row in listing(s10)}
    assert labels[4] == "(unassigned)" and labels[5] == "Everyone"  # TC-LIST-09
    assert labels[6] == "Priya (ambiguous: Priya Nair | Priya Shah)"  # TC-LIST-10
    assert "ambiguous" in labels[6] and "Priya Nair" in labels[6] and "Priya Shah" in labels[6]


# --- B. filters -----------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("query", "expected"),
    [
        case("TC-LIST-12", dict(status="overdue"), [6, 2, 8]),
        case("TC-LIST-13", dict(status="open"), [7, 9, 3, 4, 5, 10]),
        case("TC-LIST-14", dict(status="done"), [1]),
        case("TC-LIST-19", dict(status="overdue", due_before="2026-09-25"), [6, 2]),
        case("TC-LIST-20", dict(status="open", due_before="2026-10-09"), []),
        case("TC-LIST-21", dict(owner="Sam"), [3]),
        case("TC-LIST-21", dict(owner="sam"), [3]),
        case("TC-LIST-21", dict(owner="SAM"), [3]),
        case("TC-LIST-22", dict(owner="Priya Shah"), [8]),
        case("TC-LIST-23", dict(owner="Priya Nair"), [1]),
        case("TC-LIST-24", dict(owner="Priya Nair", status="done"), [1]),
        case("TC-LIST-25", dict(owner="Karan", due_before="2026-10-09"), []),
    ],
)
def test_LIST_2_filters_and_combine(s10: Store, query: dict[str, str], expected: list[int]) -> None:
    assert ids(listing(s10, **query)) == expected


@pytest.mark.parametrize(
    ("before", "expected"),
    [case("TC-LIST-15", "2026-10-09", [1, 6, 2, 8]), case("TC-LIST-16", "2026-09-21", [1]),
     case("TC-LIST-17", "2026-09-11", []), case("TC-LIST-18", "2099-01-01", [1, 6, 2, 8, 7, 9])],
)
def test_LIST_2_due_before_is_strict_and_excludes_null(s10: Store, before: str, expected: list[int]) -> None:
    assert ids(listing(s10, due_before=before)) == expected


def test_OWN_8_owner_filter_ambiguous_exit_2(s10: Store) -> None:
    with pytest.raises(AmbiguousOwner) as info:  # TC-LIST-26
        listing(s10, owner="Priya")
    assert info.value.candidates == ("Priya Nair", "Priya Shah") and "full name" in str(info.value)
    with pytest.raises(AmbiguousOwner):  # TC-LIST-27: no union, no silent pick
        listing(s10, owner="Priya", status="open")
    with pytest.raises(UnknownOwner):  # TC-LIST-28 (exit 1 in cli)
        listing(s10, owner="Zed")


# --- C. validation and empty results ------------------------------------------------------------------------------------------

def test_LIST_5_invalid_status_and_date_exit_2(s10: Store) -> None:
    with pytest.raises(InvalidStatus) as info:  # TC-LIST-29
        listing(s10, status="bogus")
    assert "bogus" in str(info.value) and "open, done, overdue" in str(info.value)
    for bad in ["2026-13-01", "01/10/2026", "tomorrow", ""]:  # TC-LIST-30
        with pytest.raises(InvalidDueBefore) as date_info:
            listing(s10, due_before=bad)
        assert "YYYY-MM-DD" in str(date_info.value)


def test_LIST_5_no_match_message_exit_0(s10: Store, store_path: Path) -> None:
    text = run_list(s10, TODAY, due_before="2026-09-11")  # TC-LIST-32, TC-LIST-34
    assert text.strip() == NO_MATCH_MESSAGE == "No items match the given filters."
    with Store.open(store_path.parent / "empty.db") as empty:  # TC-LIST-33
        assert run_list(empty, TODAY).strip() == EMPTY_STORE_MESSAGE
    assert EMPTY_STORE_MESSAGE == "No items found. Run actiontrack ingest <folder> first."
    assert run_list(s10, TODAY, due_before="2026-09-11", as_json=True).strip() == "[]"  # TC-LIST-35


# --- D. sorting -------------------------------------------------------------------------------------------------------------------

def test_LIST_3_sort_nulls_last_then_id(s10: Store) -> None:
    rows = listing(s10)
    assert ids(rows) == [1, 6, 2, 8, 7, 9, 3, 4, 5, 10]  # TC-LIST-36
    stored = s10.get_all()
    for seed in range(20):  # TC-LIST-37: the order never depends on how the rows arrive
        shuffled = list(stored)
        random.Random(seed).shuffle(shuffled)
        assert ids(rows_from_items(shuffled, TODAY)) == ids(rows)
    assert ids(rows).index(7) < ids(rows).index(9)  # TC-LIST-38
    dated = [r.due is not None for r in rows]  # TC-LIST-39
    assert dated == sorted(dated, reverse=True)
    assert ids(listing(s10, status="open")) == [7, 9, 3, 4, 5, 10]  # TC-LIST-40


# --- E. every row is printed ---------------------------------------------------------------------------------------------------------

def many(count: int) -> list[ItemInput]:
    return [ItemInput(key=("unassigned", "", "", f"t{n}"), owner=OwnerValue("unassigned"), group_ref=None,
                      task=f"task {n}", due=D("2026-09-01") if n % 5 else None, raw_due=None, due_history=(),
                      done=n % 5 == 1, done_at=None, sources=(SourceValue("a.md", n, D("2026-09-01"), None, False),))
            for n in range(1, count + 1)]


def test_LIST_4_prints_more_than_50_rows(tmp_path: Path) -> None:
    for count in (50, 51, 200, 1000):  # TC-LIST-41, TC-LIST-42
        with Store.open(tmp_path / f"m{count}.db") as store:
            store.save(many(count))
            lines = data_lines(run_list(store, TODAY))
            assert len(lines) == count and sorted(int(line[0]) for line in lines) == list(range(1, count + 1))
            if count == 200:
                assert len(json.loads(run_list(store, TODAY, as_json=True))) == 200  # TC-LIST-43
                assert len(data_lines(run_list(store, TODAY, status="done"))) == 40
                assert len(data_lines(run_list(store, TODAY, status="overdue"))) == 120  # TC-LIST-44
    sources = [p for p in iter_sources(SRC_ROOT) if module_of(p) in {"listing", "store"}]  # TC-LIST-45
    assert sources
    for path in sources:
        assert find_paging(path.read_text(encoding="utf-8")) == [], path.name
    for bad in ('c.execute("SELECT 1 LIMIT 50")', 'q = "x OFFSET 5"', "rows[:50]"):
        assert find_paging(bad) == [1], bad


# --- F. JSON -------------------------------------------------------------------------------------------------------------------------------

def test_LIST_6_json_matches_text_rows(s10: Store) -> None:
    payload = json.loads(run_list(s10, TODAY, as_json=True))  # TC-LIST-46
    assert [o["id"] for o in payload] == [1, 6, 2, 8, 7, 9, 3, 4, 5, 10]
    for entry in payload:  # TC-LIST-47
        assert set(entry) == {"id", "status", "owner", "owner_kind", "candidates", "task", "due", "sources"}
    assert payload[0] == {  # TC-LIST-48
        "id": 1, "status": "done", "owner": "Priya Nair", "owner_kind": "person", "candidates": [],
        "task": "send revised quote to Acme", "due": "2026-09-11",
        "sources": [{"file": "2026-09-01-quote-portal-kickoff.md", "line": 9, "meeting_date": "2026-09-01"},
                    {"file": "2026-09-08-quote-portal-weekly.md", "line": 9, "meeting_date": "2026-09-08"}]}
    by_id = {o["id"]: o for o in payload}
    assert (by_id[4]["owner"], by_id[4]["owner_kind"], by_id[4]["due"]) == (None, "unassigned", None)  # 49
    assert (by_id[5]["owner"], by_id[5]["owner_kind"]) == ("Everyone", "group")  # TC-LIST-50
    assert (by_id[6]["owner"], by_id[6]["owner_kind"], by_id[6]["candidates"]) == (
        None, "ambiguous", ["Priya Nair", "Priya Shah"])  # TC-LIST-51
    combos = [dict(status=s) for s in ("overdue", "open", "done")] + [
        dict(status="overdue", due_before="2026-09-25"), dict(owner="Sam"), dict(owner="Karan", due_before="2026-10-09"),
        dict(due_before="2026-10-09"), dict(due_before="2026-09-21"), dict(owner="Priya Nair", status="done")]
    for query in combos:  # TC-LIST-52
        text_rows = data_lines(run_list(s10, TODAY, **query))
        json_rows = json.loads(run_list(s10, TODAY, as_json=True, **query))
        assert [int(r[0]) for r in text_rows] == [o["id"] for o in json_rows]
        assert [r[1] for r in text_rows] == [o["status"] for o in json_rows]


# --- G. golden corpus ---------------------------------------------------------------------------------------------------------------------------

def test_LIST_golden_corpus(corpus: Path, tmp_path: Path) -> None:
    store_path = tmp_path / "golden.db"
    ingest_folder(corpus, store_path)
    today = D("2026-10-15")
    with Store.open(store_path, read_only=True) as store:
        rows = select_rows(store, today)
        text_lines = data_lines(run_list(store, today))
        assert len(text_lines) == 97 and sorted(ids(rows)) == list(range(1, 98))  # TC-LIST-53
        assert sum(line[2] == "(unassigned)" for line in text_lines) == 2  # TC-LIST-54
        assert sum(line[2] == "Everyone" for line in text_lines) == 2 and sum(line[2] == "Team" for line in text_lines) == 1
        assert sum("ambiguous" in line[2] for line in text_lines) == 7
        assert len(select_rows(store, today, status="done")) == 13  # TC-LIST-55
        counts = {s: len(select_rows(store, today, status=s)) for s in ("open", "done", "overdue")}
        assert sum(counts.values()) == 97  # TC-LIST-56
        for row in rows:
            if row.status.value == "overdue":  # TC-LIST-57
                assert row.due is not None and row.due < today
            if row.status.value == "open":  # TC-LIST-58
                assert row.due is None or row.due >= today
        expected = {"Meera Iyer": (10, 2), "Sam Okafor": (14, 1), "Karan Joshi": (13, 3), "Lena Fischer": (11, 1),
                    "Priya Nair": (6, 2), "Priya Shah": (9, 1), "Rahul Mehta": (6, 2), "Rahul Verma": (7, 0),
                    "Anita Desai": (9, 1)}  # TC-LIST-59, TC-LIST-60
        for name, (total, done) in expected.items():
            owned = select_rows(store, today, owner=name)
            assert (len(owned), sum(r.status.value == "done" for r in owned)) == (total, done), name
        for first in ("Priya", "Rahul"):  # TC-LIST-61
            with pytest.raises(AmbiguousOwner):
                select_rows(store, today, owner=first)
        overdue = select_rows(store, today, owner="Meera Iyer", status="overdue")  # TC-LIST-62
        assert [r.due.isoformat() for r in overdue if r.due] == [
            "2026-09-18", "2026-10-03", "2026-10-07", "2026-10-09", "2026-10-13", "2026-10-14"]
        open_rows = select_rows(store, today, owner="Meera Iyer", status="open")  # TC-LIST-63
        assert len(open_rows) == 2 and all(r.due is None for r in open_rows)
        payload = json.loads(run_list(store, today, as_json=True))  # TC-LIST-64
        assert len(payload) == 97
        assert [o["status"] for o in payload] == [r.status.value for r in rows] == [line[1] for line in text_lines]
