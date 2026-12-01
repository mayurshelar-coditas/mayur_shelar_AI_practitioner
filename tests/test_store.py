"""store module: NFR-2, DUP-6, ING-3, ING-4, ING-7, STAT-3, DONE-1, FUP-7.

Cases come from src/actiontrack/store/test_cases.md. TC-STORE-09 stays blocked (D-DUP-5).
Every test uses a database in its own temporary directory (T-5).
"""

from __future__ import annotations

import hashlib
import re
import sqlite3
from collections.abc import Callable, Iterator
from datetime import date
from pathlib import Path

import pytest

from actiontrack.dedup import merge
from actiontrack.ingest.convert import to_store_inputs
from actiontrack.store import (
    SCHEMA_VERSION,
    AlreadyDone,
    ItemInput,
    ItemNotFound,
    MarkedDone,
    OwnerValue,
    ReadOnlyError,
    SourceValue,
    Store,
    StoreError,
)
from audits import SRC_ROOT, find_imports_of, find_nonliteral_sql, iter_sources, module_of
from pipeline_support import corpus_occurrences

D = date.fromisoformat
PRIYA = OwnerValue("person", "Priya Nair")


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


def item(n: int, **changes: object) -> ItemInput:
    base = ItemInput(
        key=("person", "Priya Nair", "", f"task {n}"), owner=PRIYA, group_ref=None, task=f"task {n}",
        due=None, raw_due=None, due_history=(), done=False, done_at=None,
        sources=(SourceValue("a.md", n, D("2026-09-01"), None, False),),
    )
    values = {**base.__dict__, **changes}
    return ItemInput(**values)  # type: ignore[arg-type]


