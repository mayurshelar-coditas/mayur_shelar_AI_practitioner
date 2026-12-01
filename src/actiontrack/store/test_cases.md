# `store` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | NFR-2, DUP-6, ING-3, ING-4, ING-7, STAT-3, DONE-1, FUP-7 ([requirements.md](../../../requirements.md)) |

## How to read this file

- **ID** `TC-STORE-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** U unit · I integration · S static audit.
- **Status:** `READY` can be implemented once `STORE-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer.
- **Every test uses a database in its own temporary directory** (T-5). A "dump" means all rows of all tables, ordered by primary key. "Same dump" is the check for "nothing changed".
- `item(n)` is shorthand for a merged item built in the test with owner `Priya Nair`, task `task n`, no due date, not done, one source `a.md:n` dated 2026-09-01, unless the case says otherwise.
- Dates are ISO strings.

## A. Schema, ids, stored form — NFR-2, DUP-6

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-STORE-01 | NFR-2 | a path that does not exist | open the store | the file now exists; `schema_version` holds exactly one row equal to the current version; tables `items`, `sources`, `due_history`, `collaborators`, `drafts`, `schema_version` exist | `test_store_overdue_is_never_persisted` | I | READY |
| TC-STORE-02 | NFR-2 | a store | open a connection through the store | `PRAGMA foreign_keys` returns 1 | `test_store_save_is_atomic_on_failure` | I | READY |
| TC-STORE-03 | STAT-1 | a store holding an open item with due 2000-01-01 | scan every column name and every stored text value | no column is named `overdue`; the text `overdue` appears nowhere in the dump (status is derived on read) | `test_store_overdue_is_never_persisted` | I | READY |
| TC-STORE-04 | DUP-6 | an empty store | save `item(1)`, `item(2)`, `item(3)` in this order | ids are 1, 2, 3 in the order given | `test_DUP_6_ids_are_stable_across_reingest` | I | READY |
| TC-STORE-05 | DUP-6 | the store of TC-STORE-04 | delete item 2 with a raw SQL `DELETE` in the test, then save `item(4)` | the new id is 4, never 2 | `test_DUP_6_ids_never_reused_after_delete` | I | READY |
| TC-STORE-06 | DUP-6 | a new store | read `sqlite_sequence` after the first insert | the table exists and lists `items` (autoincrement semantics) | `test_DUP_6_ids_never_reused_after_delete` | I | READY |
| TC-STORE-07 | DUP-6 | the 97 merged corpus items saved | save the same 97 again | the ids are still 1 to 97 and each item keeps its id | `test_DUP_6_ids_are_stable_across_reingest` | I | READY |
| TC-STORE-08 | DUP-6 | an item with id 1 | save it with a changed due date | its id is still 1 | `test_DUP_6_ids_are_stable_across_reingest` | I | READY |
| TC-STORE-09 | DUP-6 | an item saved with an ambiguous owner, later saved again with the same task now resolved to one person through an alias | its id does not change | `test_DUP_6_ids_are_stable_across_reingest` | I | BLOCKED(OI 1) |
| TC-STORE-10 | NFR-1 | items with due `2026-09-11` and with no due | read the raw column | the due is stored as ISO text (`typeof = 'text'`, matches `^\d{4}-\d{2}-\d{2}$`); a missing due is SQL `NULL` | `test_store_read_returns_every_row` | I | READY |

## B. Saving — ING-3, ING-4

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-STORE-11 | ING-3 | an empty store | save the 97 corpus items | the result reports `new=97, updated=0, unchanged=0` | `test_ING_3_second_save_is_noop` | I | READY |
| TC-STORE-12 | ING-3 | the store of TC-STORE-11 | save the same list again | `new=0, updated=0, unchanged=97`; the dump is identical to the dump taken before | `test_ING_3_second_save_is_noop` | I | READY |
| TC-STORE-13 | ING-4 | a store with item 1 not done | save item 1 again with `done = true` (a box was ticked) | `updated=1`; item 1 is done; id still 1; every other row is unchanged | `test_ING_4_edit_updates_rows` | I | READY |
| TC-STORE-14 | ING-4 | item 1 with due 2026-09-04 | save it with due 2026-09-11 and history `[2026-09-04]` | due is 2026-09-11 and exactly one history row holds 2026-09-04 | `test_ING_4_edit_updates_rows` | I | READY |
| TC-STORE-15 | ING-4 | item 1 with source `a.md:9` | save it with source `a.md:10` (the line moved) | still **one** source row, with line 10 | `test_ING_4_edit_updates_rows` | I | READY |
| TC-STORE-16 | ING-4 | item 1 with one source | save it with a second source `b.md:4` dated 2026-09-08 | two source rows; the first is unchanged | `test_ING_4_edit_updates_rows` | I | READY |
| TC-STORE-17 | ING-3 | items covering every field: a person owner; a group owner with a group reference; an ambiguous owner with candidates `[Priya Nair, Priya Shah]`; an unassigned owner; collaborators; raw due phrase; due history | save, then read back | every field is returned exactly as saved; candidates come back sorted | `test_store_read_returns_every_row` | I | READY |
| TC-STORE-18 | S-2 | tasks containing: `Acme’s`, `café`, an emoji, a double quote, a single quote, a 10,000-character string, and `'); DROP TABLE items;--` | save, then read back | each task returns exactly as saved; all tables still exist and hold their rows | `test_store_read_returns_every_row` | I | READY |
| TC-STORE-19 | NFR-2 | a store with 97 items | a save that fails at the 50th item (the test makes the 50th raise `StoreError`) | the exception is raised and the dump equals the dump taken before the save (no partial rows) | `test_store_save_is_atomic_on_failure` | I | READY |
| TC-STORE-20 | NFR-2 | an empty store | the same failing save on a first import | the store is still empty | `test_store_save_is_atomic_on_failure` | I | READY |
| TC-STORE-21 | NFR-2 | the store of TC-STORE-19 | repeat the save without the injected failure | it succeeds and holds 97 items (a failed save leaves nothing that blocks a retry) | `test_store_save_is_atomic_on_failure` | I | READY |
| TC-STORE-22 | ING-4 | a store with 97 items | save an **empty** list (a folder that now has no notes) | proposed: nothing is deleted; the dump is unchanged | `test_ING_4_edit_updates_rows` | I | READY |
| TC-STORE-23 | ING-4 | a store where the only checked box of an item is later un-ticked in an edit | save the item with `done = false` | proposed: the note-derived done stays (sticky, A4) | `test_ING_4_edit_updates_rows` | I | READY |

