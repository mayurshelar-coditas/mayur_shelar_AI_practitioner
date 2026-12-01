# `ingest` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | ING-1..8, OWN-6, OWN-7, NFR-7 ([requirements.md](../../../requirements.md) §5) |

## How to read this file

- **ID** `TC-ING-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** I integration (temporary folders and stores) · G golden (the real `notes/`, copied to a temporary folder) · S slow (marked `slow`).
- **Status:** `READY` can be implemented once `ING-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in this module's spec unless another module is named; the value shown is the *proposed* answer.
- `make_folder({name: text})` builds a temporary folder. `corpus` means a temporary copy of the real `notes/` (the original is never touched, T-4). `store` is a fresh store in a temporary directory.
- Warning codes are proposed names; the final names go in `design.md`. A skip warning is written to stderr as `warning: skipped <filename>: <reason>` (proposed text; the tests assert the filename and the reason word).

## A. Collecting files — ING-1

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-ING-01 | ING-1 | a folder with `a.md`, `b.txt`, `c` (no extension), `d.markdown`, `e.md.bak` | only `a.md` is read; the report shows 4 ignored files | `test_ING_1_ignores_non_md_and_counts_them` | I | READY |
| TC-ING-02 | ING-1 | a folder with `a.md` and a subfolder `sub/x.md` | only `a.md` is read; `sub/x.md` is never opened; the subfolder counts as neither read nor ignored (no recursion, Q5) | `test_ING_1_ignores_non_md_and_counts_them` | I | READY |
| TC-ING-03 | ING-1 | `corpus` | 36 files in the folder: 33 read, 2 skipped, 1 ignored (`2026-09-19-offsite-draft.txt`) | `test_ING_1_ignores_non_md_and_counts_them` | G | READY |
| TC-ING-04 | ING-1 | `corpus` | no stored item has the task `Book the venue` (the `.txt` decoy) | `test_ING_1_ignores_non_md_and_counts_them` | G | READY |
| TC-ING-05 | ING-1 | a folder with `A.MD` | proposed: read (the extension match is case-insensitive) | `test_ING_1_ignores_non_md_and_counts_them` | I | READY |
| TC-ING-06 | ING-1 | an empty folder; and a folder holding only `a.txt` | exit code 0; every report count is 0 except `ignored` (1 for the second folder); no error | `test_ING_1_ignores_non_md_and_counts_them` | I | READY |

## B. Fatal errors — ING-8

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-ING-07 | ING-8 | a path that does not exist | exit 1; stderr names the path and says to pass an existing directory; stdout is empty | `test_ING_8_missing_folder_exit_1` | I | READY |
| TC-ING-08 | ING-8 | a path that is a regular file | exit 1; the message says it is not a directory | `test_ING_8_missing_folder_exit_1` | I | READY |
| TC-ING-09 | ING-8 | the same missing path with `--dry-run` | exit 1 as well | `test_ING_8_missing_folder_exit_1` | I | READY |
| TC-ING-10 | ING-8 | a missing folder | no store file is created | `test_ING_8_missing_folder_exit_1` | I | READY |

