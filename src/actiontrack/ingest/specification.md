# `ingest` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | ING-1..8, OWN-6 (fan-out), OWN-7 (counts) |
| **Depends on** | `metadata`, `parser`, `owners`, `dates`, `dedup`, `store` |
| **Source of truth** | [requirements.md](../../../requirements.md) §5 |

## 1. Purpose

Run `actiontrack ingest <folder>`: read the notes, turn them into tracked items, update the store, and report what happened. It orchestrates the pure modules; it owns file reading, ordering and the report.

## 2. Scope

**In:** listing and reading files, skip-and-warn, ordering, the pipeline, dry-run, the report.
**Out:** how a line is parsed (`parser`), how dates/owners resolve (`dates`, `owners`), how items merge (`dedup`), how rows are stored (`store`). Writing to notes (out of scope for the whole tool).

## 3. Pipeline

1. **Validate** the folder. Missing or not a directory → fatal error (ING-8).
2. **Collect** `*.md` files directly inside it; count other files as ignored (ING-1).
3. **Read** each file. Empty, binary, invalid UTF-8 or unreadable → skip, warn on stderr with filename and reason, continue (ING-2).
4. **Metadata pass over all readable notes** (`metadata`). This is needed first because the roster (attendees from *all* notes plus config) must be complete before any owner is resolved (OWN-2). Example: `2026-09-23-standup.md` has no attendees, so `Sam` and `Rahul` resolve against the roster.
5. **Order** notes by meeting date ascending (ING-5). Undated notes sort by filename date, then last.
6. **Per note, in order:** `parser` → `owners` (fan out `A & B` into one occurrence per owner, OWN-6) → `dates`.
7. **Merge** all occurrences (`dedup`).
8. **Store** the result in one transaction (`store`), unless `--dry-run`.
9. **Report** (ING-6).

## 4. Rules

- **ING-1** Only `*.md` directly in the folder. No recursion (Q5 default).
- **ING-2** One bad file never aborts the run. The warning names the file and the reason.
- **ING-3** Idempotent: a second run on the same folder gives the same store.
- **ING-4** An edited note updates the store (e.g. a newly ticked box marks the item done).
- **ING-5** Chronological order by meeting date, never by filesystem order.
- **ING-6** The report on stdout lists: files read, files skipped (with reasons), items found, new, merged, unowned, ambiguous-owner, undated, and warnings.
- **ING-7** `--dry-run` prints the same report and writes nothing. It must not create the store file.
- **ING-8** Missing or non-directory folder → exit 1.
- **OWN-6 (here)** `A & B to …` becomes one occurrence per owner, linked by a shared group reference.
- **OWN-7 (here)** Unowned and ambiguous items are counted in the report. They are never dropped.
- Warnings from the pure modules are collected as data and printed once by this module (stderr).

## 5. Edge cases (from requirements §12)

| Case | Fixture | Expected |
|---|---|---|
| `.txt` file | `2026-09-19-offsite-draft.txt` | Ignored, counted, "Book the venue" not an item |
| Empty `.md` | `2026-09-09-notes-final-v2.md` | Skipped with warning |
| Binary `.md` | `scratch.md` | Skipped with warning |
| No header or date | `untitled.md` | Ingested; undated |
| Run twice | whole corpus | No new items, no regression |

## 6. Tests required

`test_ING_1_ignores_non_md_and_counts_them`, `test_ING_2_skips_empty_binary_invalid_utf8_unreadable`, `test_ING_3_second_run_changes_nothing`, `test_ING_4_ticked_box_marks_done`, `test_ING_5_order_is_chronological_not_alphabetical`, `test_ING_6_report_has_every_field`, `test_ING_7_dry_run_writes_nothing_and_creates_no_file`, `test_ING_8_missing_folder_exit_1`, `test_OWN_6_fans_out_per_owner`, plus a golden test that ingests the full `notes/` corpus.

## 7. Module practices

- File reading is the only I/O here besides the store. Read bytes, decode strictly as UTF-8, and turn each failure into a typed skip reason.
- Read files with an explicit `utf-8` decode (`errors="strict"`). Never "replace" bad bytes.
- Sort with an explicit key. Never rely on `os.listdir` order.
- The transaction is all-or-nothing: a failure part-way leaves the store as it was.

## 8. Open items

1. **Tie-break** between notes with the same meeting date (and among undated notes). Proposed: filename ascending, so ING-5 is fully deterministic. Also confirm the reading of ING-5: a note whose date comes from its filename (META-2) sorts by that date, and only notes with a wholly unknown date go last. (Otherwise "undated notes sort by filename date" contradicts META-2.)
2. **Uppercase extension** (`.MD`): count as markdown? Proposed: yes, case-insensitive.
3. **Item removed from an edited note.** ING-4 covers edits that tick a box, not deletions. "Nothing gets lost" suggests the item stays. Needs a decision.
4. **Undated** definition for the report: meeting date unknown, or no header metadata at all? (See `metadata` open item 2.)
5. Report format on stdout (plain text proposed; `--json` is not in the spec for `ingest`) and the **field definitions**, which ING-6 names but does not define. Proposed: *found* = occurrences after fan-out and before merging; *new* = items created in this run; *merged* = occurrences folded into another occurrence's item. For the real corpus that is 120 / 97 / 23.
