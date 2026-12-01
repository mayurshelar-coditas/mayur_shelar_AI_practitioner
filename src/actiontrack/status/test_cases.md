# `status` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | STAT-1, STAT-2, NFR-1 ([requirements.md](../../../requirements.md) §7, §10) |

## How to read this file

- **ID** `TC-STAT-nn` is stable. Never renumber. Use it as the pytest id so a failure points back here.
- **Type:** U unit · I integration · S static audit.
- **Status:** `READY` can be implemented once `STAT-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer and must not be implemented until the user confirms.
- Given/When/Then are exact. The **Test** column is the test function (T-1); one function may cover many cases through `parametrize`.

## A. `derive_status(done, due, today)` — STAT-1

`due` and `today` are ISO dates. `—` means no due date.

| ID | Req | Given (done, due, today) | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-STAT-01 | STAT-1 | yes, 2026-09-10, 2026-09-11 | `done` (done beats overdue) | `test_STAT_1_done_beats_overdue` | U | READY |
| TC-STAT-02 | STAT-1 | yes, —, 2026-09-11 | `done` | `test_STAT_1_truth_table` | U | READY |
| TC-STAT-03 | STAT-1 | yes, 2026-09-10, 2026-09-09 | `done` (future due) | `test_STAT_1_truth_table` | U | READY |
| TC-STAT-04 | STAT-1 | no, —, 2026-09-11 | `open` | `test_STAT_1_no_due_never_overdue` | U | READY |
| TC-STAT-05 | STAT-1 | no, 2026-09-10, 2026-09-09 | `open` (due is in the future) | `test_STAT_1_truth_table` | U | READY |
| TC-STAT-06 | STAT-1 | no, 2026-09-10, 2026-09-10 | `open` (due today is not overdue) | `test_STAT_1_due_today_is_open` | U | READY |
| TC-STAT-07 | STAT-1 | no, 2026-09-10, 2026-09-11 | `overdue` | `test_STAT_1_truth_table` | U | READY |
| TC-STAT-08 | STAT-1 | no, 2026-12-31, 2027-01-01 | `overdue` (year boundary) | `test_STAT_1_truth_table` | U | READY |
| TC-STAT-09 | STAT-1 | no, 2026-02-28, 2026-03-01 | `overdue` (month boundary) | `test_STAT_1_truth_table` | U | READY |
| TC-STAT-10 | STAT-1 | no, 2028-02-29, 2028-03-01 | `overdue` (leap day) | `test_STAT_1_truth_table` | U | READY |
| TC-STAT-11 | STAT-1 | any inputs | the result is always exactly one of `open`, `done`, `overdue`; no other string is ever returned (property over a grid of 3 × 3 × 3 dates and both done values) | `test_STAT_1_truth_table` | U | READY |

## B. `days_overdue(due, today)` — STAT-1 (used by FUP-2)

| ID | Req | Given (due, today) | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-STAT-12 | STAT-1 | 2026-09-10, 2026-09-11 | `1` | `test_STAT_1_days_overdue` | U | READY |
| TC-STAT-13 | STAT-1 | 2026-09-10, 2026-10-10 | `30` | `test_STAT_1_days_overdue` | U | READY |
| TC-STAT-14 | STAT-1 | 2026-02-28, 2026-03-01 | `1` | `test_STAT_1_days_overdue` | U | READY |
| TC-STAT-15 | STAT-1 | 2028-02-28, 2028-03-01 | `2` (counts 29 Feb) | `test_STAT_1_days_overdue` | U | READY |
| TC-STAT-16 | STAT-1 | 2026-12-31, 2027-01-01 | `1` | `test_STAT_1_days_overdue` | U | READY |
| TC-STAT-17 | STAT-1 | 2026-09-10, 2026-09-10 | raises `ValueError` (the caller must only ask for overdue items; this is an internal contract, written in `design.md`) | `test_STAT_1_days_overdue` | U | READY |
| TC-STAT-18 | STAT-1 | 2026-09-11, 2026-09-10 | raises `ValueError` | `test_STAT_1_days_overdue` | U | READY |

## C. `parse_today(text)` — STAT-2

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-STAT-19 | STAT-2 | `2026-09-08` | `date(2026, 9, 8)` | `test_STAT_2_parse_today_valid_and_invalid` | U | READY |
| TC-STAT-20 | STAT-2 | `2028-02-29` | `date(2028, 2, 29)` | `test_STAT_2_parse_today_valid_and_invalid` | U | READY |
| TC-STAT-21 | STAT-2 | each of: `2026-9-8`, `09/08/2026`, `2026-02-30`, `2026-13-01`, `` (empty), ` 2026-09-08`, `2026-09-08 `, `tomorrow`, `20260908`, `2026-09-08T00:00` | raises `InvalidToday`; the message contains the bad text and the expected format `YYYY-MM-DD` | `test_STAT_2_parse_today_valid_and_invalid` | U | READY |

## D. Clocks — STAT-2, NFR-1

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-STAT-22 | NFR-1 | `FixedClock(2026-10-15)` called three times | returns `date(2026, 10, 15)` every time | `test_NFR_1_fixed_clock_is_stable` | U | READY |
| TC-STAT-23 | STAT-2 | `SystemClock().today()` | returns a `date` instance (the test asserts the type only, never the value) | `test_STAT_2_system_clock_returns_date` | U | READY |
| TC-STAT-24 | NFR-1 | `FixedClock` instance | is immutable: assigning an attribute raises `FrozenInstanceError` | `test_NFR_1_fixed_clock_is_stable` | U | READY |

## E. Static audit: the system clock is read only here — NFR-1

The audit is a function that takes a source tree and returns violations. It is tested on synthetic trees first, then run on the real `src/`.

| ID | Req | Given (synthetic file outside `status`) | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-STAT-25 | NFR-1 | `from datetime import date` … `date.today()` | one violation, with file and line | `test_NFR_1_no_system_clock_outside_status` | S | READY |
| TC-STAT-26 | NFR-1 | `datetime.now()` | violation | `test_NFR_1_no_system_clock_outside_status` | S | READY |
| TC-STAT-27 | NFR-1 | `datetime.datetime.utcnow()` | violation | `test_NFR_1_no_system_clock_outside_status` | S | READY |
| TC-STAT-28 | NFR-1 | `time.time()` | violation | `test_NFR_1_no_system_clock_outside_status` | S | READY |
| TC-STAT-29 | NFR-1 | `from datetime import date as d` … `d.today()` (aliased) | violation (the audit matches the attribute name, not the import name) | `test_NFR_1_no_system_clock_outside_status` | S | READY |
| TC-STAT-30 | NFR-1 | `date(2026, 1, 1)` and `import time` with no call | no violation | `test_NFR_1_no_system_clock_outside_status` | S | READY |
| TC-STAT-31 | NFR-1 | the same calls inside `src/actiontrack/status/` | no violation (this is the one allowed place) | `test_NFR_1_no_system_clock_outside_status` | S | READY |
| TC-STAT-32 | NFR-1 | the real `src/` tree | no violations | `test_NFR_1_no_system_clock_outside_status` | S | READY |

## F. Flag and environment wiring (with `cli`) — STAT-2

Run through the CLI against an empty store, command `list --today …`, reading the clock the CLI passed down.

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-STAT-33 | STAT-2 | `--today 2026-10-15`, no env | the clock used is 2026-10-15 | `test_STAT_2_env_and_flag` | I | READY |
| TC-STAT-34 | STAT-2 | env `ACTIONTRACK_TODAY=2026-10-16`, no flag | the clock used is 2026-10-16 | `test_STAT_2_env_and_flag` | I | READY |
| TC-STAT-35 | STAT-2 | flag `2026-10-15` and env `2026-10-16` | flag wins: 2026-10-15 | `test_STAT_2_env_and_flag` | I | READY |
| TC-STAT-36 | STAT-2 | neither flag nor env | the system clock is used (a spy on `SystemClock` is called once) | `test_STAT_2_env_and_flag` | I | READY |
| TC-STAT-37 | STAT-2 | `--today 2026-13-01` | exit code 2, stderr names the bad value and `YYYY-MM-DD`, stdout empty | `test_STAT_2_invalid_today_exits_2` | I | READY |
| TC-STAT-38 | STAT-2 | env `ACTIONTRACK_TODAY=notadate`, no flag | exit code 2, stderr names the variable | `test_STAT_2_invalid_today_exits_2` | I | READY |

## Coverage

| Requirement | Cases |
|---|---|
| STAT-1 | TC-STAT-01 to 18 |
| STAT-2 | TC-STAT-19 to 21, 23, 33 to 38 |
| NFR-1 | TC-STAT-22, 24 to 32 |
