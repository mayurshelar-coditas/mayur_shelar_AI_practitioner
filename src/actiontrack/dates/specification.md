# `dates` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | DUE-1..5 (DUE-6 lives in `dedup`) |
| **Depends on** | none (pure functions) |
| **Source of truth** | [requirements.md](../../../requirements.md) §7 |

## 1. Purpose

Resolve a raw due phrase to an **absolute ISO date**, anchored on the meeting date. This is the project's "rounding" risk area (CLAUDE.md): it gets exhaustive table-driven tests.

## 2. Scope

**In:** every phrase in the DUE-2 table, year handling, "unknown" results with warnings.
**Out:** finding the phrase in a line (`parser`), which duplicate's date wins (`dedup`, DUE-6), overdue logic (`status`).

## 3. Contract (proposed)

`resolve_due(phrase: str | None, anchor: date | None) → Resolved(date | None, raw: str | None, warning | None)`. Deterministic. Reads no clock.

## 4. Rules

| Phrase | Resolution | Req |
|---|---|---|
| `2026-09-08` | as given | DUE-2 |
| `10 Sep`, `15 October`, `Oct 3rd`, `Wed 16 Sep`, `from 9 Oct` | day and month as given; year from the meeting date | DUE-2, DUE-4 |
| `Friday`, `Wed`, `Mon` | first such weekday **strictly after** the meeting date | DUE-2 |
| `tomorrow`, `EOD tomorrow` | meeting date + 1 | DUE-2 |
| `EOD`, `today` | meeting date | DUE-2 |
| `next Tuesday` | that weekday in the **following calendar week** (Mon–Sun) | DUE-2 |
| `end of next week` | Friday of the following calendar week | DUE-2 |
| `mid-October` | the 15th of that month | DUE-2 |
| `end of month` | last day of the meeting's month | DUE-2 |
| table `Due` column | ISO date | DUE-2 |

- **DUE-1** Store the resolved ISO date (or null) and the raw phrase.
- **DUE-3** Never store relative text. The stored date is always absolute.
- **DUE-4** A year-less date takes the meeting's year. If the result is more than 6 months before the meeting date, roll to the next year.
- **DUE-5** An unrecognised phrase (e.g. `for November`), or a relative phrase with an unknown meeting date, gives `due = null`, keeps the raw phrase, and returns a warning. **Never guess.**

## 5. Worked examples (meeting `2026-09-08`, a Tuesday)

| Phrase | Result | Why |
|---|---|---|
| `Friday` | 2026-09-11 | first Friday after the meeting |
| `Wed` | 2026-09-09 | |
| `Tuesday` | 2026-09-15 | "strictly after": a Tuesday meeting never returns itself |
| `tomorrow` | 2026-09-09 | |
| `next Tuesday` | 2026-09-15 | Tuesday of the following Mon–Sun week |
| `end of next week` | 2026-09-18 | Friday of the following week |
| `mid-October` | 2026-10-15 | |
| `end of month` | 2026-09-30 | |
| `for November` | `null` + warning | not a deadline (A6) |

Year roll-over (meeting `2026-12-10`, a Thursday): `10 Sep` → 2026-09-10 (3 months back, keep); `15 Mar` → 2027-03-15 (9 months back, roll).

Unknown meeting date: `Friday` → `null` + warning. `2026-09-08` → resolves (needs no anchor).

## 6. Tests required

Table-driven, at least one row per DUE-2 line and per example above: `test_DUE_2_phrase_table`, `test_DUE_2_weekday_strictly_after`, `test_DUE_2_next_weekday_means_following_calendar_week`, `test_DUE_3_always_absolute_iso`, `test_DUE_4_year_roll_over` (boundary: exactly 6 months, one day over), `test_DUE_5_unrecognised_is_null_with_warning`, `test_DUE_5_relative_without_anchor_is_null`, `test_DUE_5_absolute_without_anchor_resolves`. Also: every distinct due phrase in `notes/` has a row in the table. Cover month-end and leap-year rolls (e.g. `end of month` in February).

## 7. Module practices

- Use `datetime.date` only. No times, no time zones (A2). No `dateutil` or other "smart" parsers.
- A phrase matches either a known pattern fully or not at all. No partial matches.
- Case-insensitive; ignore trailing punctuation and extra spaces. Ordinal suffixes (`3rd`) are accepted.
- An impossible date (`31 Feb`) is "unrecognised" (DUE-5), never an exception.
- Add a new pattern only after adding its test row first.

## 8. Open items

1. **"More than 6 months before"** — exact definition. Proposed: result `<` meeting date minus 6 calendar months (day clamped to the month length).
2. Does DUE-4 roll-over also apply to `mid-October` and `end of month`? Proposed: yes for `mid-<month>` (year-less), no for `end of month` (always the meeting's month).
3. `Wed 16 Sep` when 16 Sep 2026 is not a Wednesday: warn and trust the date (like META-1)? Proposed: yes.
4. Abbreviations accepted: `Sep` and `Sept`? Proposed: full names and three-letter abbreviations, plus `Sept`.
5. Raw phrase includes the separator (`by Friday`) or not — see `parser` open item 3.