## C. Skipping bad files — ING-2

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-ING-11 | ING-2 | a 0-byte `empty.md` | skipped, reason `empty` | `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` | I | READY |
| TC-ING-12 | ING-2 | `scratch.md` made of PNG bytes (`\x89PNG\r\n\x1a\n` followed by NUL bytes) | skipped, reason `binary` | `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` | I | READY |
| TC-ING-13 | ING-2 | a file whose bytes are `a\x00b` (valid UTF-8 but has a NUL) | skipped, reason `binary` (the NUL check comes first) | `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` | I | READY |
| TC-ING-14 | ING-2 | a file whose bytes are `caf\xe9` (Latin-1, not UTF-8) | skipped, reason `not valid UTF-8` | `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` | I | READY |
| TC-ING-15 | ING-2 | a file with permissions `000` (the test is skipped when run as root or on Windows) | skipped, reason `unreadable` | `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` | I | READY |
| TC-ING-16 | ING-2 | each skip above | one stderr line containing the file name and the reason; exit code stays 0; the report lists the file with its reason | `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` | I | READY |
| TC-ING-17 | ING-2 | a folder with `bad.md` (binary) and `good.md` with one valid item | `good.md`'s item is stored; skipped count 1; the run did not abort | `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` | I | READY |
| TC-ING-18 | ING-2 | `corpus` | exactly `2026-09-09-notes-final-v2.md` (empty) and `scratch.md` (binary) are skipped | `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` | G | READY |
| TC-ING-19 | ING-2 | a valid UTF-8 note that starts with a byte-order mark (`\xef\xbb\xbf# Meeting: X`) | read, not skipped; the title is `X` (the mark does not break the header) | `test_ING_2_skips_empty_binary_invalid_utf8_unreadable` | I | READY |

## D. Order — ING-5

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-ING-20 | ING-5 | `a-later.md` with `Date: 2026-09-10` and `b-earlier.md` with `Date: 2026-09-01` | the processing order is `b-earlier.md`, then `a-later.md` | `test_ING_5_order_is_chronological_not_alphabetical` | I | READY |
| TC-ING-21 | ING-5 | `a-later.md` (2026-09-10): `- [ ] Sam to ship it`; `b-earlier.md` (2026-09-01): `- [x] Sam to ship it` | the merged item is done **and** a `reopened-looking` warning is reported: the later note (a) is unchecked after the earlier (b) was checked. Alphabetical order would give no warning, so this case proves the date order | `test_ING_5_order_is_chronological_not_alphabetical` | I | READY |
| TC-ING-22 | ING-5 | `corpus` | the 33 notes are processed in this order: `2026-09-01-quote-portal-kickoff`, `-09-02-standup`, `-09-03-billing-migration-sync`, `-09-08-quote-portal-weekly`, `-09-09-qa-standup`, `-09-10-acme-renewal-prep`, `-09-14-onboarding-flow-design`, `-09-15-quote-portal-weekly`, `-09-16-standup`, `-09-17-billing-migration-sync`, `-09-18-design-review`, `-09-21-incident-review`, `-09-22-quote-portal-weekly`, `-09-23-standup`, `-09-24-onboarding-flow-design`, `-09-25-qa-sync`, `-09-28-acme-renewal-checkin`, `-09-29-billing-cutover-planning`, `-09-30-q4-offsite`, `-09-30-standup`, `-10-01-quote-portal-weekly`, `-10-02-finance-sync`, `-10-03-sales-pipeline`, `-10-05-onboarding-retro`, `-10-06-quote-portal-weekly`, `-10-07-standup`, `-10-08-billing-go-no-go`, `-10-09-security-review`, `-10-10-sales-weekly`, `-10-12-billing-post-cutover`, `-10-13-quote-portal-weekly`, `-10-14-acme-renewal-wrapup`, then `untitled.md` last | `test_ING_5_order_is_chronological_not_alphabetical` | G | READY |
| TC-ING-23 | ING-5 | two notes both dated 2026-09-30: `q4-offsite.md` and `standup.md` | `q4-offsite.md` first (file-name tie-break); the result never depends on the order the file system lists them (the test lists them in both orders) | `test_ING_5_order_is_chronological_not_alphabetical` | I | READY |
| TC-ING-24 | ING-5 | a note `2026-09-05-x.md` with no `Date:` line, between notes dated 2026-09-01 and 2026-09-10 | it sorts between them: its date comes from the file name (META-2) | `test_ING_5_order_is_chronological_not_alphabetical` | I | READY |
| TC-ING-25 | ING-5 | `zzz.md` dated 2026-09-01 and `aaa.md` with no date at all | `zzz.md` first, `aaa.md` last: a wholly undated note goes last whatever its name | `test_ING_5_order_is_chronological_not_alphabetical` | I | READY |

