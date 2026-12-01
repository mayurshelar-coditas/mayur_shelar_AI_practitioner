"""ingest module: ING-1..8, OWN-6, OWN-7, NFR-7. Cases come from src/actiontrack/ingest/test_cases.md.

``ingest`` returns data and raises typed errors; ``cli`` maps them to exit codes (design D-13).
Assertions about an exit code or about what is printed on stderr are checked at the data level
here (the typed error, the warning list) and again with the ``cli`` tasks.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import sqlite3
import time
from collections.abc import Callable
from datetime import date
from pathlib import Path

import pytest

from actiontrack.ingest import (
    FolderNotFound,
    IngestReport,
    NotADirectory,
    format_report,
    ingest_folder,
)
from actiontrack.store import Store
from conftest import NOTES_DIR

D = date.fromisoformat
MakeFolder = Callable[[dict[str, str | bytes]], Path]


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


def run(folder: Path, store: Path, **kwargs: object) -> IngestReport:
    return ingest_folder(folder, store, **kwargs)  # type: ignore[arg-type]


def items_of(store: Path) -> list:  # type: ignore[type-arg]
    with Store.open(store, read_only=True) as opened:
        return opened.get_all()


def dump(path: Path) -> dict[str, list[tuple[object, ...]]]:
    connection = sqlite3.connect(path)
    try:
        tables = [r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
        return {t: sorted(connection.execute(f"SELECT * FROM {t}").fetchall(), key=repr) for t in sorted(tables)}
    finally:
        connection.close()


def note(date_text: str, body: str, attendees: str = "Sam Okafor, Anita Desai, Rahul Mehta") -> str:
    return f"# Meeting: T\nDate: {date_text}\nAttendees: {attendees}\n\n## Action items\n{body}\n"


# --- A. collecting files -------------------------------------------------------------------------------------

def test_ING_1_ignores_non_md_and_counts_them(make_folder: MakeFolder, tmp_path: Path, corpus: Path) -> None:
    text = note("2026-09-01", "- [ ] Sam to share the guide")
    folder = make_folder({"a.md": text, "b.txt": text, "c": text, "d.markdown": text, "e.md.bak": text})
    report = run(folder, tmp_path / "s1.db")  # TC-ING-01
    assert report.files_read == 1 and report.files_ignored == 4 and report.processing_order == ("a.md",)
    nested = make_folder({"a.md": text})
    (nested / "sub").mkdir()
    (nested / "sub" / "x.md").write_text(text, encoding="utf-8")
    sub = run(nested, tmp_path / "s2.db")  # TC-ING-02: no recursion; a folder is neither read nor ignored
    assert (sub.files_read, sub.files_ignored) == (1, 0)
    report = run(corpus, tmp_path / "s3.db")  # TC-ING-03
    assert (report.files_read, len(report.skipped), report.files_ignored) == (33, 2, 1)
    assert not any(i.task == "Book the venue" for i in items_of(tmp_path / "s3.db"))  # TC-ING-04
    upper = run(make_folder({"A.MD": text}), tmp_path / "s4.db")  # TC-ING-05
    assert upper.files_read == 1
    empty = run(make_folder({}), tmp_path / "s5.db")  # TC-ING-06
    assert (empty.files_read, empty.items_found, empty.files_ignored, empty.warnings) == (0, 0, 0, ())
    only_txt = run(make_folder({"a.txt": "x"}), tmp_path / "s6.db")
    assert (only_txt.files_read, only_txt.files_ignored, only_txt.items_found) == (0, 1, 0)


# --- B. fatal errors ---------------------------------------------------------------------------------------------

def test_ING_8_missing_folder_exit_1(tmp_path: Path, make_folder: MakeFolder) -> None:
    missing = tmp_path / "nope"
    store = tmp_path / "never.db"
    with pytest.raises(FolderNotFound) as info:  # TC-ING-07 (typed error; the exit code is cli's)
        run(missing, store)
    assert str(missing) in str(info.value) and "existing directory" in str(info.value)
    a_file = tmp_path / "file.md"
    a_file.write_text("x", encoding="utf-8")
    with pytest.raises(NotADirectory) as file_info:  # TC-ING-08
        run(a_file, store)
    assert "not a directory" in str(file_info.value)
    with pytest.raises(FolderNotFound):  # TC-ING-09
        run(missing, store, dry_run=True)
    assert not store.exists()  # TC-ING-10


# --- C. skipping bad files --------------------------------------------------------------------------------------------

def test_ING_2_skips_empty_binary_invalid_utf8_unreadable(
    make_folder: MakeFolder, tmp_path: Path, corpus: Path
) -> None:
    good = note("2026-09-01", "- [ ] Sam to share the guide")
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    folder = make_folder({"empty.md": b"", "png.md": png, "nul.md": b"a\x00b", "latin.md": b"caf\xe9",
                          "good.md": good})
    report = run(folder, tmp_path / "s1.db")
    reasons = {s.name: s.reason for s in report.skipped}
    assert reasons == {"empty.md": "empty", "png.md": "binary", "nul.md": "binary",
                       "latin.md": "not valid UTF-8"}  # TC-ING-11 to 14
    assert report.files_read == 1 and len(items_of(tmp_path / "s1.db")) == 1  # TC-ING-17
    lines = [w.format() for w in report.warnings if w.code == "file-skipped"]  # TC-ING-16
    assert sorted(lines) == sorted(f"warning: skipped {n}: {r}" for n, r in reasons.items())
    assert all(any(n in line and r in line for line in lines) for n, r in reasons.items())
    if os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() != 0:  # TC-ING-15
        locked = make_folder({"locked.md": good, "ok.md": good})
        (locked / "locked.md").chmod(0o000)
        try:
            skipped = run(locked, tmp_path / "s2.db").skipped
        finally:
            (locked / "locked.md").chmod(0o644)
        assert [(s.name, s.reason) for s in skipped] == [("locked.md", "unreadable")]
    corpus_report = run(corpus, tmp_path / "s3.db")  # TC-ING-18
    assert {(s.name, s.reason) for s in corpus_report.skipped} == {
        ("2026-09-09-notes-final-v2.md", "empty"), ("scratch.md", "binary")}
    bom = run(make_folder({"b.md": b"\xef\xbb\xbf# Meeting: X\nDate: 2026-09-01\n- [ ] Sam to share it\n"}),
              tmp_path / "s4.db")  # TC-ING-19
    assert bom.files_read == 1 and not bom.skipped
    assert [s.meeting_title for i in items_of(tmp_path / "s4.db") for s in i.sources] == ["X"]


# --- D. order ------------------------------------------------------------------------------------------------------------

def test_ING_5_order_is_chronological_not_alphabetical(make_folder: MakeFolder, tmp_path: Path, corpus: Path) -> None:
    folder = make_folder({"a-later.md": note("2026-09-10", "- [ ] Sam to ship it"),
                          "b-earlier.md": note("2026-09-01", "- [x] Sam to ship it")})
    report = run(folder, tmp_path / "s1.db")
    assert report.processing_order == ("b-earlier.md", "a-later.md")  # TC-ING-20
    assert [w.code for w in report.warnings] == ["reopened-looking"]  # TC-ING-21
    assert items_of(tmp_path / "s1.db")[0].done
    expected = ["2026-09-01-quote-portal-kickoff", "2026-09-02-standup", "2026-09-03-billing-migration-sync",
                "2026-09-08-quote-portal-weekly", "2026-09-09-qa-standup", "2026-09-10-acme-renewal-prep",
                "2026-09-14-onboarding-flow-design", "2026-09-15-quote-portal-weekly", "2026-09-16-standup",
                "2026-09-17-billing-migration-sync", "2026-09-18-design-review", "2026-09-21-incident-review",
                "2026-09-22-quote-portal-weekly", "2026-09-23-standup", "2026-09-24-onboarding-flow-design",
                "2026-09-25-qa-sync", "2026-09-28-acme-renewal-checkin", "2026-09-29-billing-cutover-planning",
                "2026-09-30-q4-offsite", "2026-09-30-standup", "2026-10-01-quote-portal-weekly",
                "2026-10-02-finance-sync", "2026-10-03-sales-pipeline", "2026-10-05-onboarding-retro",
                "2026-10-06-quote-portal-weekly", "2026-10-07-standup", "2026-10-08-billing-go-no-go",
                "2026-10-09-security-review", "2026-10-10-sales-weekly", "2026-10-12-billing-post-cutover",
                "2026-10-13-quote-portal-weekly", "2026-10-14-acme-renewal-wrapup"]
    assert list(run(corpus, tmp_path / "s2.db").processing_order) == [f"{n}.md" for n in expected] + ["untitled.md"]
    for listing in (["q4-offsite.md", "standup.md"], ["standup.md", "q4-offsite.md"]):  # TC-ING-23
        tied = make_folder({n: note("2026-09-30", "- [ ] Sam to x") for n in listing})
        assert run(tied, tmp_path / "t.db", dry_run=True).processing_order == ("q4-offsite.md", "standup.md")
    between = make_folder({"2026-09-05-x.md": "- [ ] Sam to x\n", "p.md": note("2026-09-01", "- [ ] Sam to a"),
                           "q.md": note("2026-09-10", "- [ ] Sam to b")})  # TC-ING-24
    assert run(between, tmp_path / "u.db", dry_run=True).processing_order == ("p.md", "2026-09-05-x.md", "q.md")
    last = make_folder({"zzz.md": note("2026-09-01", "- [ ] Sam to a"), "aaa.md": "- [ ] Sam to b\n"})  # TC-ING-25
    assert run(last, tmp_path / "v.db", dry_run=True).processing_order == ("zzz.md", "aaa.md")


# --- E. the pipeline ------------------------------------------------------------------------------------------------------

def test_OWN_6_fans_out_per_owner(make_folder: MakeFolder, tmp_path: Path, corpus: Path) -> None:
    folder = make_folder({"n.md": note("2026-09-18", "- [ ] Anita & Rahul to agree on the component API by Wednesday",
                                       "Anita Desai, Rahul Mehta")})
    report = run(folder, tmp_path / "s1.db")  # TC-ING-28
    assert report.items_found == 2
    stored = items_of(tmp_path / "s1.db")
    assert sorted(i.owner.name for i in stored) == ["Anita Desai", "Rahul Mehta"]  # type: ignore[type-var]
    assert len({i.group_ref for i in stored}) == 1 and stored[0].group_ref
    assert {i.due for i in stored} == {D("2026-09-23")}
    run(corpus, tmp_path / "s2.db")  # TC-ING-29, TC-ING-30
    corpus_items = items_of(tmp_path / "s2.db")
    component = [i for i in corpus_items if "component API" in i.task]
    assert sorted(i.owner.name for i in component) == ["Anita Desai", "Rahul Mehta"]  # type: ignore[type-var]
    assert len({i.group_ref for i in component}) == 1 and component[0].group_ref
    lena = [i for i in corpus_items if "collect user feedback on the prototype" in i.task]
    assert len(lena) == 1 and lena[0].owner.name == "Lena Fischer"
    assert [c.name for c in lena[0].collaborators] == ["Priya Nair"]
    assert not any(i.owner.name == "Priya Nair" and "user feedback" in i.task for i in corpus_items)


def test_OWN_7_unowned_and_ambiguous_are_counted(make_folder: MakeFolder, tmp_path: Path, corpus: Path) -> None:
    early = note("2026-09-01", "- [ ] Sam to prepare the deck", "")
    late = note("2026-09-02", "- [ ] Anita to x", "Sam Okafor, Anita Desai")
    report = run(make_folder({"a.md": early, "b.md": late}), tmp_path / "s1.db")  # TC-ING-26
    assert "Sam Okafor" in [i.owner.name for i in items_of(tmp_path / "s1.db")]
    assert report.unowned == 0
    zed = make_folder({"a.md": "- [ ] Zed to prepare the deck\n"})  # TC-ING-27
    run(zed, tmp_path / "s2.db", roster_names=["Zed Config"])
    assert items_of(tmp_path / "s2.db")[0].owner.name == "Zed Config"
    one = run(make_folder({"a.md": note("2026-09-01", "- [ ] Someone to update the CRM notes")}), tmp_path / "s3.db")
    stored = items_of(tmp_path / "s3.db")  # TC-ING-31
    assert one.unowned == 1 and stored[0].owner.kind == "unassigned" and stored[0].owner.name is None
    group = run(make_folder({"a.md": note("2026-09-01", "- [ ] Everyone to review the prototype before the next review")}),
                tmp_path / "s4.db")  # TC-ING-32
    stored = items_of(tmp_path / "s4.db")
    assert (stored[0].owner.kind, stored[0].owner.name) == ("group", "Everyone")
    assert group.unowned == 0 and group.ambiguous == 0
    both = note("2026-09-01", "- [ ] Priya to sign off the cutover checklist by Monday", "Priya Nair, Priya Shah")
    amb = run(make_folder({"a.md": both}), tmp_path / "s5.db")  # TC-ING-33
    stored = items_of(tmp_path / "s5.db")
    assert stored[0].owner.kind == "ambiguous" and stored[0].owner.candidates == ("Priya Nair", "Priya Shah")
    assert amb.ambiguous == 1
    run(corpus, tmp_path / "s6.db")  # TC-ING-59: the 3 group items are stored, counted nowhere
    groups = [i for i in items_of(tmp_path / "s6.db") if i.owner.kind == "group"]
    assert sorted(i.owner.name for i in groups) == ["Everyone", "Everyone", "Team"]  # type: ignore[type-var]


# --- F. idempotency and edits -------------------------------------------------------------------------------------------------

def test_ING_3_second_run_changes_nothing(corpus: Path, tmp_path: Path) -> None:
    store = tmp_path / "s.db"
    first = run(corpus, store)  # TC-ING-38
    before = dump(store)
    second = run(corpus, store)
    assert (first.items_new, second.items_new) == (97, 0) and dump(store) == before
    assert [i.id for i in items_of(store)] == list(range(1, 98))
    run(corpus, store)  # TC-ING-39
    assert dump(store) == before
    other = tmp_path / "other.db"  # TC-ING-34: no clock anywhere, so "today" cannot matter
    run(corpus, other)
    assert dump(other) == before
    import inspect
    assert "today" not in inspect.signature(ingest_folder).parameters
    ids = [(i.id, i.owner.name, i.task) for i in items_of(store)][:5]  # TC-ING-40
    assert ids == [(1, "Priya Nair", "send the revised quote to Acme"),
                   (2, "Rahul Mehta", "set up the staging environment"),
                   (3, "Anita Desai", "share first wireframes"),
                   (4, "Sam Okafor", "confirm cloud budget with finance"),
                   (5, "Rahul Mehta", "open the repo access request")]
    with Store.open(store) as opened:  # TC-ING-46: end to end with `done`
        opened.mark_done(2, D("2026-12-01"))  # already done through a note: no change
        opened.mark_done(3, D("2026-12-01"))  # an open item: marked by hand
    run(corpus, store)
    stored = items_of(store)
    assert stored[1].done and not stored[1].done_manual  # item 2 is still done, as the note says
    assert stored[2].done and stored[2].done_manual and stored[2].done_at == D("2026-12-01")


def edit(corpus: Path, name: str, old: str, new: str) -> None:
    path = corpus / name
    path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")


def test_ING_4_ticked_box_marks_done(corpus: Path, tmp_path: Path, make_folder: MakeFolder) -> None:
    ticked = run(make_folder({"n.md": note("2026-09-15", "- [x] Sam to send the revised quote to Acme")}),
                 tmp_path / "t.db")  # TC-ING-37
    stored = items_of(tmp_path / "t.db")[0]
    assert ticked.items_new == 1 and stored.done and stored.done_at == D("2026-09-15") and not stored.done_manual
    store = tmp_path / "s.db"
    run(corpus, store)
    before = items_of(store)
    edit(corpus, "2026-09-30-standup.md", "- [ ] Priya to share the Q4 roadmap draft by Friday",
         "- [x] Priya to share the Q4 roadmap draft by Friday")  # TC-ING-41
    report = run(corpus, store)
    after = items_of(store)
    changed = [a for a, b in zip(after, before) if a != b]
    assert report.items_new == 0 and len(changed) == 1 and changed[0].done
    assert [i.id for i in after] == [i.id for i in before]
    edit(corpus, "2026-09-30-standup.md", "- [x] Priya to share the Q4 roadmap draft by Friday",
         "- [ ] Priya to share the Q4 roadmap draft by Friday")  # TC-ING-44: sticky
    run(corpus, store)
    assert [i for i in items_of(store) if "Q4 roadmap draft" in i.task][0].done
    edit(corpus, "2026-09-30-standup.md", "by Friday", "by Monday")  # TC-ING-42
    run(corpus, store)
    roadmap = [i for i in items_of(store) if "Q4 roadmap draft" in i.task][0]
    assert roadmap.due == D("2026-10-05") and roadmap.id == changed[0].id
    (corpus / "2026-10-20-new.md").write_text(note("2026-10-20", "- [ ] Sam to a\n- [ ] Anita to b"), encoding="utf-8")
    assert run(corpus, store).items_new == 2  # TC-ING-43
    count = len(items_of(store))
    edit(corpus, "2026-10-12-billing-post-cutover.md", "- [ ] Rahul to write the migration runbook\n", "")  # 45
    run(corpus, store)
    assert len(items_of(store)) == count


# --- G. the report ----------------------------------------------------------------------------------------------------------------

def test_ING_6_report_has_every_field(make_folder: MakeFolder, tmp_path: Path) -> None:
    headerless = run(make_folder({"n.md": "- [ ] Priya to send the slides by Friday\n"}), tmp_path / "a.db")  # 35
    stored = items_of(tmp_path / "a.db")[0]
    assert stored.due is None and stored.raw_due == "Friday" and headerless.undated == 1
    assert "due-needs-meeting-date" in {w.code for w in headerless.warnings}
    mismatch = run(make_folder({"n.md": "# Meeting: X\nDate: Tuesday, 14 September 2026\n"
                                         "Attendees: Sam Okafor\n\n- [ ] Sam to x\n"}),
                   tmp_path / "b.db")  # TC-ING-36
    assert [w.code for w in mismatch.warnings] == ["weekday-mismatch"]
    assert format_report(mismatch).splitlines()[-1] == "warnings: 1"
    labels = ["files read:", "files skipped:", "files ignored (not .md):", "items found:", "new:", "merged:",
              "unowned:", "ambiguous-owner:", "undated:", "warnings:"]
    text = format_report(mismatch)  # TC-ING-56
    for label in labels:
        assert sum(line.startswith(label) for line in text.splitlines()) == 1, label
    empty = run(make_folder({}), tmp_path / "c.db")  # TC-ING-57
    assert all(f"{label} 0" in format_report(empty) for label in labels if "skipped" not in label or True)
    messy = run(make_folder({"bad.md": b"\x00", "ok.md": note("2026-09-01", "- [ ] Sam to a")}), tmp_path / "d.db")
    report_text = format_report(messy)  # TC-ING-58: stdout holds only the report
    assert not any(line.startswith("warning:") for line in report_text.splitlines())
    assert all(w.format().startswith("warning: ") for w in messy.warnings)


def test_ING_golden_corpus_report(corpus: Path, tmp_path: Path) -> None:
    store = tmp_path / "s.db"
    first = run(corpus, store)
    assert (first.files_read, len(first.skipped), first.files_ignored) == (33, 2, 1)  # TC-ING-47
    assert [(s.name, s.reason) for s in first.skipped] == [  # TC-ING-48
        ("2026-09-09-notes-final-v2.md", "empty"), ("scratch.md", "binary")]
    assert (first.items_found, first.items_new, first.items_merged) == (120, 97, 23)  # TC-ING-49, 50
    assert (first.unowned, first.ambiguous) == (2, 7) and first.undated == 2  # TC-ING-51, 52
    lines = [w.format() for w in first.warnings]  # TC-ING-53, 54
    assert "warning: skipped 2026-09-09-notes-final-v2.md: empty" in lines
    assert "warning: skipped scratch.md: binary" in lines
    assert any("date-fallback" in w.code and "2026-10-03-sales-pipeline.md" in w.message for w in first.warnings)
    assert sorted(w.code for w in first.warnings) == sorted([
        "file-skipped", "file-skipped", "date-fallback-filename", "date-unknown",
        "due-unrecognised", "due-needs-meeting-date"])
    assert f"warnings: {len(first.warnings)}" in format_report(first)
    second = run(corpus, store)  # TC-ING-55
    assert (second.items_new, second.files_read) == (0, 33)


# --- H. dry run -------------------------------------------------------------------------------------------------------------------

def test_ING_7_dry_run_writes_nothing_and_creates_no_file(corpus: Path, tmp_path: Path, make_folder: MakeFolder) -> None:
    folder = tmp_path / "stores"
    folder.mkdir()
    store = folder / "actiontrack.db"
    dry = run(corpus, store, dry_run=True)  # TC-ING-60
    assert not store.exists() and list(folder.iterdir()) == []  # also TC-ING-62
    real = run(corpus, tmp_path / "real.db")
    assert format_report(dry) == format_report(real)
    run(corpus, store)  # TC-ING-61
    digest = hashlib.sha256(store.read_bytes()).hexdigest()
    listing = [(p.name, p.stat().st_mtime_ns) for p in sorted(folder.iterdir())]
    (corpus / "2026-10-20-new.md").write_text(note("2026-10-20", "- [ ] Sam to a"), encoding="utf-8")
    assert run(corpus, store, dry_run=True).items_new == 1
    assert hashlib.sha256(store.read_bytes()).hexdigest() == digest
    assert [(p.name, p.stat().st_mtime_ns) for p in sorted(folder.iterdir())] == listing
    assert run(corpus, store).items_new == 1 and hashlib.sha256(store.read_bytes()).hexdigest() != digest
    bad = make_folder({"bad.md": b"\x00", "ok.md": note("2026-09-01", "- [ ] Sam to a")})  # TC-ING-63
    report = run(bad, tmp_path / "x.db", dry_run=True)
    assert [w.code for w in report.warnings] == ["file-skipped"]


# --- I. performance ----------------------------------------------------------------------------------------------------------------

@pytest.mark.slow
def test_NFR_7_corpus_under_2s(corpus: Path, tmp_path: Path) -> None:
    started = time.perf_counter()
    run(corpus, tmp_path / "s.db")
    assert time.perf_counter() - started < 2.0  # TC-ING-64


@pytest.mark.slow
def test_NFR_7_1000_notes_under_30s(tmp_path: Path) -> None:
    people = ["Anita Desai", "Karan Joshi", "Lena Fischer", "Meera Iyer", "Priya Nair", "Priya Shah",
              "Rahul Mehta", "Rahul Verma", "Sam Okafor"]
    folder = tmp_path / "big"
    folder.mkdir()
    for i in range(1000):
        attendees = [people[(i + k) % 9] for k in range(5)]
        body = "\n".join(f"- [ ] {a.split()[0]} to task-{i % 200} by Friday" for a in attendees)
        meeting = date(2026, 1, 1).toordinal() + (i % 365)
        (folder / f"note-{i:04d}.md").write_text(
            note(date.fromordinal(meeting).isoformat(), body, ", ".join(attendees)), encoding="utf-8")
    store = tmp_path / "big.db"
    started = time.perf_counter()
    run(folder, store)  # TC-ING-65
    assert time.perf_counter() - started < 30.0
    before = dump(store)
    run(folder, store)
    assert dump(store) == before
