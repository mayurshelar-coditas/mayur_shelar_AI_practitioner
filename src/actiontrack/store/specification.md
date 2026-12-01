# `store` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | NFR-2, DUP-6, ING-3, ING-4, STAT-3, DONE-1, FUP-7 |
| **Depends on** | `config` (store path) |
| **Source of truth** | [requirements.md](../../../requirements.md) §10 NFR-2 and the rules cited above |

## 1. Purpose

The single local SQLite file that holds everything the tool remembers. It is the only module that talks to SQLite.

## 2. Scope

**In:** schema, ids, writing merged items, manual-done records, follow-up draft records, queries for `list` / `followup`, backup before destructive changes, schema migrations.
**Out:** deciding what merges (`dedup`), deriving `overdue` (`status`), computing the draft hash (`followup`).

## 3. What is stored (conceptual; the real schema goes in design.md)

| Data | Notes |
|---|---|
| Item | stable integer `id`, owner kind and owner (or ambiguity candidates), shared group reference, full task text, identity key, resolved due (ISO or null), raw due phrase, done flag, when done, how done (`note` / `manual`) |
| Sources | per item: file, line, meeting date, meeting title, checked flag |
| Due history | per item: earlier due dates and where they came from (DUE-6) |
| Collaborators | per item: `X (with Y)` supporters (OWN-6) |
| Draft records | per owner: item-set hash, draft id, when created (FUP-7) |
| Schema version | for migrations |

**Never stored:** the `overdue` status (STAT-1). It is derived on read.

## 4. Rules

- **DUP-6** `id` is an integer assigned on first insertion. It is never reused or renumbered, including after re-ingest, owner resolution, or deleting a row.
- **ING-3** Saving the same ingest result twice leaves the store unchanged.
- **ING-4** Saving an edited note's result updates the existing rows.
- **STAT-3 / DUP-3** A manual `done` is stored separately from note-derived state and is never cleared by ingest.
- **DONE-1** Record when an item was marked done (date only, A2).
- **FUP-7** Persist `(owner, item-set hash, draft id)`. Lookup by owner. A record is written only after the connector succeeded (FUP-10).
- **NFR-2** One local file; path is configurable. Before any schema migration or destructive operation, **back the file up first**. The rollback path is written in `design.md`.
- **ING-7** Reading for a dry run never creates or modifies the file. If the file does not exist, a dry run treats the store as empty.

## 5. Tests required

`test_DUP_6_ids_are_stable_across_reingest`, `test_DUP_6_ids_never_reused_after_delete`, `test_ING_3_second_save_is_noop`, `test_ING_4_edit_updates_rows`, `test_STAT_3_manual_done_survives_reingest`, `test_DONE_1_records_done_date`, `test_FUP_7_draft_record_roundtrip`, `test_NFR_2_backup_made_before_migration`, `test_NFR_2_migration_failure_leaves_original_intact`, `test_ING_7_read_only_does_not_create_file`, `test_store_overdue_is_never_persisted`, `test_store_save_is_atomic_on_failure`. Use a temp-dir database in every test, never a shared file.

## 6. Module practices

- **stdlib `sqlite3` only.** No ORM.
- **Parameterised SQL only.** Never build SQL with string formatting or f-strings, even for column names taken from input.
- Enable foreign keys. Each public write method is **one transaction** that commits fully or rolls back fully.
- Keep a `schema_version` table. Migrations are numbered, forward-only scripts. Each runs after a backup and is covered by a test that migrates a fixture database from the previous version.
- Ids use SQLite `AUTOINCREMENT` semantics so a deleted id is not recycled.
- Dates are stored as ISO `YYYY-MM-DD` text. No timestamps from the real clock inside the store; the caller passes dates in (NFR-1).
- Return plain data objects, not cursors or rows.
- Never log or print email addresses.

## 7. Open items

1. **How `ingest` merges with existing rows**: rebuild every item from the whole folder each run and then reconcile with stored manual state, or update incrementally? A design decision (`design.md`), but it determines what ING-4 means for notes no longer in the folder.
2. **Backup file naming** that keeps NFR-1 (no real clock). Proposed: `<store>.bak-v<schema_version>` with a numeric suffix if the name exists.
3. **Deleted notes, removed lines, and boxes un-ticked in an edited note** (see `ingest` open item 3). STAT-3 protects only a *manual* done. Is a note-derived done sticky when the only ticked box is later un-ticked in an edit?
4. Is `done_at` for a note-derived done the meeting date (PARSE-6), and for a manual done the clock date (`status` clock)? Proposed: yes to both.