def dump(path: Path) -> dict[str, list[tuple[object, ...]]]:
    """All rows of all tables, ordered by primary key, read through a separate connection."""
    connection = sqlite3.connect(path)
    try:
        tables = [r[0] for r in connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
        return {t: sorted(connection.execute(f"SELECT * FROM {t}").fetchall(), key=repr) for t in tables}
    finally:
        connection.close()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def store(store_path: Path) -> Iterator[Store]:
    opened = Store.open(store_path)
    yield opened
    opened.close()


# --- A. schema, ids, stored form ---------------------------------------------------------------------------

def test_store_overdue_is_never_persisted(store_path: Path) -> None:
    with Store.open(store_path) as opened:
        assert store_path.exists()  # TC-STORE-01
        opened.save([item(1, due=D("2000-01-01"))])  # an open item long past due
    connection = sqlite3.connect(store_path)
    versions = connection.execute("SELECT version FROM schema_version").fetchall()
    tables = {r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    columns = {row[1] for t in tables for row in connection.execute(f"PRAGMA table_info({t})")}
    connection.close()
    assert versions == [(SCHEMA_VERSION,)]
    assert {"items", "sources", "due_history", "collaborators", "drafts", "schema_version"} <= tables
    assert "overdue" not in columns  # TC-STORE-03
    assert "overdue" not in repr(dump(store_path)).lower()


def check_atomic_failure(store: Store, store_path: Path) -> None:
    assert store.foreign_keys_enabled()  # TC-STORE-02
    store.save([item(n) for n in range(1, 98)])
    before = dump(store_path)

    def failing(source: list[ItemInput], at: int) -> Iterator[ItemInput]:
        for n, entry in enumerate(source, start=1):
            if n == at:
                raise StoreError("injected failure")
            yield entry

    changed = [item(n, due=D("2026-10-01")) for n in range(1, 98)]
    with pytest.raises(StoreError):  # TC-STORE-19: 97 items stored, a changed save fails at the 50th
        store.save(failing(changed, 50))
    assert dump(store_path) == before
    assert store.save(changed).updated == 97  # TC-STORE-21: a retry works and nothing blocks it
    assert len(store.get_all()) == 97


def check_atomic_first_import(store: Store, store_path: Path) -> None:  # TC-STORE-20
    def failing() -> Iterator[ItemInput]:
        for n in range(1, 60):
            if n == 50:
                raise StoreError("injected failure")
            yield item(n)

    with pytest.raises(StoreError):
        store.save(failing())
    assert store.get_all() == []


def check_static_audits(store: Store, store_path: Path) -> None:  # TC-STORE-54, TC-STORE-55
    store_sources = [p for p in iter_sources(SRC_ROOT) if module_of(p) == "store"]
    assert store_sources
    for path in store_sources:
        assert find_nonliteral_sql(path.read_text(encoding="utf-8")) == [], path.name
    for bad in ('c.execute(f"SELECT {x}")', 'c.execute("a" + b)', 'c.execute("%s" % x)',
                'c.execute("{}".format(x))', "c.executemany(sql, rows)"):
        assert find_nonliteral_sql(bad) == [1], bad
    assert find_nonliteral_sql('c.execute("SELECT 1")') == []
    outside = [p for p in iter_sources(SRC_ROOT) if module_of(p) != "store"
               and find_imports_of(p.read_text(encoding="utf-8"), {"sqlite3"})]
    assert outside == []
    assert find_imports_of("import sqlite3", {"sqlite3"}) == [1]


def run_checks(tmp_path: Path, *checks: Callable[[Store, Path], None]) -> None:
    """Run each check against its own empty store in its own directory (T-5)."""
    for number, check in enumerate(checks):
        path = tmp_path / f"db{number}" / "actiontrack.db"
        with Store.open(path) as opened:
            check(opened, path)


def test_store_save_is_atomic_on_failure(tmp_path: Path) -> None:
    run_checks(tmp_path, check_atomic_failure, check_atomic_first_import, check_static_audits)


# --- ids ---------------------------------------------------------------------------------------------------------

def check_ids_stable(store: Store, store_path: Path) -> None:
    store.save([item(1), item(2), item(3)])  # TC-STORE-04
    assert [i.id for i in store.get_all()] == [1, 2, 3]
    assert [i.task for i in store.get_all()] == ["task 1", "task 2", "task 3"]
    store.save([item(1, due=D("2026-09-11"))])  # TC-STORE-08
    assert store.get(1) is not None and store.get(1).id == 1  # type: ignore[union-attr]


def check_ids_stable_corpus(store: Store, store_path: Path) -> None:  # TC-STORE-07
    inputs = to_store_inputs(merge(corpus_occurrences()).items)
    store.save(inputs)
    first = {i.key: i.id for i in store.get_all()}
    assert sorted(first.values()) == list(range(1, 98))
    store.save(inputs)
    assert {i.key: i.id for i in store.get_all()} == first


def check_ids_never_reused(store: Store, store_path: Path) -> None:
    store.save([item(1), item(2), item(3)])
    raw = sqlite3.connect(store_path)  # TC-STORE-05
    raw.execute("PRAGMA foreign_keys = ON")
    raw.execute("DELETE FROM items WHERE id = 2")
    raw.commit()
    raw.close()
    store.save([item(4)])
    assert [i.id for i in store.get_all()] == [1, 3, 4]
    connection = sqlite3.connect(store_path)  # TC-STORE-06
    sequence = connection.execute("SELECT name FROM sqlite_sequence").fetchall()
    connection.close()
    assert ("items",) in sequence


# --- stored form and reading -----------------------------------------------------------------------------------------

def check_read_stored_form(store: Store, store_path: Path) -> None:
    store.save([item(1, due=D("2026-09-11")), item(2)])  # TC-STORE-10
    raw = sqlite3.connect(store_path)
    rows = raw.execute("SELECT id, typeof(due), due FROM items ORDER BY id").fetchall()
    raw.close()
    assert rows[0][1] == "text" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", rows[0][2])
    assert rows[1][1] == "null"


def check_read_every_field(store: Store, store_path: Path) -> None:  # TC-STORE-17
    inputs = [
        item(1, due=D("2026-09-11"), raw_due="Friday", due_history=(D("2026-09-04"),),
             done=True, done_at=D("2026-09-15"),
             sources=(SourceValue("a.md", 9, D("2026-09-01"), "Kickoff", False),
                      SourceValue("b.md", 3, None, None, True)),
             collaborators=(OwnerValue("person", "Priya Nair"), OwnerValue("ambiguous", None, ("Priya Nair", "Priya Shah")))),
        item(2, key=("group", "Everyone", "", "t2"), owner=OwnerValue("group", "Everyone"), group_ref="g1:12"),
        item(3, key=("ambiguous", "", "Priya Nair|Priya Shah", "t3"),
             owner=OwnerValue("ambiguous", None, ("Priya Nair", "Priya Shah"))),
        item(4, key=("unassigned", "", "", "t4"), owner=OwnerValue("unassigned")),
    ]
    store.save(inputs)
    stored = store.get_all()
    for expected, found in zip(inputs, stored):
        assert (found.key, found.owner, found.group_ref, found.task, found.due, found.raw_due,
                found.due_history, found.done, found.done_at) == (
            expected.key, expected.owner, expected.group_ref, expected.task, expected.due,
            expected.raw_due, expected.due_history, expected.done, expected.done_at)
        assert set(found.sources) == set(expected.sources) and found.collaborators == expected.collaborators
    assert stored[2].owner.candidates == ("Priya Nair", "Priya Shah")


def check_read_hostile_text(store: Store, store_path: Path) -> None:  # TC-STORE-18
    tasks = ["Acme’s review", "café", "ship 🚀", 'say "hi"', "it's", "x" * 10_000, "'); DROP TABLE items;--"]
    store.save([item(n, task=text, key=("person", "Priya Nair", "", f"t{n}")) for n, text in enumerate(tasks, 1)])
    assert [i.task for i in store.get_all()] == tasks
    assert {"items", "sources", "drafts"} <= set(dump(store_path))


def check_read_no_paging(store: Store, store_path: Path) -> None:
    store.save([item(n) for n in range(1, 201)])  # TC-STORE-32
    found = store.get_all()
    assert [i.id for i in found] == list(range(1, 201))


def check_read_ordering_and_lookup(store: Store, store_path: Path) -> None:
    store.save([item(1, sources=(SourceValue("b.md", 1, D("2026-09-08"), None, False),
                                 SourceValue("a.md", 2, D("2026-09-01"), None, False),
                                 SourceValue("c.md", 3, D("2026-09-15"), None, False)),
                due_history=(D("2026-09-01"), D("2026-09-02")))])  # TC-STORE-33
    found = store.get(1)
    assert found is not None
    assert [s.file for s in found.sources] == ["a.md", "b.md", "c.md"]
    assert found.due_history == (D("2026-09-01"), D("2026-09-02"))
    assert store.get(999) is None  # TC-STORE-34
    owners = [
        item(1, key=("person", "Priya Nair", "", "a"), owner=PRIYA),
        item(2, key=("person", "Priya Shah", "", "b"), owner=OwnerValue("person", "Priya Shah")),
        item(3, key=("ambiguous", "", "x", "c"), owner=OwnerValue("ambiguous", None, ("Priya Nair", "Priya Shah"))),
        item(4, key=("group", "Everyone", "", "d"), owner=OwnerValue("group", "Everyone")),
        item(5, key=("unassigned", "", "", "e"), owner=OwnerValue("unassigned")),
    ]
    with_owners = Store.open(store_path.parent / "owners.db")
    with_owners.save(owners)
    assert [i.id for i in with_owners.by_owner("Priya Nair")] == [1]  # TC-STORE-35
    assert with_owners.by_owner("priya nair") == []  # TC-STORE-36
    with_owners.close()


# --- B. saving -----------------------------------------------------------------------------------------------------------------

def check_second_save_is_noop(store: Store, store_path: Path) -> None:
    inputs = to_store_inputs(merge(corpus_occurrences()).items)
    assert (r := store.save(inputs)) == (r.__class__(97, 0, 0))  # TC-STORE-11
    before = dump(store_path)
    again = store.save(inputs)  # TC-STORE-12
    assert (again.new, again.updated, again.unchanged) == (0, 0, 97)
    assert dump(store_path) == before


def check_edit_updates_rows(store: Store, store_path: Path) -> None:
    store.save([item(1), item(2)])
    before_two = store.get(2)
    result = store.save([item(1, done=True, done_at=D("2026-09-15"))])  # TC-STORE-13
    assert (result.new, result.updated) == (0, 1)
    assert store.get(1).done and store.get(1).id == 1 and store.get(2) == before_two  # type: ignore[union-attr]
    store.save([item(1, due=D("2026-09-04"))])
    store.save([item(1, due=D("2026-09-11"), due_history=(D("2026-09-04"),))])  # TC-STORE-14
    found = store.get(1)
    assert found is not None and found.due == D("2026-09-11") and found.due_history == (D("2026-09-04"),)
    store.save([item(1, sources=(SourceValue("a.md", 10, D("2026-09-01"), None, False),))])  # TC-STORE-15
    assert [(s.file, s.line) for s in store.get(1).sources] == [("a.md", 10)]  # type: ignore[union-attr]
    store.save([item(1, sources=(SourceValue("a.md", 10, D("2026-09-01"), None, False),
                                 SourceValue("b.md", 4, D("2026-09-08"), None, False)))])  # TC-STORE-16
    assert [(s.file, s.line) for s in store.get(1).sources] == [("a.md", 10), ("b.md", 4)]  # type: ignore[union-attr]


def check_nothing_is_deleted(store: Store, store_path: Path) -> None:
    inputs = [item(n) for n in range(1, 98)]
    store.save(inputs)
    before = dump(store_path)
    result = store.save([])  # TC-STORE-22: a folder that now has no notes (D-STORE-3)
    assert (result.new, result.updated, result.unchanged) == (0, 0, 0)
    assert dump(store_path) == before
    store.save([item(1, done=True, done_at=D("2026-09-15"))])
    store.save([item(1, done=False)])  # TC-STORE-23: a note-derived done is sticky
    assert store.get(1).done and store.get(1).done_at == D("2026-09-15")  # type: ignore[union-attr]
    store.save([item(2, sources=(SourceValue("z.md", 1, D("2026-09-20"), None, False),))])
    assert {s.file for s in store.get(2).sources} == {"a.md", "z.md"}  # type: ignore[union-attr]
    # a source of a file absent from the run is never dropped (D-STORE-1)
    store.save([item(3, sources=(SourceValue("a.md", 3, D("2026-09-01"), None, False),
                                 SourceValue("gone.md", 1, D("2026-08-01"), None, False)))])
    store.save([item(3)])
    assert {s.file for s in store.get(3).sources} == {"a.md", "gone.md"}  # type: ignore[union-attr]


# --- C. done state -------------------------------------------------------------------------------------------------------------------

def check_records_done_date(store: Store, store_path: Path) -> None:
    store.save([item(1, done=True, done_at=D("2026-09-15")), item(2), *[item(n) for n in range(3, 98)]])
    note_done = store.get(1)  # TC-STORE-30
    assert note_done is not None and note_done.done_at == D("2026-09-15") and not note_done.done_manual
    before_others = {i.id: i for i in store.get_all() if i.id != 2}
    assert store.mark_done(2, D("2026-12-01")) == MarkedDone(2)  # TC-STORE-24
    manual = store.get(2)
    assert manual is not None and manual.done and manual.done_manual and manual.done_at == D("2026-12-01")
    assert {i.id: i for i in store.get_all() if i.id != 2} == before_others  # TC-STORE-31
    assert store.mark_done(2, D("2026-12-05")) == AlreadyDone(2)  # TC-STORE-25
    assert store.get(2).done_at == D("2026-12-01")  # type: ignore[union-attr]
    assert store.mark_done(1, D("2026-12-01")) == AlreadyDone(1)  # TC-STORE-26
    unchanged = store.get(1)
    assert unchanged is not None and not unchanged.done_manual and unchanged.done_at == D("2026-09-15")
    before = dump(store_path)
    with pytest.raises(ItemNotFound) as info:  # TC-STORE-27
        store.mark_done(999, D("2026-12-01"))
    assert info.value.item_id == 999 and dump(store_path) == before


def check_manual_done_survives(store: Store, store_path: Path) -> None:
    store.save([item(1), item(2)])
    store.mark_done(2, D("2026-12-01"))
    store.save([item(1), item(2, done=False)])  # TC-STORE-28
    kept = store.get(2)
    assert kept is not None and kept.done and kept.done_manual and kept.done_at == D("2026-12-01")
    for _ in range(10):  # TC-STORE-29
        store.save([item(2, done=False)])
        assert store.get(2).done  # type: ignore[union-attr]
    store.save([item(2, done=True, done_at=D("2026-09-01"))])  # a note ticking it never overwrites the manual date
    assert store.get(2).done_at == D("2026-12-01")  # type: ignore[union-attr]


def test_DUP_6_ids_are_stable_across_reingest(tmp_path: Path) -> None:
    run_checks(tmp_path, check_ids_stable, check_ids_stable_corpus)


def test_DUP_6_ids_never_reused_after_delete(tmp_path: Path) -> None:
    run_checks(tmp_path, check_ids_never_reused)


def test_store_read_returns_every_row(tmp_path: Path) -> None:
    run_checks(tmp_path, check_read_stored_form, check_read_every_field, check_read_hostile_text,
               check_read_no_paging, check_read_ordering_and_lookup)


def test_ING_3_second_save_is_noop(tmp_path: Path) -> None:
    run_checks(tmp_path, check_second_save_is_noop)


def test_ING_4_edit_updates_rows(tmp_path: Path) -> None:
    run_checks(tmp_path, check_edit_updates_rows, check_nothing_is_deleted)


def test_DONE_1_records_done_date(tmp_path: Path) -> None:
    run_checks(tmp_path, check_records_done_date)


def test_STAT_3_manual_done_survives_reingest(tmp_path: Path) -> None:
    run_checks(tmp_path, check_manual_done_survives)


# --- E. draft records -------------------------------------------------------------------------------------------------------------------

def test_FUP_7_draft_record_roundtrip(store_path: Path) -> None:
    with Store.open(store_path) as opened:
        opened.save_draft("Priya Nair", "h1", "d1", D("2026-12-01"))  # TC-STORE-37
        found = opened.latest_draft("Priya Nair")
        assert found is not None and (found.owner, found.item_hash, found.draft_id, found.created) == (
            "Priya Nair", "h1", "d1", D("2026-12-01"))
        opened.save_draft("Priya Nair", "h2", "d2", D("2026-12-02"))  # TC-STORE-38
        assert opened.latest_draft("Priya Nair").draft_id == "d2"  # type: ignore[union-attr]
        opened.save_draft("Karan Joshi", "k1", "dk", D("2026-12-01"))  # TC-STORE-39
        assert opened.latest_draft("Karan Joshi").draft_id == "dk"  # type: ignore[union-attr]
        assert opened.latest_draft("Sam Okafor") is None
        opened.save_draft("Priya Nair", "h2", "d3", D("2026-12-03"))  # TC-STORE-40: same hash (--force)
        assert opened.latest_draft("Priya Nair").draft_id == "d3"  # type: ignore[union-attr]
    raw = sqlite3.connect(store_path)
    assert raw.execute("SELECT COUNT(*) FROM drafts WHERE owner = 'Priya Nair'").fetchone() == (3,)
    raw.close()
    with Store.open(store_path) as reopened:  # TC-STORE-41
        assert reopened.latest_draft("Priya Nair").draft_id == "d3"  # type: ignore[union-attr]


# --- F. backup and migration ----------------------------------------------------------------------------------------------------------------

def make_v0(path: Path, version: int = 0, rows: int = 3) -> bytes:
    """A database from before schema v1: ``items`` has fewer columns (the migration fixture)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.executescript(
        "CREATE TABLE schema_version (version INTEGER NOT NULL);"
        "CREATE TABLE items (id INTEGER PRIMARY KEY AUTOINCREMENT, owner TEXT, task TEXT NOT NULL,"
        " due TEXT, done INTEGER NOT NULL DEFAULT 0);"
    )
    connection.execute("INSERT INTO schema_version VALUES (?)", (version,))
    for n in range(1, rows + 1):
        connection.execute("INSERT INTO items (owner, task, due, done) VALUES (?, ?, ?, ?)",
                           ("Priya Nair" if n != 3 else None, f"legacy {n}", "2026-09-11" if n == 1 else None, n == 2))
    connection.commit()
    connection.close()
    return path.read_bytes()


def backups(path: Path) -> list[Path]:
    return sorted(path.parent.glob(path.name + ".bak-*"))


def test_NFR_2_backup_made_before_migration(store_path: Path) -> None:
    with Store.open(store_path):
        pass
    assert backups(store_path) == []  # TC-STORE-42: a fresh store has nothing to back up
    with Store.open(store_path):  # TC-STORE-47: already current
        pass
    assert backups(store_path) == []
    legacy = store_path.parent / "legacy" / "old.db"
    original = make_v0(legacy)  # TC-STORE-43
    with Store.open(legacy) as migrated:
        found = {i.task: i for i in migrated.get_all()}
    assert [b.name for b in backups(legacy)] == ["old.db.bak-v0"]
    assert backups(legacy)[0].read_bytes() == original
    assert set(found) == {"legacy 1", "legacy 2", "legacy 3"}
    assert found["legacy 1"].due == D("2026-09-11") and found["legacy 2"].done
    assert found["legacy 1"].owner == OwnerValue("person", "Priya Nair")
    assert found["legacy 3"].owner.kind == "unassigned"
    raw = sqlite3.connect(legacy)
    assert raw.execute("SELECT version FROM schema_version").fetchall() == [(SCHEMA_VERSION,)]
    raw.close()
    legacy.write_bytes(original)  # TC-STORE-44: a second backup never overwrites the first
    first = backups(legacy)[0].read_bytes()
    with Store.open(legacy):
        pass
    assert [b.name for b in backups(legacy)] == ["old.db.bak-v0", "old.db.bak-v0.1"]
    assert backups(legacy)[0].read_bytes() == first


def test_NFR_2_migration_failure_leaves_original_intact(store_path: Path) -> None:
    legacy = store_path.parent / "legacy.db"
    original = make_v0(legacy)

    def broken(connection: sqlite3.Connection) -> None:
        connection.execute("ALTER TABLE items ADD COLUMN extra TEXT")
        raise sqlite3.OperationalError("forced failure")

    with pytest.raises(StoreError):  # TC-STORE-45
        Store.open(legacy, migrations={1: broken})
    assert legacy.read_bytes() == original and sha(legacy) == hashlib.sha256(original).hexdigest()
    raw = sqlite3.connect(legacy)
    assert raw.execute("SELECT version FROM schema_version").fetchall() == [(0,)]
    raw.close()
    assert [b.read_bytes() for b in backups(legacy)] == [original]
    with Store.open(legacy) as ok:  # TC-STORE-46: the failure left nothing behind
        assert len(ok.get_all()) == 3
    newer = store_path.parent / "newer.db"  # TC-STORE-48
    make_v0(newer, version=SCHEMA_VERSION + 5)
    before = newer.read_bytes()
    with pytest.raises(StoreError) as info:
        Store.open(newer)
    assert "newer" in str(info.value) and newer.read_bytes() == before
    junk = store_path.parent / "junk.db"  # TC-STORE-49
    junk.write_text("this is not a database", encoding="utf-8")
    with pytest.raises(StoreError) as junk_info:
        Store.open(junk)
    assert str(junk) in str(junk_info.value) and junk.read_text(encoding="utf-8") == "this is not a database"


# --- G. read-only mode -----------------------------------------------------------------------------------------------------------------

def test_ING_7_read_only_does_not_create_file(store_path: Path) -> None:
    folder = store_path.parent
    folder.mkdir(parents=True)
    ghost = folder / "never.db"
    with Store.open(ghost, read_only=True) as empty:  # TC-STORE-50
        assert empty.get_all() == [] and empty.get(1) is None and empty.by_owner("x") == []
        assert empty.plan([item(1)]).new == 1
    assert not ghost.exists() and list(folder.iterdir()) == []
    with Store.open(store_path) as opened:
        opened.save([item(n) for n in range(1, 98)])
    stamp = (sha(store_path), store_path.stat().st_mtime_ns, sorted(p.name for p in folder.iterdir()))
    with Store.open(store_path, read_only=True) as read_only:  # TC-STORE-51
        assert len(read_only.get_all()) == 97
        with pytest.raises(ReadOnlyError):  # TC-STORE-52
            read_only.save([item(1)])
        with pytest.raises(ReadOnlyError):
            read_only.mark_done(1, D("2026-12-01"))
        with pytest.raises(ReadOnlyError):
            read_only.save_draft("Priya Nair", "h", "d", D("2026-12-01"))
    assert stamp == (sha(store_path), store_path.stat().st_mtime_ns, sorted(p.name for p in folder.iterdir()))
    legacy = folder / "legacy.db"  # TC-STORE-53
    make_v0(legacy)
    before = legacy.read_bytes()
    with pytest.raises(StoreError) as info:
        Store.open(legacy, read_only=True)
    assert "ingest" in str(info.value) and legacy.read_bytes() == before and backups(legacy) == []