## E. The pipeline: roster, owners, dates — OWN-2, OWN-6, OWN-7, DUE-1, NFR-1

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-ING-26 | OWN-2 | note A dated 2026-09-01 with no attendees: `- [ ] Sam to prepare the deck`; note B dated 2026-09-02 with `Attendees: Sam Okafor, Anita Desai` | A's item is owned by `Sam Okafor` although A is processed first: the roster is built from **all** notes before any owner is resolved | `test_OWN_7_unowned_and_ambiguous_are_counted` | I | READY |
| TC-ING-27 | OWN-2 | a note with no attendees: `- [ ] Zed to prepare the deck`; the config roster holds `Zed Config` | the owner is `Zed Config` | `test_OWN_7_unowned_and_ambiguous_are_counted` | I | READY |
| TC-ING-28 | OWN-6 | attendees `Anita Desai, Rahul Mehta`; line `- [ ] Anita & Rahul to agree on the component API by Wednesday` (meeting 2026-09-18) | "items found" counts 2 for this one line; the store holds 2 items, owners Anita Desai and Rahul Mehta, both with the same non-null group reference and due 2026-09-23 | `test_OWN_6_fans_out_per_owner` | I | READY |
| TC-ING-29 | OWN-6 | `corpus` | the `Anita & Rahul` line of `…09-18-design-review` yields exactly 2 items (Anita Desai, Rahul Mehta) with one shared group reference | `test_OWN_6_fans_out_per_owner` | G | READY |
| TC-ING-30 | OWN-6 | the line `Lena (with Priya) to collect user feedback on the prototype by 2026-09-25` in `…09-18` | 1 item owned by Lena Fischer with collaborator Priya Nair; no item for Priya | `test_OWN_6_fans_out_per_owner` | G | READY |
| TC-ING-31 | OWN-7 | `- [ ] Someone to update the CRM notes` | stored with owner `NULL`; counted as unowned (1); present in the store | `test_OWN_7_unowned_and_ambiguous_are_counted` | I | READY |
| TC-ING-32 | OWN-7 | `- [ ] Everyone to review the prototype before the next review` | stored with owner kind `group` and name `Everyone`; it is **not** counted as unowned or ambiguous | `test_OWN_7_unowned_and_ambiguous_are_counted` | I | READY |
| TC-ING-33 | OWN-7 | attendees include both Priyas; `- [ ] Priya to sign off the cutover checklist by Monday` | stored with owner kind `ambiguous` and candidates `[Priya Nair, Priya Shah]`; counted as ambiguous (1); not dropped | `test_OWN_7_unowned_and_ambiguous_are_counted` | I | READY |
| TC-ING-34 | NFR-1 | `corpus` ingested with `--today 2026-01-01` into one store and `--today 2030-01-01` into another | the two stores have identical dumps (due dates depend on the meeting date, never on today) | `test_ING_3_second_run_changes_nothing` | G | READY |
| TC-ING-35 | DUE-1 | a note with no header: `- [ ] Priya to send the slides by Friday` (like `untitled.md`) | the item has due `NULL`, raw due phrase `Friday`, a warning `due-needs-meeting-date`; it counts as undated | `test_ING_6_report_has_every_field` | I | READY |
| TC-ING-36 | META-1 | a note with `Date: Tuesday, 14 September 2026` | the `weekday-mismatch` warning appears on stderr and in the report's warning count | `test_ING_6_report_has_every_field` | I | READY |
| TC-ING-37 | PARSE-6 | a note dated 2026-09-15 with `- [x] Priya to send the revised quote to Acme` | the stored item is done with `done_at = 2026-09-15` | `test_ING_4_ticked_box_marks_done` | I | READY |