## C. Done state — DONE-1, STAT-3

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-STORE-24 | DONE-1 | item 2 open | `mark_done(2, 2026-12-01)` | result `MarkedDone`; item 2 is done, `manual = true`, `done_at = 2026-12-01` | `test_DONE_1_records_done_date` | I | READY |
| TC-STORE-25 | DONE-1 | item 2 already marked manually on 2026-12-01 | `mark_done(2, 2026-12-05)` | result `AlreadyDone`; `done_at` is still 2026-12-01 | `test_DONE_1_records_done_date` | I | READY |
| TC-STORE-26 | DONE-1 | item 1 done through a note | `mark_done(1, 2026-12-01)` | result `AlreadyDone`; `manual` stays false; `done_at` unchanged | `test_DONE_1_records_done_date` | I | READY |
| TC-STORE-27 | DONE-1 | a store | `mark_done(999, …)` | raises `ItemNotFound(999)`; the dump is unchanged | `test_DONE_1_records_done_date` | I | READY |
| TC-STORE-28 | STAT-3 | item 2 marked done manually | save a merged list in which item 2 has `done = false` | item 2 is still done, `manual = true`, `done_at` unchanged | `test_STAT_3_manual_done_survives_reingest` | I | READY |
| TC-STORE-29 | STAT-3 | item 2 marked done manually | save the same list ten times | still done after every save | `test_STAT_3_manual_done_survives_reingest` | I | READY |
| TC-STORE-30 | DONE-1 | an item saved with `done = true` and `done_at = 2026-09-15` (the meeting date of the note that ticked it, PARSE-6) | read it | `done_at` is 2026-09-15 and `manual = false` | `test_DONE_1_records_done_date` | I | READY |
| TC-STORE-31 | DONE-1 | `mark_done` on item 2 | read the other 96 items | none of them changed | `test_DONE_1_records_done_date` | I | READY |

## D. Reading — LIST-4, FUP-1

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-STORE-32 | LIST-4 | 200 saved items | `get_all()` | exactly 200 items, ids 1 to 200 ascending; no limit and no paging | `test_store_read_returns_every_row` | I | READY |
| TC-STORE-33 | LIST-4 | an item with sources dated 09-08, 09-01, 09-15 saved in that order | `get(id)` | the item is returned with its sources ordered by (meeting date, file, line) and its due history in meeting order | `test_store_read_returns_every_row` | I | READY |
| TC-STORE-34 | DONE-2 | a store | `get(999)` | returns `None` (the caller decides the error) | `test_store_read_returns_every_row` | I | READY |
| TC-STORE-35 | FUP-1 | items for Priya Nair, Priya Shah, an ambiguous owner, a group and an unassigned owner | `by_owner("Priya Nair")` | only items whose owner is exactly `Priya Nair`; not the ambiguous item, not the other Priya | `test_store_read_returns_every_row` | I | READY |
| TC-STORE-36 | FUP-1 | the same store | `by_owner("priya nair")` | returns nothing: callers pass the canonical name from `owners`; the store does not do fuzzy matching | `test_store_read_returns_every_row` | I | READY |

