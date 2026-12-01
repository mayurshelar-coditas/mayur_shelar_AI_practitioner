# `metadata` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | META-1..5 ([requirements.md](../../../requirements.md) §5 "Metadata") |

## How to read this file

- **ID** `TC-META-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** U unit · G golden (reads the real `notes/`).
- **Status:** `READY` can be implemented once `META-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer.
- Warning codes below (`weekday-mismatch`, `date-fallback-filename`, `date-unknown`) are proposed names; the final names go in `design.md`. A test asserts the code and that the text names the file and the bad value.
- Input is `(filename, text)`. In the tables `\n` marks a line break. "End line" is the 1-based line number of the last line of the metadata block (0 when there is none).

## A. Meeting-date formats — META-1

Filename for these rows is `x.md` unless stated.

| ID | Req | Given (text) | Then (date, source, warnings) | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-META-01 | META-1 | `Date: 2026-09-08` | 2026-09-08, `header`, none | `test_META_1_date_formats` | U | READY |
| TC-META-02 | META-1 | `Date: 9 September 2026` | 2026-09-09, `header`, none | `test_META_1_date_formats` | U | READY |
| TC-META-03 | META-1 | `Date: 1 September 2026` (one-digit day) | 2026-09-01 | `test_META_1_date_formats` | U | READY |
| TC-META-04 | META-1 | `Date: Monday, 14 September 2026` | 2026-09-14, no warning (14 Sep 2026 is a Monday) | `test_META_1_date_formats` | U | READY |
| TC-META-05 | META-1 | `Date: 9 SEPTEMBER 2026` | 2026-09-09 (month names are case-insensitive) | `test_META_1_date_formats` | U | READY |
| TC-META-06 | META-1 | `Date: 2026-09-08   ` (trailing spaces) | 2026-09-08 | `test_META_1_date_formats` | U | READY |
| TC-META-07 | META-1 | front matter `date: 2026-09-16` | 2026-09-16, `header` | `test_META_1_date_formats` | U | READY |
| TC-META-08 | META-1 | front matter `date: 16 September 2026` | 2026-09-16 | `test_META_1_date_formats` | U | READY |
| TC-META-09 | META-1 | `Date: Tuesday, 14 September 2026` (it is a Monday) | 2026-09-14 (the date is trusted), one `weekday-mismatch` warning naming `Tuesday` and the date | `test_META_1_weekday_mismatch_warns_and_trusts_date` | U | READY |
| TC-META-10 | META-1 | `Date: Monday, 15 September 2026` (a Tuesday) | 2026-09-15 (not 14), warning `weekday-mismatch` | `test_META_1_weekday_mismatch_warns_and_trusts_date` | U | READY |
| TC-META-11 | META-1 | `Date: 9 Sep 2026` (abbreviated month) | treated as unparseable → fallback (see C) | `test_META_1_date_formats` | U | READY |

## B. Unparseable dates never raise — META-1, META-2

| ID | Req | Given (text; filename) | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-META-12 | META-2 | `Date: 2026-02-30`; `2026-09-10-x.md` | the header date is impossible, so fallback: 2026-09-10, `filename`, warning `date-fallback-filename` | `test_META_2_filename_fallback_warns` | U | READY |
| TC-META-13 | META-2 | `Date: 2026-13-45`; `x.md` | date `None`, source `unknown`, warning `date-unknown` | `test_META_2_unknown_when_no_filename_date` | U | READY |
| TC-META-14 | META-2 | `Date:` (empty value); `2026-09-05-x.md` | 2026-09-05, `filename`, warning | `test_META_2_filename_fallback_warns` | U | READY |
| TC-META-15 | META-2 | `Date: 31 February 2026`; `x.md` | `None`, `unknown`, warning | `test_META_2_unknown_when_no_filename_date` | U | READY |

## C. Filename fallback and unknown date — META-2, META-5

