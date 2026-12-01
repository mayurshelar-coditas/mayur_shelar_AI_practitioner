# `parser` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | PARSE-1..6 ([requirements.md](../../../requirements.md) §5 "Recognising items") |

## How to read this file

- **ID** `TC-PARSE-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** U unit · G golden (reads the real `notes/`).
- **Status:** `READY` can be implemented once `PARSE-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer and must not be implemented until confirmed.
- Warning codes (`unclosed-fence`, `unclosed-comment`) are proposed names; the final names go in `design.md`. A test asserts the code and that the text names the line.
- Input is note text. `\n` marks a line break; line numbers are 1-based and count every line of the text. Output is a list of items, each with: **line**, **kind** (`checkbox`, `table`, `action`), **checked**, **owner phrase**, **task**, **due phrase**, **raw line**.
- **Due and task fields follow the proposed answer to OI 3**: the task text excludes the due phrase, and the due phrase excludes the separator word (`Friday`, not `by Friday`). Every case whose Then shows a task or due phrase for a line with a due phrase is therefore `BLOCKED(OI 3)`. Owner phrase, kind, checked and line are READY.

## A. Checkbox markers and state — PARSE-1, PARSE-6

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-PARSE-01 | PARSE-1 | `- [ ] Sam to share the VPN guide` | 1 item, kind `checkbox`, checked false, line 1, owner phrase `Sam`, task `share the VPN guide`, due `None` | `test_PARSE_1_marker_variants` | U | READY |
| TC-PARSE-02 | PARSE-1 | `- [x] Rahul to set up the staging environment` | checked true | `test_PARSE_6_checked_state` | U | READY |
| TC-PARSE-03 | PARSE-1 | `- [X] Karan to approve the Q4 cloud spend` (capital X) | checked true | `test_PARSE_6_checked_state` | U | READY |
| TC-PARSE-04 | PARSE-1 | `* [ ] Sam to cut cloud costs` | 1 item, open | `test_PARSE_1_marker_variants` | U | READY |
| TC-PARSE-05 | PARSE-1 | `+ [ ] Meera to share the forecast` | 1 item, open | `test_PARSE_1_marker_variants` | U | READY |
| TC-PARSE-06 | PARSE-1 | `* [x] Sam to cut costs` and `+ [X] Meera to share it` | both checked | `test_PARSE_6_checked_state` | U | READY |
| TC-PARSE-07 | PARSE-1 | each of: `[ ] Sam to x` (no marker), `1. [ ] Sam to x` (ordered list), `- [] Sam to x` (no space in box), `- [y] Sam to x`, `- [-] Sam to x`, `-[ ] Sam to x` | 0 items | `test_PARSE_1_marker_variants` | U | READY |
| TC-PARSE-08 | PARSE-1 | `- [ ] Sam to x` indented 2 spaces, then 4 spaces, then one tab | each is an item | `test_PARSE_1_nested_items_are_separate` | U | READY |
| TC-PARSE-09 | PARSE-1 | `- [ ] Meera to finalise targets by Oct 3rd\n  - [ ] Karan to validate targets by Oct 5th` | 2 separate items: lines 1 and 2; the nested one is not part of the parent's task text | `test_PARSE_1_nested_items_are_separate` | U | READY |
| TC-PARSE-10 | PARSE-1 | `## Afternoon: people and process\n- [ ] Priya to own the hiring plan` (heading is not "Action items") | 1 item | `test_PARSE_1_any_heading_any_depth` | U | READY |
| TC-PARSE-11 | PARSE-1 | an item with no heading above it at all (file starts with it) | 1 item | `test_PARSE_1_any_heading_any_depth` | U | READY |
| TC-PARSE-12 | PARSE-1 | the same item text twice on lines 3 and 7 | 2 items with lines 3 and 7 (de-duplication is not the parser's job) | `test_PARSE_1_marker_variants` | U | READY |
| TC-PARSE-13 | PARSE-1 | CRLF text `- [ ] Sam to share the VPN guide\r\n` | owner `Sam`, task `share the VPN guide`; no `\r` in any field; raw line has no `\r` | `test_PARSE_1_marker_variants` | U | READY |
| TC-PARSE-14 | PARSE-6 | the parser output for a checked box | carries only the `checked` flag. The parser attaches no date (the caller attaches the note's meeting date) | `test_PARSE_6_checked_state` | U | READY |

## B. Exclusion zones — PARSE-2

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-PARSE-15 | PARSE-2 | `> - [ ] Karan to refund affected customers by Friday` | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-16 | PARSE-2 | `>> - [ ] Sam to x` (nested quote) and `>- [ ] Sam to x` (no space after `>`) | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-17 | PARSE-2 | ` ``` \n- [ ] Owner to remediate finding by <date>\n``` ` (backtick fence) | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-18 | PARSE-2 | the same inside a `~~~` fence | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-19 | PARSE-2 | a fence with an info string: ` ```md ` … ` ``` ` | 0 items inside | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-20 | PARSE-2 | a `~~~` line inside a backtick fence | it does not close the fence; the lines after it are still excluded until the closing backticks | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-21 | PARSE-2 | `- [ ] Sam to share` on the line right after a closing fence | 1 item (the zone is closed) | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-22 | PARSE-2 | `` `- [ ] Sam to buy tokens` `` (the whole line in inline code) | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-23 | PARSE-2 | ``Use `- [ ] Sam to x` as the template`` (starts with text, not a marker) | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-24 | PARSE-2 | ``- [ ] Sam to write docs, e.g. `- [ ] example` `` | 1 item (the real one, line 1); the inline code is not a second item | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-25 | PARSE-2 | `<!-- - [ ] Sam to buy hardware tokens for everyone by Friday  (cut from the agenda, not agreed) -->` | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-26 | PARSE-2 | `<!--\n- [ ] Sam to hide this\n-->` (multi-line) | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-27 | PARSE-2 | a comment closed, then `- [ ] Sam to share` on the next line | 1 item | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-28 | PARSE-2 | text before a comment opener on the same line: `note <!-- start\n- [ ] Sam to hide\nend -->` | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |
| TC-PARSE-29 | PARSE-2 | a fence opened and never closed, with `- [ ] Sam to x` after it | 0 items after the opener; warning `unclosed-fence` naming the opener's line | `test_PARSE_2_unclosed_zone_warns` | U | READY |
| TC-PARSE-30 | PARSE-2 | a comment opened and never closed, with an item after it | 0 items after the opener; warning `unclosed-comment` naming the opener's line | `test_PARSE_2_unclosed_zone_warns` | U | READY |
| TC-PARSE-31 | PARSE-2 | an item **before** an unclosed fence | that item is still returned | `test_PARSE_2_unclosed_zone_warns` | U | READY |
| TC-PARSE-32 | PARSE-2 | a table row or `ACTION:` line inside a fence, a quote or a comment | 0 items | `test_PARSE_2_blockquote_fence_inline_code_html_comment` | U | READY |

## C. Table rows and `ACTION:` lines — PARSE-4

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-PARSE-33 | PARSE-4 | `\| Owner \| Action \| Due \|\n\|-------\|--------\|-----\|\n\| Anita \| Refresh the brand kit \| 2026-10-09 \|` | 1 item, kind `table`, checked false, line 3, owner phrase `Anita`, task `Refresh the brand kit`, due `2026-10-09`; the header and separator rows are not items | `test_PARSE_4_table_row` | U | READY |
| TC-PARSE-34 | PARSE-4 | the same table with two body rows | 2 items, in order, lines 3 and 4 | `test_PARSE_4_table_row` | U | READY |
| TC-PARSE-35 | PARSE-4 | cells with extra spaces: `\|  Anita  \|  Refresh the brand kit  \|  2026-10-09  \|` | fields trimmed | `test_PARSE_4_table_row` | U | READY |
| TC-PARSE-36 | PARSE-4 | a body row with an empty Due cell | due `None` | `test_PARSE_4_table_row` | U | READY |
| TC-PARSE-37 | PARSE-4 | a table with header `\| Name \| Task \|` | 0 items (only the `Owner \| Action \| Due` header counts) | `test_PARSE_4_table_row` | U | READY |
| TC-PARSE-38 | PARSE-4 | a Due cell holding a phrase such as `by Friday` or `Friday` | the cell text is passed through unchanged as the due phrase | `test_PARSE_4_table_row` | U | READY |
| TC-PARSE-39 | PARSE-4 | `ACTION: Karan to circulate the offsite summary` | 1 item, kind `action`, checked false, line 1, owner `Karan`, task `circulate the offsite summary`, due `None` | `test_PARSE_4_action_line` | U | READY |
| TC-PARSE-40 | PARSE-4 | `ACTION: Karan to circulate the offsite summary tomorrow` | owner `Karan`, task `circulate the offsite summary`, due phrase `tomorrow` | `test_PARSE_4_action_line` | U | READY |
| TC-PARSE-41 | PARSE-4 | `ACTION: update the docs` (no owner) | owner `None`, task `update the docs` | `test_PARSE_4_action_line` | U | READY |
| TC-PARSE-42 | PARSE-4 | `action: Karan to x` and `   ACTION: Karan to x` (lower case; indented) | proposed: lower case is not an item; indented is an item | `test_PARSE_4_action_line` | U | READY |
| TC-PARSE-43 | PARSE-4 | a table row or `ACTION:` item is never marked checked | checked false in every case | `test_PARSE_4_table_row` | U | READY |

## D. Splitting a line — PARSE-3, PARSE-5

`Given` is the text after the marker (`- [ ] `). All rows are table-driven in one test. Rows whose Then shows a task or due phrase are `BLOCKED(OI 3)`; a further blocker is named where it applies.

| ID | Req | Given | Then: owner phrase / task / due phrase | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-PARSE-44 | PARSE-5 | `Priya to send the revised quote to Acme by Friday` | `Priya` / `send the revised quote to Acme` / `Friday` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-45 | PARSE-5 | `Priya N. to send revised quote to Acme — by Friday` | `Priya N.` / `send revised quote to Acme` / `Friday` (em dash plus `by`) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-46 | PARSE-5 | `Rahul to set up the staging environment by 2026-09-08` | `Rahul` / `set up the staging environment` / `2026-09-08` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-47 | PARSE-5 | `Sam to confirm cloud budget with finance` | `Sam` / `confirm cloud budget with finance` / `None` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-48 | PARSE-5 | `Karan to freeze invoice edits from 9 Oct` | `Karan` / `freeze invoice edits` / `9 Oct` (separator `from`) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-49 | PARSE-5 | `Meera to demo the portal to Acme on 2026-10-14` | `Meera` / `demo the portal to Acme` / `2026-10-14` (the owner ends at the **first** ` to `; separator `on`) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-50 | PARSE-5 | `Anita to finalise the welcome-email copy by Wed 16 Sep` | `Anita` / `finalise the welcome-email copy` / `Wed 16 Sep` (a hyphen inside a word is not a separator) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-51 | PARSE-5 | `Sam to propose the on-call rotation by mid-October` | `Sam` / `propose the on-call rotation` / `mid-October` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-52 | PARSE-5 | `Lena to collect 5 customer quotes for the landing page by end of month` | `Lena` / `collect 5 customer quotes for the landing page` / `end of month` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-53 | PARSE-5 | `Karan to book rooms, snacks and a projector by Friday` | `Karan` / `book rooms, snacks and a projector` / `Friday` (a comma inside the task is not a separator) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-54 | PARSE-5 | `Lena (with Priya) to collect user feedback on the prototype by 2026-09-25` | `Lena (with Priya)` / `collect user feedback on the prototype` / `2026-09-25` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-55 | PARSE-5 | `Anita & Rahul to agree on the component API by Wednesday` | `Anita & Rahul` / `agree on the component API` / `Wednesday` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-56 | PARSE-5 | `Everyone to review the prototype before the next review` | `Everyone` / `review the prototype before the next review` / `None` (`before` is not a separator) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-57 | PARSE-5 | `Someone to update the CRM notes` | `Someone` / `update the CRM notes` / `None` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-58 | PARSE-5 | `Sam to share the VPN guide   ` (trailing spaces) | task `share the VPN guide`, trimmed | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-59 | PARSE-5 | `Karan to refund affected customers` | the task keeps its original casing and punctuation exactly | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-60 | PARSE-5 | `Meera to ask Acme for their procurement contact` | `Meera` / `ask Acme for their procurement contact` / `None` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-61 | PARSE-5 | `Lena to pull Acme's usage report for the last 6 months by tomorrow` | `Lena` / `pull Acme's usage report for the last 6 months` / `tomorrow` (apostrophe kept) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-62 | PARSE-5 | the raw line | every item's `raw line` equals the source line exactly (marker, indentation, trailing text) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-63 | PARSE-5 | `Sam to schedule cutover for Saturday 10 Oct` | owner `Sam`; task `schedule cutover for Saturday 10 Oct`; due phrase `None` (D-PARSE-2: `for` is not a separator; the raw text stays in the task) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-64 | PARSE-5 | `Lena to schedule the quarterly business review for November` | owner `Lena`; task `schedule the quarterly business review for November`; due phrase `None` (D-PARSE-2, A6) | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-65 | PARSE-5 | `@anita: audit colour contrast on the dashboard by Mon` | owner phrase `@anita` / task `audit colour contrast on the dashboard` / due `Mon` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-66 | PARSE-5 | `Lena to run the customer survey, results due 15 October` | due phrase `results due 15 October` | `test_PARSE_5_split_table` | U | READY |
| TC-PARSE-67 | PARSE-5 | `Sam to cut cloud costs by 10% — proposal by 2026-10-09` | task `cut cloud costs by 10% — proposal`; due phrase `2026-10-09` | `test_PARSE_5_split_table` | U | READY |

## E. Free-form lines — PARSE-3

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-PARSE-68 | PARSE-3 | `- [ ] Book the venue` (no ` to `) | 1 item, owner phrase `None`, task `Book the venue` | `test_PARSE_3_free_form_line_kept_unowned` | U | READY |
| TC-PARSE-69 | PARSE-3 | `- [ ] Update the wireframes to match the new brand` | the parser proposes a candidate owner phrase; the final result (whole line as task with owner unknown) is fixed once `owners` rejects the candidate | `test_PARSE_3_free_form_line_kept_unowned` | U | READY |
| TC-PARSE-70 | PARSE-3 | a line of only emphasis or punctuation after the box, e.g. `- [ ] ***` | stored as an item with the text as task; nothing is dropped | `test_PARSE_3_free_form_line_kept_unowned` | U | READY |

## F. Robustness — PARSE-1..6

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-PARSE-71 | PARSE-1 | empty text; only blank lines; only prose | 0 items, no warning, no exception | `test_PARSE_1_marker_variants` | U | READY |
| TC-PARSE-72 | PARSE-1 | a note with front matter whose lines look like items (`---\ntags:\n- [ ] x\n---`), metadata end line 4 | 0 items from lines 1 to 4 | `test_PARSE_1_any_heading_any_depth` | U | READY |
| TC-PARSE-73 | PARSE-1 | an item line of 20,000 characters | 1 item; no exception; task is the full text | `test_PARSE_1_marker_variants` | U | READY |
| TC-PARSE-74 | PARSE-1 | line numbers in a note with 50 prose lines before the first item | the item's line is 51 | `test_PARSE_1_marker_variants` | U | READY |

## G. Golden corpus — PARSE-1..6 (requirements §12 rows)

| ID | Req | Fixture | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-PARSE-75 | PARSE-1 | `notes/2026-09-01-quote-portal-kickoff.md` | 4 items on lines 9, 10, 11, 12, all open, owner phrases `Priya`, `Rahul`, `Anita`, `Sam` | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-76 | PARSE-1 | `notes/2026-10-02-finance-sync.md` | 4 items: `[X]` Karan (checked), `*` Sam, `+` Meera, `-` Karan | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-77 | PARSE-1, 4 | `notes/2026-09-30-q4-offsite.md` | 9 items: 7 checkboxes (including the nested Karan item and the `*` and `+` items), 1 table row (owner `Anita`, task `Refresh the brand kit`, due `2026-10-09`), 1 `ACTION:` line (owner `Karan`) | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-78 | PARSE-2 | `notes/2026-09-21-incident-review.md` | 4 items on lines 14 to 17: Sam, Rahul, Priya, Karan. The quoted `Karan to refund affected customers by Friday` (line 9) is absent; `refund affected customers` appears exactly **once** (line 17) | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-79 | PARSE-2 | `notes/2026-10-09-security-review.md` | 4 items (Sam MFA, Rahul patch, Priya incident response, Karan revoke access). No item contains `remediate finding` (code fence) or `hardware tokens` (HTML comment) | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-80 | PARSE-4 | `notes/2026-10-09-security-review.md` | the checked item `Karan to revoke access for the two ex-contractors` has checked true | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-81 | PARSE-1 | every other readable note | item count equals the number of checkbox lines in the file (verified: `…09-02` 2, `…09-03` 4, `…09-08` 4, `…09-09-qa` 2, `…09-10` 4, `…09-14` 4, `…09-15` 4, `…09-16` 2, `…09-17` 4, `…09-18` 5, `…09-22` 4, `…09-23` 2, `…09-24` 4, `…09-25` 2, `…09-28` 4, `…09-29` 4, `…09-30-standup` 2, `…10-01` 4, `…10-03` 2, `…10-05` 4, `…10-06` 4, `…10-07` 2, `…10-08` 4, `…10-10` 3, `…10-12` 4, `…10-13` 4, `…10-14` 4, `untitled` 2) | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-82 | PARSE-1 | the 33 readable files together | 119 items in total (117 checkboxes + 1 table row + 1 `ACTION:` line) | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-83 | PARSE-3 | `notes/2026-09-18-design-review.md`, line `@anita: audit colour contrast…` | the item exists (not dropped) whatever OI 6 decides | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-84 | PARSE-6 | `notes/2026-09-17-billing-migration-sync.md` | `Karan to export last quarter invoices` is checked; the other 3 are open | `test_PARSE_golden_corpus_rows` | G | READY |
| TC-PARSE-85 | PARSE-5 | `Meera to follow up on the demo` (`…10-13`): `on` is followed by words with no date-like word or digit | owner `Meera`; task `follow up on the demo`; due phrase `None`. A separator introduces a due phrase only when what follows contains a digit or a date word (design D-7) | `test_PARSE_5_split_table` | U | READY |

## Coverage

| Requirement | Cases |
|---|---|
| PARSE-1 | TC-PARSE-01 to 14, 71 to 76, 81, 82 |
| PARSE-2 | TC-PARSE-15 to 32, 78, 79 |
| PARSE-3 | TC-PARSE-68 to 70, 83 |
| PARSE-4 | TC-PARSE-33 to 43, 77, 80 |
| PARSE-5 | TC-PARSE-44 to 67, 85 |
| PARSE-6 | TC-PARSE-02, 03, 06, 14, 84 |