## E. Draft records — FUP-7

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-STORE-37 | FUP-7 | an empty store | `save_draft("Priya Nair", "h1", "d1", 2026-12-01)` then `latest_draft("Priya Nair")` | returns owner, hash `h1`, draft id `d1`, date 2026-12-01 | `test_FUP_7_draft_record_roundtrip` | I | READY |
| TC-STORE-38 | FUP-7 | the record above | a second record `("Priya Nair", "h2", "d2")` | `latest_draft` returns `h2`/`d2`; both rows remain stored | `test_FUP_7_draft_record_roundtrip` | I | READY |
| TC-STORE-39 | FUP-7 | records for Priya Nair and Karan Joshi | `latest_draft("Karan Joshi")` and `latest_draft("Sam Okafor")` | Karan's record; `None` for Sam | `test_FUP_7_draft_record_roundtrip` | I | READY |
| TC-STORE-40 | FUP-7 | two records with the same hash (the `--force` case) | `latest_draft` | the second one (by insertion order) | `test_FUP_7_draft_record_roundtrip` | I | READY |
| TC-STORE-41 | FUP-7 | a record, then close and reopen the store | `latest_draft` | the same record | `test_FUP_7_draft_record_roundtrip` | I | READY |

## F. Backup and migration — NFR-2

The migration tests build a version-0 database file in the test (a database whose `schema_version` is 0 and whose `items` table has fewer columns than today's).

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-STORE-42 | NFR-2 | a path that does not exist | open (creating a fresh store) | no backup file is created (there is nothing to back up) | `test_NFR_2_backup_made_before_migration` | I | READY |
| TC-STORE-43 | NFR-2 | a version-0 database with 3 items | open it | a backup file exists **before** any row of the original is changed; its bytes equal the original's bytes; afterwards the version is current and the 3 items are still there with the same values | `test_NFR_2_backup_made_before_migration` | I | READY |
| TC-STORE-44 | NFR-2 | the same open done twice on two copies | the second backup | gets a different name; the first backup is not overwritten | `test_NFR_2_backup_made_before_migration` | I | READY |
| TC-STORE-45 | NFR-2 | a version-0 database, with a migration step forced to raise | open it | raises `StoreError`; the database file's SHA-256 equals the original; the version is still 0; the backup remains | `test_NFR_2_migration_failure_leaves_original_intact` | I | READY |
| TC-STORE-46 | NFR-2 | the same database after the forced failure is removed | open it again | the migration succeeds | `test_NFR_2_migration_failure_leaves_original_intact` | I | READY |
| TC-STORE-47 | NFR-2 | a store already at the current version | open it | no migration runs and no backup file appears | `test_NFR_2_backup_made_before_migration` | I | READY |
| TC-STORE-48 | NFR-2 | a store whose version is **newer** than the code | open it | raises `StoreError` saying it was made by a newer version and to upgrade; the file is not modified | `test_NFR_2_migration_failure_leaves_original_intact` | I | READY |
| TC-STORE-49 | NFR-2 | a file that is not a SQLite database (plain text) | open it | raises `StoreError` naming the path and saying what to do; the file is untouched | `test_NFR_2_migration_failure_leaves_original_intact` | I | READY |

## G. Read-only mode — ING-7

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-STORE-50 | ING-7 | a path that does not exist | open read-only and read all items | an empty result; the path still does not exist; the parent folder holds no new file | `test_ING_7_read_only_does_not_create_file` | I | READY |
| TC-STORE-51 | ING-7 | a store with 97 items | open read-only, read everything | the file's SHA-256 and modification time are unchanged; no `-wal`, `-shm` or `-journal` file appears | `test_ING_7_read_only_does_not_create_file` | I | READY |
| TC-STORE-52 | ING-7 | a read-only handle | call `save` or `mark_done` | raises `ReadOnlyError`; the store is unchanged | `test_ING_7_read_only_does_not_create_file` | I | READY |
| TC-STORE-53 | ING-7 | a version-0 database | open read-only | proposed: raises `StoreError` saying the store needs a migration and to run `ingest` without `--dry-run` once; no migration runs, no backup is made, the file is untouched | `test_ING_7_read_only_does_not_create_file` | I | READY |

## H. Static audits — S-2, A-5

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-STORE-54 | S-2 | the `store` source | every `execute`/`executemany` call receives a string literal as its SQL: no f-string, no `%` formatting, no `+` concatenation, no `.format`; the audit is first run on a synthetic bad file to prove it fails | `test_store_save_is_atomic_on_failure` | S | READY |
| TC-STORE-55 | A-5 | the whole `src/` | `sqlite3` is imported only inside `store` | `test_store_save_is_atomic_on_failure` | S | READY |

## Coverage

| Requirement | Cases |
|---|---|
| NFR-2 | TC-STORE-01, 02, 19 to 21, 42 to 49 |
| DUP-6 | TC-STORE-04 to 09 |
| ING-3 | TC-STORE-11, 12, 17 |
| ING-4 | TC-STORE-13 to 16, 22, 23 |
| ING-7 | TC-STORE-50 to 53 |
| STAT-3 | TC-STORE-28, 29 |
| DONE-1 | TC-STORE-24 to 27, 30, 31 |
| FUP-7 | TC-STORE-37 to 41 |
| STAT-1 (never stored) | TC-STORE-03 |
| NFR-1, S-2, A-5 | TC-STORE-10, 18, 54, 55 |