| ID | Req | Given (text; filename) | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-META-16 | META-2 | `Date: sometime last week`; `2026-10-03-sales-pipeline.md` | 2026-10-03, source `filename`, one warning `date-fallback-filename` naming the file and the bad text | `test_META_2_filename_fallback_warns` | U | READY |
| TC-META-17 | META-2 | `Date: sometime last week`; `notes.md` | `None`, source `unknown`, warning `date-unknown` | `test_META_2_unknown_when_no_filename_date` | U | READY |
| TC-META-18 | META-2 | no `Date:` line at all; `2026-09-05-x.md` | 2026-09-05, `filename`, warning (META-5: "date comes from META-2") | `test_META_2_filename_fallback_warns` | U | READY |
| TC-META-19 | META-2 | `Date: sometime`; `x-2026-09-10.md` (date not at the start) | `None`: only a **leading** `YYYY-MM-DD` counts | `test_META_2_unknown_when_no_filename_date` | U | READY |
| TC-META-20 | META-2 | header date valid `2026-09-08`; filename `2026-09-01-x.md` | the header wins: 2026-09-08, no warning | `test_META_2_filename_fallback_warns` | U | READY |
| TC-META-21 | META-2 | `Date: sometime`; `2026-09-10.md` and `2026-09-10_x.md` | both give 2026-09-10 (leading date, any suffix) | `test_META_2_filename_fallback_warns` | U | READY |

## D. Attendees — META-3

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-META-22 | META-3 | `Attendees: Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer` | the five names, in this order | `test_META_3_header_and_front_matter_attendees_match` | U | READY |
| TC-META-23 | META-3 | front matter `attendees: [Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer]` | the same five names in the same order (equals TC-META-22) | `test_META_3_header_and_front_matter_attendees_match` | U | READY |
| TC-META-24 | META-3 | `Attendees:  Anita Desai ,  Lena Fischer ,` (extra spaces, trailing comma) | `["Anita Desai", "Lena Fischer"]` | `test_META_3_header_and_front_matter_attendees_match` | U | READY |
| TC-META-25 | META-3 | no `Attendees:` line | `[]` | `test_META_3_missing_attendees_is_empty` | U | READY |
| TC-META-26 | META-3 | `Attendees:` with nothing after it | `[]` | `test_META_3_missing_attendees_is_empty` | U | READY |
| TC-META-27 | META-3 | front matter `attendees: []` | `[]` | `test_META_3_missing_attendees_is_empty` | U | READY |
| TC-META-28 | META-3 | front matter with no `attendees:` key | `[]` | `test_META_3_missing_attendees_is_empty` | U | READY |
| TC-META-29 | META-3 | `Attendees: Anita Desai, Anita Desai` | both entries kept as written (de-duplication is the roster's job, not this module's) | `test_META_3_header_and_front_matter_attendees_match` | U | READY |

## E. Title — META-4

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-META-30 | META-4 | `# Meeting: Quote portal kickoff` | `Quote portal kickoff` | `test_META_4_title_both_shapes` | U | READY |
| TC-META-31 | META-4 | front matter `title: Team standup` | `Team standup` | `test_META_4_title_both_shapes` | U | READY |
| TC-META-32 | META-4 | `# Meeting: Incident review: billing double-charge` | the whole text after the first `Meeting:`, colon included | `test_META_4_title_both_shapes` | U | READY |
| TC-META-33 | META-4 | no heading and no `title:` | `None` (no error, no warning) | `test_META_4_title_both_shapes` | U | READY |

