# `listing` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | LIST-1..6, OWN-7, OWN-8 ([requirements.md](../../../requirements.md) §9) |

## How to read this file

- **ID** `TC-LIST-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** I integration (through the command, on a seeded store) · G golden (the real corpus ingested into a temporary store) · S static audit.
- **Status:** `READY` can be implemented once `LIST-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec unless another module is named; the value shown is the *proposed* answer.
- The text layout is proposed (final in `design.md`): one header line, then one line per item, with fields in the LIST-1 order (id, status, owner, task, due, sources) and `-` for a missing due date. The tests parse columns as the formatter documents and assert **content and order**, never exact spacing. The JSON shape is proposed too.

## The seeded store S10

Today is **2026-10-01** unless a case says otherwise. Rows are inserted directly into the store (not through ingest).

| id | Owner | Task | Due | Done | Source files |
|---|---|---|---|---|---|
| 1 | Priya Nair | send revised quote to Acme | 2026-09-11 | yes (note) | `2026-09-01-quote-portal-kickoff.md:9`, `2026-09-08-quote-portal-weekly.md:9` |
| 2 | Rahul Mehta | fix pagination bug | 2026-09-23 | no | `2026-09-22-quote-portal-weekly.md` |
| 3 | Sam Okafor | confirm cloud budget with finance | — | no | `2026-09-01-quote-portal-kickoff.md` |
| 4 | none (unassigned) | update the CRM notes | — | no | `2026-09-10-acme-renewal-prep.md` |
| 5 | group `Everyone` | review the prototype before the next review | — | no | `2026-09-18-design-review.md` |
| 6 | ambiguous: Priya Nair, Priya Shah | sign off the cutover checklist | 2026-09-21 | no | `2026-09-17-billing-migration-sync.md` |
| 7 | Karan Joshi | freeze invoice edits | 2026-10-09 | no | `2026-09-29-billing-cutover-planning.md`, `2026-10-08-billing-go-no-go.md` |
| 8 | Priya Shah | triage the open bug list | 2026-09-28 | no | `2026-09-25-qa-sync.md` |
| 9 | Meera Iyer | chase Orbit Labs | 2026-10-09 | no | `2026-10-03-sales-pipeline.md` |
| 10 | Lena Fischer | clean up duplicate leads | — | no | `2026-10-03-sales-pipeline.md` |

Derived status at 2026-10-01: 1 `done`; 2, 6, 8 `overdue`; 3, 4, 5, 7, 9, 10 `open`.

## A. Row content and status — LIST-1, STAT-1, NFR-1

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-LIST-01 | LIST-1 | S10, no filters | 10 data lines; the ids in order are `1, 6, 2, 8, 7, 9, 3, 4, 5, 10` | `test_LIST_1_row_fields` | I | READY |
| TC-LIST-02 | LIST-1 | S10 | row 1 shows: id `1`, status `done`, owner `Priya Nair`, task `send revised quote to Acme`, due `2026-09-11`, and both source files in meeting order | `test_LIST_1_row_fields` | I | READY |
| TC-LIST-03 | LIST-1 | S10 | row 7 shows both of its source files; row 3 shows due as `-` | `test_LIST_1_row_fields` | I | READY |
| TC-LIST-04 | STAT-1 | S10, today 2026-10-01 | statuses by id: 1 done, 2 overdue, 3 open, 4 open, 5 open, 6 overdue, 7 open, 8 overdue, 9 open, 10 open | `test_LIST_1_row_fields` | I | READY |
| TC-LIST-05 | NFR-1 | S10, `--today 2026-09-20` | no row is overdue (2 → open, 6 → open, 8 → open); 1 stays done | `test_LIST_1_row_fields` | I | READY |
| TC-LIST-06 | NFR-1 | S10, `--today 2026-09-23` | row 2 is `open` (due today); row 6 is `overdue`; row 8 is `open` | `test_LIST_1_row_fields` | I | READY |
| TC-LIST-07 | NFR-1 | S10, `--today 2026-09-24` | rows 6 and 2 are overdue; 8 is open | `test_LIST_1_row_fields` | I | READY |
| TC-LIST-08 | NFR-1 | S10, `--today 2026-10-10` | overdue rows are 6, 2, 8, 7, 9 (in that order) | `test_LIST_1_row_fields` | I | READY |
| TC-LIST-09 | OWN-7 | S10 | row 4's owner shows `(unassigned)`; row 5's owner shows `Everyone` | `test_OWN_7_unassigned_label` | I | READY |
| TC-LIST-10 | OWN-7 | S10 | row 6's owner label is visibly marked as ambiguous and names both candidates, e.g. `Priya (ambiguous: Priya Nair \| Priya Shah)` | `test_OWN_7_unassigned_label` | I | READY |
| TC-LIST-11 | LIST-4 | a row with a 500-character task | the whole 500 characters appear; no `...` or `…` is added | `test_LIST_1_row_fields` | I | READY |

