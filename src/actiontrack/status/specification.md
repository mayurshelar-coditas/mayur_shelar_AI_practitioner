# `status` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | STAT-1, STAT-2, NFR-1 |
| **Depends on** | none |
| **Source of truth** | [requirements.md](../../../requirements.md) §7 |

## 1. Purpose

Own "today" and derive an item's status from it. Two small things, kept together because they must never disagree.

## 2. Scope

**In:** the clock, `done` / `open` / `overdue` derivation, days overdue.
**Out:** storing status (it is never stored), the `done` command (`done` module), sorting and filtering (`listing`).

## 3. Contract (proposed)

- `Clock`: a tiny interface with `today() → date`. Implementations: system clock, fixed-date clock.
- `derive_status(done: bool, due: date | None, today: date) → "done" | "open" | "overdue"`.
- `days_overdue(due: date, today: date) → int` (for the follow-up email, FUP-2).
- `parse_today(text) → date`, raising a typed error on bad input (the CLI maps it to exit 2).

## 4. Rules

- **STAT-1** Exactly three values: `open`, `done`, `overdue`.
  - `overdue` is **derived, never stored**: not done and `due < today`.
  - Due today is `open`.
  - No due date is never overdue.
  - `open` therefore means not done and not past due (Q9). The three values are mutually exclusive; `done` wins over `overdue`.
- **STAT-2** Today comes from the system date, or from `--today YYYY-MM-DD` or `ACTIONTRACK_TODAY` when given.
- **NFR-1** The same notes and the same "today" always give the same output.
- This module is the **only** place in the code base allowed to read the system date.

## 5. Truth table

| done | due | today | status |
|---|---|---|---|
| yes | any | any | `done` |
| no | none | any | `open` |
| no | 2026-09-10 | 2026-09-10 | `open` |
| no | 2026-09-10 | 2026-09-11 | `overdue` |
| no | 2026-09-10 | 2026-09-09 | `open` |

## 6. Tests required

`test_STAT_1_truth_table`, `test_STAT_1_due_today_is_open`, `test_STAT_1_no_due_never_overdue`, `test_STAT_1_done_beats_overdue`, `test_STAT_1_days_overdue`, `test_STAT_2_parse_today_valid_and_invalid`, `test_STAT_2_env_and_flag` (with `cli`), `test_NFR_1_no_system_clock_outside_status` — a static check that fails if `date.today()`, `datetime.now()` or `time.time()` appear anywhere in `src/` except this module.

## 7. Module practices

- Inject the clock; never import it as a global.
- Tests use a fixed clock exclusively. A test that reads the real date is a bug.
- `date` objects only. No time or timezone (A2).

## 8. Open items

1. Precedence of `--today` over `ACTIONTRACK_TODAY` (see `cli` open item 1).
