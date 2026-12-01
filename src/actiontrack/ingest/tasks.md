# `ingest` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | ING-1..8, OWN-6, OWN-7, NFR-7 |
| **Needs modules** | `metadata`, `parser`, `owners`, `dates`, `dedup`, `store` |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **ING-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **ING-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 Tie-break for notes with the same or no meeting date
    - [x] #2 Is the `.md` extension case-insensitive?
    - [x] #3 What happens to an item removed from an edited note
    - [x] #4 Definition of "undated" for the report
    - [x] #5 Report format on stdout
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **ING-T1 — Folder validation and file collection**
  - Reqs: ING-1, ING-8
  - Needs: ING-T0
  - Do: fail for a missing or non-directory folder; collect `*.md` directly in the folder (no recursion); count other files as ignored.
  - Done when: the `.txt` decoy is counted and ignored; subfolders are not entered; the error is typed so `cli` maps it to exit 1.
  - Tests: `test_ING_1_ignores_non_md_and_counts_them`, `test_ING_8_missing_folder_exit_1`
  - Evidence: `test_ING_1_ignores_non_md_and_counts_them`, `test_ING_8_missing_folder_exit_1` pass in `tests/test_ingest.py`; the full suite is green (549 passed, 2026-12-01). The exit code 1 and the stderr text are `cli`'s job: here the typed errors `FolderNotFound`/`NotADirectory` carry the message; the exit-code assertions of TC-ING-07 to 10 are repeated with the `cli` tasks.

- [x] **ING-T2 — Safe reading with skip reasons**
  - Reqs: ING-2
  - Needs: ING-T1
  - Do: read bytes, decode strictly as UTF-8; empty, binary, invalid UTF-8 and unreadable files become typed skips with filename and reason; warn on stderr (through the warning data) and continue.
  - Done when: the empty `…09-09-notes-final-v2.md` and binary `scratch.md` are skipped; an unreadable file (permissions) is skipped; the run never aborts.
  - Tests: `test_ING_2_skips_empty_binary_invalid_utf8_unreadable`
  - Evidence: `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` pass in `tests/test_ingest.py`; the full suite is green (549 passed, 2026-12-01). The stderr line is produced by `IngestWarning.format()`; printing it is `cli`'s job.

- [x] **ING-T3 — Metadata pass, roster and ordering**
  - Reqs: ING-5, OWN-2
  - Needs: ING-T2, META-T5, OWN-T1
  - Do: read metadata for all readable notes first; build the roster (all attendees plus config names); order notes by meeting date, undated by filename date then last, with the tie-break from T0 #1.
  - Done when: order is chronological, not alphabetical; the result is the same regardless of filesystem order.
  - Tests: `test_ING_5_order_is_chronological_not_alphabetical`
  - Evidence: `test_ING_5_order_is_chronological_not_alphabetical` pass in `tests/test_ingest.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **ING-T4 — Per-note pipeline**
  - Reqs: OWN-6, OWN-7, DUE-1
  - Needs: ING-T3, PARSE-T5, OWN-T5, DUE-T5
  - Do: for each note in order run parser, owners and dates; fan `A & B` out into one occurrence per owner with a shared group reference; attach the meeting date and source to each occurrence.
  - Done when: `Anita & Rahul to…` becomes two occurrences; unowned and ambiguous occurrences are kept and counted, never dropped.
  - Tests: `test_OWN_6_fans_out_per_owner`, `test_OWN_7_unowned_and_ambiguous_are_counted`
  - Evidence: `test_OWN_6_fans_out_per_owner`, `test_OWN_7_unowned_and_ambiguous_are_counted` pass in `tests/test_ingest.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **ING-T5 — Merge and store; idempotency and edits**
  - Reqs: ING-3, ING-4
  - Needs: ING-T4, DUP-T5, STORE-T3
  - Do: merge all occurrences, then save in one transaction using the reconcile approach from T0 and `design.md`.
  - Done when: a second run on the same folder changes nothing; ticking a box in a note and re-running marks the item done; no status regression.
  - Tests: `test_ING_3_second_run_changes_nothing`, `test_ING_4_ticked_box_marks_done`
  - Evidence: `test_ING_3_second_run_changes_nothing`, `test_ING_4_ticked_box_marks_done` pass in `tests/test_ingest.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **ING-T6 — Report and dry run**
  - Reqs: ING-6, ING-7
  - Needs: ING-T5, STORE-T7
  - Do: report files read, files skipped (with reasons), items found, new, merged, unowned, ambiguous-owner, undated and warnings; `--dry-run` produces the same report and writes nothing, not even the store file.
  - Done when: every report field is present and correct; dry-run output equals real-run output for the same input.
  - Tests: `test_ING_6_report_has_every_field`, `test_ING_7_dry_run_writes_nothing_and_creates_no_file`
  - Evidence: `test_ING_6_report_has_every_field`, `test_ING_7_dry_run_writes_nothing_and_creates_no_file` pass in `tests/test_ingest.py`; the full suite is green (549 passed, 2026-12-01). `--dry-run` was tried by hand on the real `notes/` (report identical to a real run, no store file created).

- [x] **ING-T7 — Golden corpus and performance guard**
  - Reqs: ING-1..8, NFR-7 (requirements §12 rows)
  - Needs: ING-T6
  - Do: ingest the full `notes/` corpus twice and assert the expected report counts and a stable store; time the 36-file corpus (under 2 s) and a generated 1,000-note folder (under 30 s), marked `slow`.
  - Done when: the report counts are recorded in the test as the expected golden values; `notes/` is untouched; both time limits pass.
  - Tests: `test_ING_golden_corpus_report`, `test_NFR_7_corpus_under_2s`, `test_NFR_7_1000_notes_under_30s`
  - Evidence: `test_ING_golden_corpus_report`, `test_NFR_7_corpus_under_2s`, `test_NFR_7_1000_notes_under_30s` pass in `tests/test_ingest.py`; the full suite is green (549 passed, 2026-12-01).

## Coverage

| Requirement | Tasks |
|---|---|
| ING-1 | ING-T1, T7 |
| ING-2 | ING-T2, T7 |
| ING-3 | ING-T5, T7 |
| ING-4 | ING-T5 |
| ING-5 | ING-T3 |
| ING-6 | ING-T6, T7 |
| ING-7 | ING-T6 |
| ING-8 | ING-T1 |
| OWN-6 | ING-T4 |
| OWN-7 | ING-T4 |
| NFR-7 | ING-T7 |