## B. Filters — LIST-2, OWN-8

| ID | Req | Command (S10, today 2026-10-01) | Then: ids in output order | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-LIST-12 | LIST-2 | `--status overdue` | `6, 2, 8` | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-13 | LIST-2 | `--status open` | `7, 9, 3, 4, 5, 10` | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-14 | LIST-2 | `--status done` | `1` | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-15 | LIST-2 | `--due-before 2026-10-09` | `1, 6, 2, 8` (7 and 9 are due exactly that day, so excluded) | `test_LIST_2_due_before_is_strict_and_excludes_null` | I | READY |
| TC-LIST-16 | LIST-2 | `--due-before 2026-09-21` | `1` (row 6 is due that day: excluded) | `test_LIST_2_due_before_is_strict_and_excludes_null` | I | READY |
| TC-LIST-17 | LIST-2 | `--due-before 2026-09-11` | no rows (row 1 is due exactly that day) | `test_LIST_2_due_before_is_strict_and_excludes_null` | I | READY |
| TC-LIST-18 | LIST-2 | `--due-before 2099-01-01` | `1, 6, 2, 8, 7, 9`: rows 3, 4, 5, 10 have no due date and are never included | `test_LIST_2_due_before_is_strict_and_excludes_null` | I | READY |
| TC-LIST-19 | LIST-2 | `--status overdue --due-before 2026-09-25` | `6, 2` | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-20 | LIST-2 | `--status open --due-before 2026-10-09` | no rows | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-21 | OWN-8 | `--owner Sam` and `--owner sam` and `--owner SAM` | `3` each | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-22 | OWN-8 | `--owner "Priya Shah"` | `8` (and `6` too if OI 2 is answered "include") | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-23 | OWN-8 | `--owner "Priya Nair"` | `1` (and `6` too if OI 2 is answered "include") | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-24 | OWN-8 | `--owner "Priya Nair" --status done` | `1` | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-25 | OWN-8 | `--owner Karan --due-before 2026-10-09` | no rows (Karan's one item is due that day) | `test_LIST_2_filters_and_combine` | I | READY |
| TC-LIST-26 | OWN-8 | `--owner Priya` | exit 2; stdout empty; stderr lists `Priya Nair` and `Priya Shah` and says to use the full name | `test_OWN_8_owner_filter_ambiguous_exit_2` | I | READY |
| TC-LIST-27 | OWN-8 | `--owner Priya` with `--status open` | still exit 2 (no union, no silent pick) | `test_OWN_8_owner_filter_ambiguous_exit_2` | I | READY |
| TC-LIST-28 | OWN-8 | `--owner Zed` (nobody) | proposed: exit 1; stderr says no such person | `test_OWN_8_owner_filter_ambiguous_exit_2` | I | READY |

## C. Validation and empty results — LIST-5

| ID | Req | Command | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-LIST-29 | LIST-5 | `--status bogus` | exit 2; stderr names the bad value and the allowed values `open, done, overdue`; stdout empty | `test_LIST_5_invalid_status_and_date_exit_2` | I | READY |
| TC-LIST-30 | LIST-5 | `--due-before` with each of `2026-13-01`, `01/10/2026`, `tomorrow`, `""` | exit 2; stderr says the format is `YYYY-MM-DD` | `test_LIST_5_invalid_status_and_date_exit_2` | I | READY |
| TC-LIST-31 | LIST-5 | `--due-before` with no value | exit 2 | `test_LIST_5_invalid_status_and_date_exit_2` | I | READY |
| TC-LIST-32 | LIST-5 | S10, `--due-before 2026-09-11` (matches nothing) | exit 0; the message `No items match the given filters.` | `test_LIST_5_no_match_message_exit_0` | I | READY |
| TC-LIST-33 | LIST-5 | an empty store, no filters | exit 0; the message `No items found. Run actiontrack ingest <folder> first.` | `test_LIST_5_no_match_message_exit_0` | I | READY |
| TC-LIST-34 | LIST-5 | the two messages above | printed on stdout (they are the result) | `test_LIST_5_no_match_message_exit_0` | I | READY |
| TC-LIST-35 | LIST-6 | S10, `--due-before 2026-09-11 --json` | stdout is exactly `[]`; exit 0 | `test_LIST_5_no_match_message_exit_0` | I | READY |

## D. Sorting — LIST-3

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-LIST-36 | LIST-3 | S10 | order `1, 6, 2, 8, 7, 9, 3, 4, 5, 10` | `test_LIST_3_sort_nulls_last_then_id` | I | READY |
| TC-LIST-37 | LIST-3 | the 10 rows inserted in each of 20 shuffled orders (fixed seeds) | the same output every time | `test_LIST_3_sort_nulls_last_then_id` | I | READY |
| TC-LIST-38 | LIST-3 | rows 7 and 9 (same due 2026-10-09) | 7 before 9 (tie broken by id) | `test_LIST_3_sort_nulls_last_then_id` | I | READY |
| TC-LIST-39 | LIST-3 | S10 | every row with a due date comes before every row without one | `test_LIST_3_sort_nulls_last_then_id` | I | READY |
| TC-LIST-40 | LIST-3 | S10 with `--status open` | `7, 9, 3, 4, 5, 10` (the same rule under a filter) | `test_LIST_3_sort_nulls_last_then_id` | I | READY |

## E. Every row is printed — LIST-4

This group is the regression test for the pagination bug described in `notes/2026-09-15-quote-portal-weekly.md`.

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-LIST-41 | LIST-4 | a store of 200 items | 200 data lines; every id from 1 to 200 appears exactly once | `test_LIST_4_prints_more_than_50_rows` | I | READY |
| TC-LIST-42 | LIST-4 | stores of exactly 50, 51 and 1,000 items | 50, 51 and 1,000 data lines | `test_LIST_4_prints_more_than_50_rows` | I | READY |
| TC-LIST-43 | LIST-4 | the 200-item store with `--json` | an array of length 200 | `test_LIST_4_prints_more_than_50_rows` | I | READY |
| TC-LIST-44 | LIST-4 | the 200-item store with a filter that matches 120 of them | 120 lines | `test_LIST_4_prints_more_than_50_rows` | I | READY |
| TC-LIST-45 | LIST-4 | the `listing` and `store` source | no `LIMIT`, `OFFSET`, `[:50]` or similar paging in any query or slice (an audit run first on a synthetic bad file to prove it fails) | `test_LIST_4_prints_more_than_50_rows` | S | READY |

## F. JSON — LIST-6

The shape below is proposed.

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-LIST-46 | LIST-6 | S10 with `--json` | stdout is one valid JSON array (`json.loads` succeeds) and nothing else; exit 0 | `test_LIST_6_json_matches_text_rows` | I | READY |
| TC-LIST-47 | LIST-6 | each object | has exactly the keys `id`, `status`, `owner`, `owner_kind`, `candidates`, `task`, `due`, `sources` | `test_LIST_6_json_matches_text_rows` | I | READY |
| TC-LIST-48 | LIST-6 | row 1 | `{"id": 1, "status": "done", "owner": "Priya Nair", "owner_kind": "person", "candidates": [], "task": "send revised quote to Acme", "due": "2026-09-11", "sources": [{"file": "2026-09-01-quote-portal-kickoff.md", "line": 9, "meeting_date": "2026-09-01"}, {"file": "2026-09-08-quote-portal-weekly.md", "line": 9, "meeting_date": "2026-09-08"}]}` | `test_LIST_6_json_matches_text_rows` | I | READY |
| TC-LIST-49 | LIST-6 | row 4 | `owner` is `null`, `owner_kind` is `"unassigned"`, `due` is `null` | `test_LIST_6_json_matches_text_rows` | I | READY |
| TC-LIST-50 | LIST-6 | row 5 | `owner` is `"Everyone"`, `owner_kind` is `"group"` | `test_LIST_6_json_matches_text_rows` | I | READY |
| TC-LIST-51 | LIST-6 | row 6 | `owner` is `null`, `owner_kind` is `"ambiguous"`, `candidates` is `["Priya Nair", "Priya Shah"]` | `test_LIST_6_json_matches_text_rows` | I | READY |
| TC-LIST-52 | LIST-6 | every filter combination of TC-LIST-12 to 25 | the JSON rows have the same ids, the same order and the same statuses as the text rows | `test_LIST_6_json_matches_text_rows` | I | READY |

## G. Golden corpus — LIST-1..6, OWN-7, OWN-8 (requirements §12 rows)

The real `notes/` is ingested into a temporary store; today is **2026-10-15**. Counts come from the verified analysis of the corpus (97 items, 13 done).

| ID | Req | Command | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-LIST-53 | LIST-4 | `list` | 97 data lines; ids 1 to 97, each exactly once (more than 50 rows, all printed) | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-54 | OWN-7 | `list` | `(unassigned)` appears in exactly 2 rows (`Someone to update the CRM notes`, `TBD to write the design-system changelog`); `Everyone` in 2 rows and `Team` in 1; 7 rows are marked ambiguous | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-55 | LIST-2 | `list --status done` | 13 rows | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-56 | STAT-1 | the three statuses | the done, open and overdue counts add up to 97 and no row has two statuses | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-57 | STAT-1 | every `overdue` row | not done, and its due date is before 2026-10-15 | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-58 | STAT-1 | every `open` row | not done, and its due is missing or on/after 2026-10-15 | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-59 | OWN-8 | `list --owner "<name>"` | rows (done): Meera Iyer 10 (2), Sam Okafor 14 (1), Karan Joshi 13 (3), Lena Fischer 11 (1), Priya Nair 6 (2), Priya Shah 9 (1), Rahul Mehta 6 (2), Rahul Verma 7 (0) | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-60 | OWN-8 | `list --owner "Anita Desai"` | 9 rows (1 done) when `@anita:` resolves to Anita Desai; 8 rows otherwise | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-61 | OWN-8 | `list --owner Priya` and `list --owner Rahul` | exit 2 each, candidates listed | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-62 | LIST-2 | `list --owner "Meera Iyer" --status overdue` | 6 rows, due 2026-09-18, 10-03, 10-07, 10-09, 10-13, 10-14 in that order | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-63 | LIST-2 | `list --owner "Meera Iyer" --status open` | 2 rows, both without a due date | `test_LIST_golden_corpus` | G | READY |
| TC-LIST-64 | LIST-6 | `list --json` | 97 objects; the JSON statuses match the text statuses row for row | `test_LIST_golden_corpus` | G | READY |

## Coverage

| Requirement | Cases |
|---|---|
| LIST-1 | TC-LIST-01 to 04, 11 |
| LIST-2 | TC-LIST-12 to 25, 55, 62, 63 |
| LIST-3 | TC-LIST-36 to 40 |
| LIST-4 | TC-LIST-11, 41 to 45, 53 |
| LIST-5 | TC-LIST-29 to 35 |
| LIST-6 | TC-LIST-46 to 52, 64 |
| OWN-7 | TC-LIST-09, 10, 54 |
| OWN-8 | TC-LIST-21 to 28, 59 to 61 |
| STAT-1, NFR-1 | TC-LIST-04 to 08, 56 to 58 |
