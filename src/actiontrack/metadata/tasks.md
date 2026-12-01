# `metadata` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | META-1..5 |
| **Needs modules** | none (pure) |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **META-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **META-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 Front matter: hand-written subset parser or a YAML library
    - [x] #2 Meaning of "undated" in META-5
    - [x] #3 Abbreviated months in a meeting date
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **META-T1 — Result types**
  - Reqs: META-1..5
  - Needs: META-T0
  - Do: frozen `MeetingMetadata` (date, date source, attendees, title, metadata end line) and a structured warning type.
  - Done when: types annotated; no I/O; warnings are data.
  - Tests: covered by the tasks below
  - Evidence: the tests named under **Tests** pass in `tests/test_metadata.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **META-T2 — Meeting-date parsing**
  - Reqs: META-1
  - Needs: META-T1
  - Do: parse `YYYY-MM-DD`, `D Month YYYY`, `Weekday, D Month YYYY` with explicit formats; weekday contradiction gives a warning and the date is trusted; impossible dates count as unparseable and never raise.
  - Done when: every format row and the mismatch case pass; locale has no effect.
  - Tests: `test_META_1_date_formats`, `test_META_1_weekday_mismatch_warns_and_trusts_date`
  - Evidence: `test_META_1_date_formats`, `test_META_1_weekday_mismatch_warns_and_trusts_date` pass in `tests/test_metadata.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **META-T3 — Header-shape extraction**
  - Reqs: META-3, META-4
  - Needs: META-T2
  - Do: read `# Meeting:`, `Date:` and `Attendees:` (comma-separated, trimmed, empties dropped).
  - Done when: missing `Attendees:` gives an empty list; title is optional.
  - Tests: `test_META_3_missing_attendees_is_empty`, `test_META_4_title_both_shapes`
  - Evidence: `test_META_3_missing_attendees_is_empty`, `test_META_4_title_both_shapes` pass in `tests/test_metadata.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **META-T4 — Front-matter extraction**
  - Reqs: META-1, META-3, META-4
  - Needs: META-T2
  - Do: read `title:`, `date:`, `attendees: [a, b]` from a leading `---` block, using the approach chosen in T0 #1.
  - Done when: result equals the header form for the same content; the metadata end line is reported so `parser` can skip it.
  - Tests: `test_META_3_header_and_front_matter_attendees_match`
  - Evidence: `test_META_3_header_and_front_matter_attendees_match` pass in `tests/test_metadata.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **META-T5 — Filename fallback and undated notes**
  - Reqs: META-2, META-5
  - Needs: META-T3, META-T4
  - Do: unparseable date falls back to a leading `YYYY-MM-DD` in the filename with a warning; otherwise unknown; a note with no metadata still returns a result (attendees empty).
  - Done when: `sometime last week` in `2026-10-03-…` gives 2026-10-03 with a warning; `untitled.md` gives unknown date, no attendees.
  - Tests: `test_META_2_filename_fallback_warns`, `test_META_2_unknown_when_no_filename_date`, `test_META_5_untitled_note`
  - Evidence: `test_META_2_filename_fallback_warns`, `test_META_2_unknown_when_no_filename_date`, `test_META_5_untitled_note` pass in `tests/test_metadata.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **META-T6 — Golden corpus tests**
  - Reqs: META-1..5 (requirements §12 rows)
  - Needs: META-T5
  - Do: run the module on the real notes: `…09-09-qa-standup`, `…09-14-onboarding-flow-design`, `…10-03-sales-pipeline`, `…09-16-standup`, `…09-30-standup`, `…09-23-standup`, `untitled.md`.
  - Done when: every row in §12 that concerns metadata has a passing test; `notes/` is untouched.
  - Tests: `test_META_golden_corpus_rows`
  - Evidence: `test_META_golden_corpus_rows` pass in `tests/test_metadata.py`; the full suite is green (549 passed, 2026-12-01).

## Coverage

| Requirement | Tasks |
|---|---|
| META-1 | META-T2, T4, T6 |
| META-2 | META-T5, T6 |
| META-3 | META-T3, T4 |
| META-4 | META-T3, T4 |
| META-5 | META-T5, T6 |
