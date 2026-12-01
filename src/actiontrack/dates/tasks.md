# `dates` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | DUE-1..5 |
| **Needs modules** | none (pure) |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **DUE-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **DUE-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 Exact meaning of "more than 6 months before"
    - [x] #2 Does DUE-4 roll-over apply to `mid-<month>` and `end of month`?
    - [x] #3 `Wed 16 Sep` where the weekday does not match
    - [x] #4 Accepted month abbreviations
    - [x] #5 Raw phrase with or without the separator (shared with `parser`)
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **DUE-T1 — Result type and phrase normalisation**
  - Reqs: DUE-1, DUE-3
  - Needs: DUE-T0
  - Do: frozen `Resolved(date, raw, warning)`; a normaliser (case-fold, trim, trailing punctuation, ordinal suffixes) that never changes meaning.
  - Done when: the result stores an ISO date or `None`, never relative text; the raw phrase is always kept.
  - Tests: `test_DUE_3_always_absolute_iso`
  - Evidence: `test_DUE_3_always_absolute_iso` pass in `tests/test_dates.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUE-T2 — Absolute and day-month phrases, year handling**
  - Reqs: DUE-2 (rows 1–2, table `Due`), DUE-4
  - Needs: DUE-T1
  - Do: `2026-09-08`; `10 Sep`, `15 October`, `Oct 3rd`, `Wed 16 Sep`, `from 9 Oct`; year from the meeting date; roll to next year when more than 6 months before (definition from T0 #1).
  - Done when: boundary tests pass (exactly 6 months, one day over); impossible dates such as `31 Feb` give `None` plus a warning, never an exception.
  - Tests: `test_DUE_2_phrase_table`, `test_DUE_4_year_roll_over`
  - Evidence: `test_DUE_2_phrase_table`, `test_DUE_4_year_roll_over` pass in `tests/test_dates.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUE-T3 — Weekday and day-offset phrases**
  - Reqs: DUE-2 (weekday, tomorrow, EOD, today, next weekday)
  - Needs: DUE-T1
  - Do: `Friday`/`Wed`/`Mon` (first such weekday strictly after the meeting); `tomorrow`, `EOD tomorrow` (+1); `EOD`, `today` (same day); `next Tuesday` (that weekday in the following Mon–Sun week).
  - Done when: with meeting 2026-09-08 (Tuesday): `Friday` gives 2026-09-11, `Tuesday` gives 2026-09-15, `next Tuesday` gives 2026-09-15, `tomorrow` gives 2026-09-09.
  - Tests: `test_DUE_2_weekday_strictly_after`, `test_DUE_2_next_weekday_means_following_calendar_week`
  - Evidence: `test_DUE_2_weekday_strictly_after`, `test_DUE_2_next_weekday_means_following_calendar_week` pass in `tests/test_dates.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUE-T4 — Calendar-relative phrases**
  - Reqs: DUE-2 (end of next week, mid-month, end of month)
  - Needs: DUE-T2
  - Do: `end of next week` (Friday of the following week), `mid-October` (15th), `end of month` (last day, including February and leap years).
  - Done when: with meeting 2026-09-08: 2026-09-18, 2026-10-15, 2026-09-30; month-end and leap-year cases pass.
  - Tests: `test_DUE_2_phrase_table` (extended rows)
  - Evidence: `test_DUE_2_phrase_table` (extended rows) pass in `tests/test_dates.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUE-T5 — Unknown phrases and missing anchor**
  - Reqs: DUE-5
  - Needs: DUE-T3, DUE-T4
  - Do: unrecognised phrase (`for November`) gives `None`, keeps the raw phrase, returns a warning; relative phrase with unknown meeting date gives `None` plus a warning; an absolute full date still resolves without an anchor.
  - Done when: nothing is ever guessed; partial matches are rejected.
  - Tests: `test_DUE_5_unrecognised_is_null_with_warning`, `test_DUE_5_relative_without_anchor_is_null`, `test_DUE_5_absolute_without_anchor_resolves`
  - Evidence: `test_DUE_5_unrecognised_is_null_with_warning`, `test_DUE_5_relative_without_anchor_is_null`, `test_DUE_5_absolute_without_anchor_resolves` pass in `tests/test_dates.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUE-T6 — Corpus coverage guard**
  - Reqs: DUE-2, DUE-5
  - Needs: DUE-T5, PARSE-T5
  - Do: a test that extracts every due phrase from the real `notes/` (via `parser`) and asserts each is either a row in the phrase table or an expected-unresolved entry.
  - Done when: adding a note with a new phrase fails the test until a table row is added first.
  - Tests: `test_DUE_corpus_phrases_all_have_table_rows`
  - Evidence: `test_DUE_corpus_phrases_all_have_table_rows` pass in `tests/test_dates.py`; the full suite is green (549 passed, 2026-12-01).

## Coverage

| Requirement | Tasks |
|---|---|
| DUE-1 | DUE-T1 |
| DUE-2 | DUE-T2, T3, T4, T6 |
| DUE-3 | DUE-T1 |
| DUE-4 | DUE-T2 |
| DUE-5 | DUE-T5, T6 |
| DUE-6 | see `dedup` |