## F. Shapes, end line, robustness — META-1..5

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-META-34 | META-1 | front matter `---\ntitle: T\ndate: 2026-09-16\nattendees: [A B]\n---\n` | end line is 5 | `test_META_4_title_both_shapes` | U | READY |
| TC-META-35 | META-1 | header form with `# Meeting:`, `Date:`, `Attendees:` on lines 1 to 3 and a blank line 4 | end line is 3 | `test_META_4_title_both_shapes` | U | READY |
| TC-META-36 | META-5 | text starting with `- [ ] Sam to chase the vendor` (no metadata) | end line 0; nothing is read as metadata | `test_META_5_untitled_note` | U | READY |
| TC-META-37 | META-1 | a `---` on line 7 (a horizontal rule, not at the top) | not front matter; no metadata read from it | `test_META_5_untitled_note` | U | READY |
| TC-META-38 | META-1 | front matter that is never closed (`---` at line 1, no second `---`) | proposed: not treated as front matter, never raises, the whole text is left for the parser | `test_META_5_untitled_note` | U | READY |
| TC-META-39 | META-1 | both a front-matter block and a later `Date:` line in the body | proposed: the front matter wins; the body line is ignored | `test_META_1_date_formats` | U | READY |
| TC-META-40 | META-5 | inputs: empty string, only newlines, `---` alone, 10,000 characters on one line, text with a NUL byte | each returns a result (date `None` or filename date); none raises | `test_META_5_untitled_note` | U | READY |
| TC-META-41 | META-1 | CRLF line endings: `Date: 2026-09-08\r\nAttendees: A B, C D\r\n` | 2026-09-08 and `["A B", "C D"]`; no `\r` in any value | `test_META_1_date_formats` | U | READY |

## G. Golden corpus — META-1..5 (requirements §12 rows)

Each row reads the real file. Expected values were checked against the files.

| ID | Req | Fixture | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-META-42 | META-1, 3, 4 | `notes/2026-09-01-quote-portal-kickoff.md` | 2026-09-01, `header`; title `Quote portal kickoff`; 4 attendees: Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor; end line 3 | `test_META_golden_corpus_rows` | G | READY |
| TC-META-43 | META-1 | `notes/2026-09-09-qa-standup.md` (`Date: 9 September 2026`) | 2026-09-09; title `QA and billing standup`; attendees Rahul Verma, Priya Shah, Karan Joshi | `test_META_golden_corpus_rows` | G | READY |
| TC-META-44 | META-1 | `notes/2026-09-14-onboarding-flow-design.md` (`Monday, 14 September 2026`) | 2026-09-14, no warning | `test_META_golden_corpus_rows` | G | READY |
| TC-META-45 | META-1, 3, 4 | `notes/2026-09-16-standup.md` (front matter) | 2026-09-16; title `Team standup`; attendees Anita Desai, Lena Fischer, Meera Iyer; end line 5 | `test_META_golden_corpus_rows` | G | READY |
| TC-META-46 | META-1, 3 | `notes/2026-09-30-standup.md` (front matter) | 2026-09-30; attendees Priya Nair, Sam Okafor, Karan Joshi | `test_META_golden_corpus_rows` | G | READY |
| TC-META-47 | META-3 | `notes/2026-09-23-standup.md` | 2026-09-23; attendees `[]`; end line 2 | `test_META_golden_corpus_rows` | G | READY |
| TC-META-48 | META-2 | `notes/2026-10-03-sales-pipeline.md` | 2026-10-03, source `filename`, exactly one warning `date-fallback-filename`; attendees Meera Iyer, Lena Fischer | `test_META_golden_corpus_rows` | G | READY |
| TC-META-49 | META-5 | `notes/untitled.md` | date `None`, source `unknown`, attendees `[]`, title `None`, end line 0, one warning `date-unknown` | `test_META_golden_corpus_rows` | G | READY |
| TC-META-50 | META-1 | all 33 readable notes except the two in TC-META-48 and 49 | date equals the leading date of the filename, source `header`, **zero** warnings | `test_META_golden_corpus_rows` | G | READY |
| TC-META-51 | META-5 | the whole corpus | the module returns a result for every one of the 33 readable files and never raises | `test_META_golden_corpus_rows` | G | READY |

## Coverage

| Requirement | Cases |
|---|---|
| META-1 | TC-META-01 to 11, 34, 35, 37 to 39, 41, 43 to 46, 50 |
| META-2 | TC-META-12 to 21, 48 |
| META-3 | TC-META-22 to 29, 42, 45 to 47 |
| META-4 | TC-META-30 to 33, 42, 45 |
| META-5 | TC-META-18, 36, 40, 49, 51 |
