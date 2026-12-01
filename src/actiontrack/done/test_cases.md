# `done` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | DONE-1, DONE-2, STAT-3 ([requirements.md](../../../requirements.md) §9, §7) |

## How to read this file

- **ID** `TC-DONE-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** I integration (through the command on a seeded store) · G golden (the real corpus).
- **Status:** `READY` can be implemented once `DONE-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer.
- The seeded store is **S10** from [`listing/test_cases.md`](../listing/test_cases.md). The clock is fixed at **2026-12-01** unless a case says otherwise. In S10, item 1 is done through a note; items 2 to 10 are not done.
- The message texts are proposed (final in `design.md`): `Marked item N as done.` and `Item N is already done.`. Tests assert the id in the text and the stream, not the whole sentence.
- "Unchanged dump" means every row of every table is identical to a dump taken before the command.

## A. Marking an item — DONE-1

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DONE-01 | DONE-1 | S10, item 2 open | `done 2` | exit 0; stdout says item 2 was marked done; the store holds item 2 as done, marked manual, `done_at = 2026-12-01` | `test_DONE_1_marks_done_and_records_date` | I | READY |
| TC-DONE-02 | DONE-1 | after TC-DONE-01 | `list --status done` | the list includes item 2 | `test_DONE_1_marks_done_and_records_date` | I | READY |
| TC-DONE-03 | DONE-1 | the clock fixed at 2000-01-01 | `done 2` | `done_at = 2000-01-01`: the date comes from the injected clock, never the system clock | `test_DONE_1_marks_done_and_records_date` | I | READY |
| TC-DONE-04 | DONE-1 | items 4 (unassigned), 5 (group), 6 (ambiguous) | `done 4`, `done 5`, `done 6` | each exits 0 and is done | `test_DONE_1_marks_done_and_records_date` | I | READY |
| TC-DONE-05 | DONE-1 | any `done` | the dump after, compared to the dump before | exactly one item row differs (done flag, done date, manual flag); task, due, owner and sources are unchanged | `test_DONE_1_marks_done_and_records_date` | I | READY |
| TC-DONE-06 | DONE-1 | the stored done date | read the raw column | ISO text `YYYY-MM-DD` with no time part | `test_DONE_1_marks_done_and_records_date` | I | BLOCKED(OI 1) |

## B. Already done — DONE-1

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DONE-07 | DONE-1 | item 1 is done through a note | `done 1` | exit 0; stdout says item 1 is already done; unchanged dump (`manual` stays false) | `test_DONE_1_already_done_is_noop_exit_0` | I | READY |
| TC-DONE-08 | DONE-1 | `done 2` run on 2026-12-01 | `done 2 --today 2026-12-05` | exit 0, "already done"; `done_at` is still 2026-12-01 | `test_DONE_1_does_not_overwrite_original_date` | I | READY |
| TC-DONE-09 | DONE-1 | `done 2` run five times | the dump after the first run versus after the fifth | identical | `test_DONE_1_does_not_overwrite_original_date` | I | READY |

## C. Unknown id — DONE-2

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DONE-10 | DONE-2 | S10 | `done 999` | exit 1; stderr contains `999` and says to run `actiontrack list` to see ids; stdout empty; unchanged dump | `test_DONE_2_unknown_id_exit_1_names_id` | I | READY |
| TC-DONE-11 | DONE-2 | S10 | `done 0` | exit 1 and names `0` (a valid integer that matches no item) | `test_DONE_2_unknown_id_exit_1_names_id` | I | READY |
| TC-DONE-12 | DONE-2 | an empty store | `done 1` | exit 1 and names `1`; the hint also says to run `ingest` first | `test_DONE_2_unknown_id_exit_1_names_id` | I | READY |

## D. Usage errors — NFR-3

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DONE-13 | NFR-3 | S10 | `done abc`, `done 1.5`, `done 2x`, `done ""` | exit 2 each; stderr gives a usage message; unchanged dump | `test_done_non_integer_id_exit_2` | I | READY |
| TC-DONE-14 | NFR-3 | S10 | `done` (no id) and `done 1 2` (two ids) | exit 2 each | `test_done_non_integer_id_exit_2` | I | READY |
| TC-DONE-15 | NFR-3 | S10 | `done 2 --bogus` | exit 2 | `test_done_non_integer_id_exit_2` | I | READY |

## E. Independence of fan-out items — DONE-1, OWN-6

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DONE-16 | OWN-6 | ingest of the line `- [ ] Anita & Rahul to agree on the component API by Wednesday` (attendees Anita Desai, Rahul Mehta) gives two items, A (Anita Desai) and R (Rahul Mehta) | `done <A>` | A is done; R is still open; R's due, task and group reference are unchanged | `test_done_fanout_items_are_independent` | I | READY |
| TC-DONE-17 | OWN-6 | the same store | `done <R>` after `done <A>` | both are done, each with its own done record | `test_done_fanout_items_are_independent` | I | READY |
| TC-DONE-18 | OWN-6 | the real corpus ingested | `done` on the Anita Desai half of `…09-18`'s fan-out | Rahul Mehta's half stays open | `test_done_fanout_items_are_independent` | G | READY |

## F. A manual done survives re-ingest — STAT-3

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DONE-19 | STAT-3 | the corpus ingested; the open item `Priya Nair, prepare the renewal one-pager` (looked up by `list --owner "Priya Nair"`) marked done on 2026-12-01 | `ingest` again, unchanged notes | the item is still done; `done_at` still 2026-12-01; ids unchanged | `test_STAT_3_manual_done_survives_reingest` | G | READY |
| TC-DONE-20 | STAT-3 | the same item, whose notes still show the box unchecked | `ingest` ten more times | still done every time | `test_STAT_3_manual_done_survives_reingest` | G | READY |
| TC-DONE-21 | STAT-3 | the same item; a note is edited to add one more unchecked mention of it | `ingest` | still done; the new mention is added as a source | `test_STAT_3_manual_done_survives_reingest` | G | READY |
| TC-DONE-22 | STAT-3 | the same item | `ingest --dry-run` | the report is printed; the item is untouched | `test_STAT_3_manual_done_survives_reingest` | G | READY |

## G. There is no way back — STAT-3, requirements §2

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DONE-23 | STAT-3 | S10 with item 2 marked done | `undone 2`, `reopen 2`, `done 2 --undo` | exit 2 each (unknown command or flag); item 2 stays done | `test_done_non_integer_id_exit_2` | I | READY |
| TC-DONE-24 | STAT-3 | the whole `done` source | no code path writes `done = false` for an item (static scan of the `done` module and its `store` call) | `test_STAT_3_manual_done_survives_reingest` | I | READY |

## H. Module shape — A-1, A-5

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-DONE-25 | A-5 | the `done` source | contains no SQL and imports neither `sqlite3` nor anything outside the allowed list (`store`, `status`) | `test_DONE_1_marks_done_and_records_date` | I | READY |

## Coverage

| Requirement | Cases |
|---|---|
| DONE-1 | TC-DONE-01 to 09, 16, 17 |
| DONE-2 | TC-DONE-10 to 12 |
| STAT-3 | TC-DONE-19 to 24 |
| OWN-6 | TC-DONE-16 to 18 |
| NFR-3 | TC-DONE-13 to 15 |
