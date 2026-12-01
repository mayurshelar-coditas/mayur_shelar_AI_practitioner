# `parser` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | PARSE-1..6 |
| **Needs modules** | none (pure); uses `metadata` only for the metadata end line |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **PARSE-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **PARSE-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 Where the owner phrase ends (parser proposes, `owners` validates?)
    - [x] #2 Is `for …` a due-phrase candidate (A6, `for November`)?
    - [x] #3 What the stored fields contain (raw phrase with or without the separator; does the task still contain the due phrase)
    - [x] #4 `ACTION:` case and indentation
    - [x] #5 Table `Due` cell passed through unchanged?
    - [x] #6 Lines the separator list does not cover: `@anita:`, bare `tomorrow`, `results due 15 October`, `by 10% — proposal by …`
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **PARSE-T1 — Result types**
  - Reqs: PARSE-1..6
  - Needs: PARSE-T0
  - Do: frozen `RawItem` (line, kind, checked, owner phrase, task, due phrase, raw line) and a structured warning type.
  - Done when: types annotated; no I/O.
  - Tests: covered by the tasks below
  - Evidence: the tests named under **Tests** pass in `tests/test_parser.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **PARSE-T2 — Exclusion-zone tracker**
  - Reqs: PARSE-2
  - Needs: PARSE-T1
  - Do: a small state machine that marks each line as inside or outside a blockquote, a fenced code block (backtick and tilde fences), inline code, or an HTML comment (including multi-line). Unclosed fence or comment: the rest of the file is inside the zone, plus a warning.
  - Done when: lines in a zone are skipped before any checkbox test; one test per zone type plus a multi-line comment and an unclosed fence.
  - Tests: `test_PARSE_2_blockquote_fence_inline_code_html_comment`, `test_PARSE_2_unclosed_zone_warns`
  - Evidence: `test_PARSE_2_blockquote_fence_inline_code_html_comment`, `test_PARSE_2_unclosed_zone_warns` pass in `tests/test_parser.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **PARSE-T3 — Checkbox items**
  - Reqs: PARSE-1, PARSE-6
  - Needs: PARSE-T2
  - Do: recognise `-`, `*`, `+` with `[ ]`, `[x]`, `[X]` at any indentation and under any heading; nested items are separate; record 1-based file line numbers and the checked state.
  - Done when: marker variants and nesting pass; line numbers match the original file.
  - Tests: `test_PARSE_1_marker_variants`, `test_PARSE_1_any_heading_any_depth`, `test_PARSE_1_nested_items_are_separate`, `test_PARSE_6_checked_state`
  - Evidence: `test_PARSE_1_marker_variants`, `test_PARSE_1_any_heading_any_depth`, `test_PARSE_1_nested_items_are_separate`, `test_PARSE_6_checked_state` pass in `tests/test_parser.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **PARSE-T4 — Table rows and `ACTION:` lines**
  - Reqs: PARSE-4
  - Needs: PARSE-T2
  - Do: rows under an `Owner | Action | Due` header (skip the separator row) and `ACTION:` lines, as open items.
  - Done when: both kinds are found with owner, task and due cell; a table without that header yields nothing.
  - Tests: `test_PARSE_4_table_row`, `test_PARSE_4_action_line`
  - Evidence: `test_PARSE_4_table_row`, `test_PARSE_4_action_line` pass in `tests/test_parser.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **PARSE-T5 — Line splitting**
  - Reqs: PARSE-3, PARSE-5
  - Needs: PARSE-T3, PARSE-T4
  - Do: split into owner phrase, task text and optional due phrase using the decisions in T0; the task keeps its full wording; the raw due phrase is kept; free-form lines keep an unknown owner.
  - Done when: a table-driven test covers every separator (`by`, `on`, `from`, `—`, `-`, `,`), dashes or commas inside task text, no due phrase, and free-form text; nothing is dropped.
  - Tests: `test_PARSE_5_split_table`, `test_PARSE_3_free_form_line_kept_unowned`
  - Evidence: `test_PARSE_5_split_table`, `test_PARSE_3_free_form_line_kept_unowned` pass in `tests/test_parser.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **PARSE-T6 — Golden corpus tests**
  - Reqs: PARSE-1..6 (requirements §12 rows)
  - Needs: PARSE-T5
  - Do: run on the real notes: `…10-02-finance-sync`, `…09-30-q4-offsite`, `…09-21-incident-review` (quoted wish), `…10-09-security-review` (code fence, HTML comment), and the `.txt` decoy is not passed in.
  - Done when: every parser row in §12 has a passing test; "Refund affected customers" appears once; no item from the fence or comment; `notes/` is untouched.
  - Tests: `test_PARSE_golden_corpus_rows`
  - Evidence: `test_PARSE_golden_corpus_rows` pass in `tests/test_parser.py`; the full suite is green (549 passed, 2026-12-01).

## Coverage

| Requirement | Tasks |
|---|---|
| PARSE-1 | PARSE-T3, T6 |
| PARSE-2 | PARSE-T2, T6 |
| PARSE-3 | PARSE-T5 |
| PARSE-4 | PARSE-T4, T6 |
| PARSE-5 | PARSE-T5 |
| PARSE-6 | PARSE-T3 |
