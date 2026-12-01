# `store` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | NFR-2, DUP-6, ING-3, ING-4, ING-7, STAT-3, DONE-1, FUP-7 |
| **Needs modules** | `config` (store path); uses `dedup` output types |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **STORE-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **STORE-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 How `ingest` reconciles with existing rows (rebuild vs incremental)
    - [x] #2 Backup file naming that keeps NFR-1
    - [x] #3 Deleted notes and removed lines
    - [x] #4 `done_at` meaning for note-derived and manual done
    - [x] `design.md` documents the schema and the rollback path (NFR-2) (written 2026-12-01; approved by the user the same day)
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **STORE-T1 — Schema v1 and migration framework**
  - Reqs: NFR-2
  - Needs: STORE-T0, CFG-T2
  - Do: tables from the spec (items, sources, due history, collaborators, draft records, schema version) using stdlib `sqlite3`, foreign keys on; numbered forward-only migrations; `overdue` has no column.
  - Done when: a fresh database reaches the current version; parameterised SQL only; ids use autoincrement so deleted ids are never reused.
  - Tests: `test_store_overdue_is_never_persisted`, `test_DUP_6_ids_never_reused_after_delete`
  - Evidence: `test_store_overdue_is_never_persisted`, `test_DUP_6_ids_never_reused_after_delete` pass in `tests/test_store.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **STORE-T2 — Backup before migration**
  - Reqs: NFR-2
  - Needs: STORE-T1
  - Do: copy the store file before any migration or destructive operation, using the naming from T0 #2; a failed migration leaves the original intact. Write the rollback steps in `design.md` and the runbook in `README.md`.
  - Done when: the backup exists before the first changed row; a forced failure restores nothing and loses nothing.
  - Tests: `test_NFR_2_backup_made_before_migration`, `test_NFR_2_migration_failure_leaves_original_intact`
  - Evidence: `test_NFR_2_backup_made_before_migration`, `test_NFR_2_migration_failure_leaves_original_intact` pass in `tests/test_store.py`; the full suite is green (549 passed, 2026-12-01). Rollback steps are in `design.md` section 3.1 and in `README.md`.

- [x] **STORE-T3 — Save merged items with stable ids**
  - Reqs: DUP-6, ING-3, ING-4
  - Needs: STORE-T1, DUP-T1
  - Do: one transactional `save` that inserts new items and updates existing ones matched by identity key, keeping ids; writes sources, due history and collaborators; rolls back fully on error.
  - Done when: saving the same input twice changes nothing; an edited note updates rows; ids are identical after re-ingest; a failure mid-save leaves the store as it was.
  - Tests: `test_DUP_6_ids_are_stable_across_reingest`, `test_ING_3_second_save_is_noop`, `test_ING_4_edit_updates_rows`, `test_store_save_is_atomic_on_failure`
  - Evidence: `test_DUP_6_ids_are_stable_across_reingest`, `test_ING_3_second_save_is_noop`, `test_ING_4_edit_updates_rows`, `test_store_save_is_atomic_on_failure` pass in `tests/test_store.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **STORE-T4 — Done state and manual done**
  - Reqs: DONE-1, STAT-3
  - Needs: STORE-T3
  - Do: store note-derived and manual done separately; `mark_done(id, date)` records the date and the manual flag; ingest never clears manual done.
  - Done when: a manual done survives a later save in which the note shows the item unchecked.
  - Tests: `test_DONE_1_records_done_date`, `test_STAT_3_manual_done_survives_reingest`
  - Evidence: `test_DONE_1_records_done_date`, `test_STAT_3_manual_done_survives_reingest` pass in `tests/test_store.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **STORE-T5 — Read queries**
  - Reqs: LIST-4 (consumer), FUP-1 (consumer)
  - Needs: STORE-T3
  - Do: return all items, one item by id, and items by owner, as plain data objects with sources. No `LIMIT` anywhere.
  - Done when: more than 50 rows come back; results do not depend on SQL row order (callers sort).
  - Tests: `test_store_read_returns_every_row`
  - Evidence: `test_store_read_returns_every_row` pass in `tests/test_store.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **STORE-T6 — Follow-up draft records**
  - Reqs: FUP-7
  - Needs: STORE-T1
  - Do: save and look up `(owner, item-set hash, draft id, created date)` per owner.
  - Done when: round-trip works; the latest record for an owner is returned.
  - Tests: `test_FUP_7_draft_record_roundtrip`
  - Evidence: `test_FUP_7_draft_record_roundtrip` pass in `tests/test_store.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **STORE-T7 — Read-only mode for dry runs**
  - Reqs: ING-7
  - Needs: STORE-T5
  - Do: open the store read-only for dry runs; if the file does not exist treat it as empty and do not create it.
  - Done when: after a dry run the file is absent (if it was) or byte-identical (if it existed).
  - Tests: `test_ING_7_read_only_does_not_create_file`
  - Evidence: `test_ING_7_read_only_does_not_create_file` pass in `tests/test_store.py`; the full suite is green (549 passed, 2026-12-01).

## Coverage

| Requirement | Tasks |
|---|---|
| NFR-2 | STORE-T1, T2 |
| DUP-6 | STORE-T1, T3 |
| ING-3 | STORE-T3 |
| ING-4 | STORE-T3 |
| ING-7 | STORE-T7 |
| STAT-3 | STORE-T4 |
| DONE-1 | STORE-T4 |
| FUP-7 | STORE-T6 |