## F. Idempotency and edits — ING-3, ING-4

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-ING-38 | ING-3 | `corpus` ingested twice into the same store | run 1: `new = 97`; run 2: `new = 0`; the two dumps are identical; ids are 1 to 97 and unchanged | `test_ING_3_second_run_changes_nothing` | G | READY |
| TC-ING-39 | ING-3 | the same, run a third time | still no change | `test_ING_3_second_run_changes_nothing` | G | READY |
| TC-ING-40 | DUP-6 | `corpus` ingested once | ids follow first appearance in processing order: id 1 is Priya Nair's `send the revised quote to Acme` (`…09-01`, line 9), id 2 is Rahul Mehta's `set up the staging environment`, id 3 is Anita Desai's `share first wireframes`, id 4 is Sam Okafor's `confirm cloud budget with finance`, id 5 is Rahul Mehta's `open the repo access request` (`…09-02`) | `test_ING_3_second_run_changes_nothing` | G | READY |
| TC-ING-41 | ING-4 | `corpus`; in `2026-09-30-standup.md` change `- [ ] Priya to share the Q4 roadmap draft by Friday` to `- [x] …`; run again | that one item is now done; `new = 0`; every other row is unchanged; ids unchanged | `test_ING_4_ticked_box_marks_done` | G | READY |
| TC-ING-42 | ING-4 | the same note: change `by Friday` to `by Monday`; run again | the item's due changes from 2026-10-02 to 2026-10-05 (the first Monday after Wednesday 2026-09-30); id unchanged | `test_ING_4_ticked_box_marks_done` | G | READY |
| TC-ING-43 | ING-4 | add a new note with 2 new items; run again | `new = 2`; all earlier rows unchanged | `test_ING_4_ticked_box_marks_done` | G | READY |
| TC-ING-44 | ING-4 | after TC-ING-41, change `[x]` back to `[ ]`; run again | proposed: the item stays done (sticky, A4) | `test_ING_4_ticked_box_marks_done` | G | READY |
| TC-ING-45 | ING-4 | delete one item's line from its note; run again | proposed: the item stays in the store | `test_ING_4_ticked_box_marks_done` | G | READY |
| TC-ING-46 | STAT-3 | `corpus` ingested; `mark_done` on item 2; the corpus ingested again | item 2 is still done (end to end with `done`) | `test_ING_3_second_run_changes_nothing` | G | READY |

## G. The report — ING-6

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-ING-47 | ING-6 | `corpus`, first run | `files read = 33`, `files skipped = 2`, `files ignored (not .md) = 1` | `test_ING_golden_corpus_report` | G | READY |
| TC-ING-48 | ING-6 | the same run | the skipped list shows `2026-09-09-notes-final-v2.md: empty` and `scratch.md: binary` | `test_ING_golden_corpus_report` | G | READY |
| TC-ING-49 | ING-6 | the same run | `items found = 120` (119 parsed items plus 1 extra for the `Anita & Rahul` fan-out) | `test_ING_golden_corpus_report` | G | READY |
| TC-ING-50 | ING-6 | the same run | `new items = 97` and `merged = 23` (occurrences folded into an item that already had one) | `test_ING_golden_corpus_report` | G | READY |
| TC-ING-51 | ING-6 | the same run | `unowned = 2` (`Someone` in `…09-10`, `TBD` in `…09-18`); `ambiguous-owner = 7` | `test_ING_golden_corpus_report` | G | READY |
| TC-ING-52 | ING-6 | the same run | `undated = 2` (the two items of `untitled.md`) | `test_ING_golden_corpus_report` | G | READY |
| TC-ING-53 | ING-6 | the same run | stderr contains these 3 warnings: skipped `2026-09-09-notes-final-v2.md`, skipped `scratch.md`, `date-fallback-filename` for `2026-10-03-sales-pipeline.md` | `test_ING_golden_corpus_report` | G | READY |
| TC-ING-54 | ING-6 | the same run | the report's warnings count equals the number of lines on stderr (the 3 above plus the due warnings that the parser's open items decide, such as `for November` and `untitled.md`'s `Friday`) | `test_ING_golden_corpus_report` | G | READY |
| TC-ING-55 | ING-6 | `corpus`, second run | `new items = 0`; `files read = 33` | `test_ING_golden_corpus_report` | G | READY |
| TC-ING-56 | ING-6 | any run | the report has a labelled line for each of: files read, files skipped, files ignored, items found, new, merged, unowned, ambiguous-owner, undated, warnings. Labels and layout are fixed in `design.md`; the test asserts every label is present exactly once | `test_ING_6_report_has_every_field` | I | READY |
| TC-ING-57 | ING-6 | the empty folder of TC-ING-06 | every count is 0 | `test_ING_6_report_has_every_field` | I | READY |
| TC-ING-58 | NFR-4 | a run with skips and warnings | stdout holds only the report; every warning is on stderr; stdout contains no line starting `warning:` | `test_ING_6_report_has_every_field` | I | READY |
| TC-ING-59 | OWN-7 | `corpus` | the 3 group items (`Everyone` ×2, `Team` ×1) are present in the store. The ING-6 field list has no group count, so they appear in neither *unowned* nor *ambiguous*; the unfiltered `list` is where they stay visible | `test_OWN_7_unowned_and_ambiguous_are_counted` | G | READY |

