# `status` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | STAT-1, STAT-2, NFR-1 |
| **Needs modules** | none (build early) |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **STAT-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **STAT-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 Precedence of `--today` over `ACTIONTRACK_TODAY` (shared with `cli`)
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **STAT-T1 — Clock and today parsing**
  - Reqs: STAT-2, NFR-1
  - Needs: STAT-T0
  - Do: `Clock` interface with `today()`; `SystemClock`; `FixedClock`; `parse_today(text)` that accepts only `YYYY-MM-DD` and raises a typed error otherwise.
  - Done when: `SystemClock` is the only code reading the system date; invalid text raises the typed error (the CLI maps it to exit 2).
  - Tests: `test_STAT_2_parse_today_valid_and_invalid`
  - Evidence: `test_STAT_2_parse_today_valid_and_invalid` pass in `tests/test_status.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **STAT-T2 — Derive status**
  - Reqs: STAT-1
  - Needs: STAT-T1
  - Do: `derive_status(done, due, today)` returning `done`, `open` or `overdue`, using the truth table in the spec.
  - Done when: all truth-table rows pass; `done` beats `overdue`; due-today is `open`; no due date is never overdue; `overdue` is never persisted anywhere.
  - Tests: `test_STAT_1_truth_table`, `test_STAT_1_due_today_is_open`, `test_STAT_1_no_due_never_overdue`, `test_STAT_1_done_beats_overdue`
  - Evidence: `test_STAT_1_truth_table`, `test_STAT_1_due_today_is_open`, `test_STAT_1_no_due_never_overdue`, `test_STAT_1_done_beats_overdue` pass in `tests/test_status.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **STAT-T3 — Days overdue**
  - Reqs: STAT-1, FUP-2 (consumer)
  - Needs: STAT-T2
  - Do: `days_overdue(due, today)`; for a due date not before today it must not return a misleading number (decide: raise or return 0, per spec wording, and document it).
  - Done when: month and year boundaries are covered.
  - Tests: `test_STAT_1_days_overdue`
  - Evidence: `test_STAT_1_days_overdue` pass in `tests/test_status.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **STAT-T4 — Static audit: system clock only here**
  - Reqs: NFR-1
  - Needs: STAT-T1
  - Do: a test that scans `src/` and fails on `date.today(`, `datetime.now(`, `datetime.today(`, `time.time(` outside `status`.
  - Done when: the test passes now and fails when a violation is added (prove it once with a temporary file, then remove it).
  - Tests: `test_NFR_1_no_system_clock_outside_status`
  - Evidence: `test_NFR_1_no_system_clock_outside_status` pass in `tests/test_status.py`; the full suite is green (549 passed, 2026-12-01).

- [ ] **STAT-T5 — Env and flag wiring test**
  - Reqs: STAT-2
  - Needs: STAT-T1, CLI-T2
  - Do: a test that drives `--today` and `ACTIONTRACK_TODAY` through the CLI.
  - Done when: precedence matches the answer to T0 #1.
  - Tests: `test_STAT_2_env_and_flag`
  - Evidence: _pending_ (waits for CLI-T2: the flag and env tests go through the CLI)

## Coverage

| Requirement | Tasks |
|---|---|
| STAT-1 | STAT-T2, T3 |
| STAT-2 | STAT-T1, T5 |
| NFR-1 | STAT-T1, T4 |
