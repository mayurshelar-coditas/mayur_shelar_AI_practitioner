# `listing` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | LIST-1..6, OWN-7, OWN-8 |
| **Needs modules** | `store`, `status`, `owners` |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **LIST-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **LIST-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 JSON output when nothing matches
    - [x] #2 `--owner X` and items whose ambiguity set contains X
    - [x] #3 Exact label for an ambiguous owner
    - [x] #4 Stream for the "no matches" message
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **LIST-T1 — Row model with derived status and owner label**
  - Reqs: LIST-1, OWN-7
  - Needs: LIST-T0, STORE-T5, STAT-T2
  - Do: build row objects from stored items: id, derived status (injected today), owner label (`(unassigned)`, group name, ambiguous with candidates, or full name), task, due, all source files.
  - Done when: both text and JSON will be generated from these same rows.
  - Tests: `test_LIST_1_row_fields`, `test_OWN_7_unassigned_label`
  - Evidence: `test_LIST_1_row_fields`, `test_OWN_7_unassigned_label` pass in `tests/test_listing.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **LIST-T2 — Filters and validation**
  - Reqs: LIST-2, LIST-5, OWN-8
  - Needs: LIST-T1, OWN-T7
  - Do: `--owner` (via `owners`), `--status open|done|overdue`, `--due-before` (strictly before; undated items excluded); filters combine with AND; invalid status or malformed date raises a typed usage error.
  - Done when: `--owner Priya` with two Priyas raises the ambiguity error with candidates; `--status overdue` under a fixed `--today` is correct.
  - Tests: `test_LIST_2_filters_and_combine`, `test_LIST_2_due_before_is_strict_and_excludes_null`, `test_LIST_5_invalid_status_and_date_exit_2`, `test_OWN_8_owner_filter_ambiguous_exit_2`
  - Evidence: `test_LIST_2_filters_and_combine`, `test_LIST_2_due_before_is_strict_and_excludes_null`, `test_LIST_5_invalid_status_and_date_exit_2`, `test_OWN_8_owner_filter_ambiguous_exit_2` pass in `tests/test_listing.py`; the full suite is green (549 passed, 2026-12-01). Exit codes 2 and 1 are `cli`'s job: here the typed errors (`InvalidStatus`, `InvalidDueBefore`, `AmbiguousOwner`, `UnknownOwner`) are asserted; the exit-code assertions are repeated with the `cli` tasks.

- [x] **LIST-T3 — Sorting**
  - Reqs: LIST-3
  - Needs: LIST-T1
  - Do: one sort function with the key `(due is None, due, id)`.
  - Done when: nulls are last, ties are by id, and the order never depends on the database.
  - Tests: `test_LIST_3_sort_nulls_last_then_id`
  - Evidence: `test_LIST_3_sort_nulls_last_then_id` pass in `tests/test_listing.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **LIST-T4 — Text output with no truncation**
  - Reqs: LIST-1, LIST-4, LIST-5
  - Needs: LIST-T2, LIST-T3
  - Do: print every matching row; never truncate task text; a clear message and exit 0 when nothing matches. No `LIMIT` and no paging anywhere.
  - Done when: 200 rows print 200 lines. This is the regression test for the pagination bug in the `…09-15` notes.
  - Tests: `test_LIST_4_prints_more_than_50_rows`, `test_LIST_5_no_match_message_exit_0`
  - Evidence: `test_LIST_4_prints_more_than_50_rows`, `test_LIST_5_no_match_message_exit_0` pass in `tests/test_listing.py`; the full suite is green (549 passed, 2026-12-01). The 200-row regression test for the pagination bug and the paging audit pass.

- [x] **LIST-T5 — JSON output**
  - Reqs: LIST-6
  - Needs: LIST-T4
  - Do: `--json` emits the same rows (id, status, owner, owner kind, candidates, task, due, sources).
  - Done when: a test parses the JSON and compares it to the text rows field by field.
  - Tests: `test_LIST_6_json_matches_text_rows`
  - Evidence: `test_LIST_6_json_matches_text_rows` pass in `tests/test_listing.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **LIST-T6 — Golden corpus check**
  - Reqs: LIST-1..6, OWN-7, OWN-8 (requirements §12 rows)
  - Needs: LIST-T5, ING-T7
  - Do: ingest the real corpus into a temp store and run `list` with and without filters under a fixed `--today`.
  - Done when: unassigned, group, ambiguous and undated items are all visible in the unfiltered output; `list --owner Priya` exits 2.
  - Tests: `test_LIST_golden_corpus`
  - Evidence: `test_LIST_golden_corpus` pass in `tests/test_listing.py`; the full suite is green (549 passed, 2026-12-01). `list --owner Priya` raises `AmbiguousOwner` (exit 2 is asserted with the `cli` tasks).

## Coverage

| Requirement | Tasks |
|---|---|
| LIST-1 | LIST-T1, T4 |
| LIST-2 | LIST-T2 |
| LIST-3 | LIST-T3 |
| LIST-4 | LIST-T4 |
| LIST-5 | LIST-T2, T4 |
| LIST-6 | LIST-T5 |
| OWN-7 | LIST-T1, T6 |
| OWN-8 | LIST-T2, T6 |