## H. Dry run — ING-7

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-ING-60 | ING-7 | `corpus`, a store path that does not exist, `--dry-run` | exit 0; stdout is byte-for-byte equal to the stdout of a real run on a fresh store; the store file does **not** exist afterwards | `test_ING_7_dry_run_writes_nothing_and_creates_no_file` | G | READY |
| TC-ING-61 | ING-7 | a store after a real run; a new note with 1 new item added to the folder | `--dry-run` reports `new = 1`; the store's SHA-256 is unchanged; a real run then reports `new = 1` and changes the store | `test_ING_7_dry_run_writes_nothing_and_creates_no_file` | G | READY |
| TC-ING-62 | ING-7 | any `--dry-run` | the directory holding the store has the same file list and modification times before and after (no backup, journal, WAL or temp file) | `test_ING_7_dry_run_writes_nothing_and_creates_no_file` | I | READY |
| TC-ING-63 | ING-7 | `--dry-run` on a folder with a binary file | the skip warning still appears on stderr | `test_ING_7_dry_run_writes_nothing_and_creates_no_file` | I | READY |

## I. Performance — NFR-7

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-ING-64 | NFR-7 | `corpus` (36 files) | one full ingest, timed around the call, takes under 2 seconds | `test_NFR_7_corpus_under_2s` | S | READY |
| TC-ING-65 | NFR-7 | 1,000 generated notes: note *i* (0 to 999) is dated `2026-01-01 + (i mod 365) days`; has 5 attendees rotating through R9; has 5 checkbox lines `<first name> to task-<i mod 200> by Friday` | one full ingest takes under 30 seconds and ends with the same store when run twice | `test_NFR_7_1000_notes_under_30s` | S | READY |

## Coverage

| Requirement | Cases |
|---|---|
| ING-1 | TC-ING-01 to 06 |
| ING-2 | TC-ING-11 to 19 |
| ING-3 | TC-ING-34, 38, 39, 40 |
| ING-4 | TC-ING-37, 41 to 45 |
| ING-5 | TC-ING-20 to 25 |
| ING-6 | TC-ING-47 to 58 |
| ING-7 | TC-ING-60 to 63 |
| ING-8 | TC-ING-07 to 10 |
| OWN-6 | TC-ING-28 to 30 |
| OWN-7 | TC-ING-26, 27, 31 to 33, 59 |
| NFR-7 | TC-ING-64, 65 |
| STAT-3 (end to end) | TC-ING-46 |
