# `dates` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | DUE-1..5 ([requirements.md](../../../requirements.md) §7). DUE-6 is tested in `dedup`. |

## How to read this file

- **ID** `TC-DUE-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** U unit · G golden (a phrase taken from the real `notes/`) · S static/guard.
- **Status:** `READY` can be implemented once `DUE-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer.
- **Every expected date was computed by script and checked against a calendar.** The weekday in brackets is the weekday of the meeting date. The call is `resolve_due(phrase, meeting_date)`.
- `Then` shows the resolved ISO date. `None+W` means: date `None`, the raw phrase kept as given, and exactly one warning. Warning codes are proposed names: `due-unrecognised`, `due-needs-meeting-date`.
- **Corpus** in the last column means the row is a phrase that really occurs in `notes/` (with the real meeting date); the guard TC-DUE-126 depends on it.

## A. ISO and impossible dates — DUE-2, DUE-3, DUE-5

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-01 | DUE-2 | 2026-09-01 (Tue) | `2026-09-08` | 2026-09-08 | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-02 | DUE-2 | 2026-09-18 (Fri) | `2026-09-25` | 2026-09-25 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-03 | DUE-2 | 2026-09-30 (Wed) | `2026-10-09` (table `Due` cell) | 2026-10-09 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-04 | DUE-5 | none | `2026-10-09` | 2026-10-09: an absolute date needs no anchor | `test_DUE_5_absolute_without_anchor_resolves` | U | READY |
| TC-DUE-05 | DUE-5 | 2026-09-01 | `2026-02-30` | None+W (impossible date, never an exception) | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-06 | DUE-5 | 2026-09-01 | `2026-13-01` | None+W | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-07 | DUE-5 | 2026-09-01 | `2026-9-8` | None+W (strict `YYYY-MM-DD` only) | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |

## B. Day-and-month phrases — DUE-2, DUE-4

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-08 | DUE-2 | 2026-09-03 (Thu) | `10 Sep` | 2026-09-10 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-09 | DUE-2 | 2026-09-14 (Mon) | `18 Sep` | 2026-09-18 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-10 | DUE-2 | 2026-09-21 (Mon) | `25 Sep` | 2026-09-25 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-11 | DUE-2 | 2026-09-24 (Thu) | `2 Oct` | 2026-10-02 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-12 | DUE-2 | 2026-09-30 (Wed) | `Oct 3rd` | 2026-10-03 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-13 | DUE-2 | 2026-09-30 | `Oct 5th` | 2026-10-05 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-14 | DUE-2 | 2026-09-30 | `7 Oct` | 2026-10-07 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-15 | DUE-2 | 2026-09-30 | `15 October` | 2026-10-15 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-16 | DUE-2 | 2026-10-02 (Fri) | `12 Oct` | 2026-10-12 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-17 | DUE-2 | 2026-10-05 (Mon) | `9 Oct` | 2026-10-09 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-18 | DUE-2 | 2026-10-09 (Fri) | `23 Oct` | 2026-10-23 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-19 | DUE-2 | 2026-10-12 (Mon) | `15 Oct` | 2026-10-15 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-20 | DUE-2 | 2026-09-29 (Tue) | `9 Oct` (what remains of `from 9 Oct`; A5) | 2026-10-09 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-21 | DUE-2 | 2026-09-14 (Mon) | `Wed 16 Sep` | 2026-09-16 (Corpus; 16 Sep is a Wednesday) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-22 | DUE-2 | 2026-09-03 | `10 sep`, `10 SEP`, `Sep 10`, `10 September` | each 2026-09-10 (case-insensitive; day-first or month-first; short or full month) | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-23 | DUE-2 | 2026-09-30 | `Oct 1st`, `Oct 2nd`, `Oct 3rd`, `Oct 4th`, `Oct 11th`, `Oct 22nd`, `OCT 3RD` | 2026-10-01, 10-02, 10-03, 10-04, 10-11, 10-22, 10-03 (ordinal suffixes) | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-24 | DUE-5 | 2026-09-03 | each of `31 Feb`, `30 Feb`, `31 Apr`, `31 Sep` | None+W (no month has that day) | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-25 | DUE-2 | 2028-01-10 (Mon) | `29 Feb` | 2028-02-29 (leap year) | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-26 | DUE-5 | 2026-09-01 | `29 Feb` | None+W: 2026 is not a leap year. The tool does not search for the next leap year | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-27 | DUE-2 | 2026-09-01 | `Sept 5` | 2026-09-05 | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-28 | DUE-2 | 2026-09-14 | `Thu 16 Sep` (16 Sep 2026 is a Wednesday) | 2026-09-16 plus a `weekday-mismatch` warning (the date is trusted, as in META-1) | `test_DUE_2_phrase_table` | U | READY |

## C. Year handling and roll-over — DUE-4

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-29 | DUE-4 | 2026-12-10 (Thu) | `10 Sep` | 2026-09-10 (3 months back: keep the meeting's year) | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-30 | DUE-4 | 2026-12-10 | `15 Mar` | 2027-03-15 (9 months back: rolls to next year) | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-31 | DUE-4 | 2026-12-10 | `11 Jun` | 2026-06-11 (5 months 29 days back: keep) | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-32 | DUE-4 | 2026-12-10 | `10 Jun` | 2026-06-10 (exactly 6 months back is not "more than 6"; keep) | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-33 | DUE-4 | 2026-12-10 | `9 Jun` | 2027-06-09 (6 months and 1 day back; rolls) | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-34 | DUE-4 | 2026-08-31 (Mon) | `28 Feb` | 2026-02-28 is exactly 6 months back once 31 Aug minus 6 months is clamped to 28 Feb; proposed: keep | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-35 | DUE-4 | 2026-09-30 (Wed) | `3 Oct` | 2026-10-03 (a future date is never rolled) | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-36 | DUE-4 | 2026-01-05 (Mon) | `20 Dec` | 2026-12-20 (future, same year) | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-37 | DUE-4 | 2026-12-29 (Tue) | `3 Jan` | 2027-01-03 (2026-01-03 is nearly 12 months back, so it rolls) | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-38 | DUE-4 | 2028-03-31 (Fri) | `29 Feb` | 2028-02-29 (valid, 1 month back; keep) | `test_DUE_4_year_roll_over` | U | READY |

## D. Weekday phrases: first such weekday strictly after the meeting — DUE-2

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-39 | DUE-2 | 2026-09-01 (Tue) | `Friday` | 2026-09-04 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-40 | DUE-2 | 2026-09-01 (Tue) | `Thursday` | 2026-09-03 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-41 | DUE-2 | 2026-09-03 (Thu) | `Monday` | 2026-09-07 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-42 | DUE-2 | 2026-09-08 (Tue) | `Wed` | 2026-09-09 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-43 | DUE-2 | 2026-09-09 (Wed) | `Friday` | 2026-09-11 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-44 | DUE-2 | 2026-09-15 (Tue) | `Thursday` | 2026-09-17 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-45 | DUE-2 | 2026-09-15 (Tue) | `Friday` | 2026-09-18 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-46 | DUE-2 | 2026-09-18 (Fri) | `Mon` | 2026-09-21 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-47 | DUE-2 | 2026-09-18 (Fri) | `Wednesday` | 2026-09-23 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-48 | DUE-2 | 2026-09-21 (Mon) | `Friday` | 2026-09-25 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-49 | DUE-2 | 2026-09-22 (Tue) | `Thursday` | 2026-09-24 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-50 | DUE-2 | 2026-09-22 (Tue) | `Wednesday` | 2026-09-23 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-51 | DUE-2 | 2026-09-23 (Wed) | `Thursday` | 2026-09-24 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-52 | DUE-2 | 2026-09-24 (Thu) | `Monday` | 2026-09-28 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-53 | DUE-2 | 2026-09-25 (Fri) | `Monday` | 2026-09-28 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-54 | DUE-2 | 2026-09-28 (Mon) | `Wednesday` | 2026-09-30 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-55 | DUE-2 | 2026-09-28 (Mon) | `Friday` | 2026-10-02 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-56 | DUE-2 | 2026-09-29 (Tue) | `Thursday` | 2026-10-01 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-57 | DUE-2 | 2026-09-30 (Wed) | `Friday` | 2026-10-02 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-58 | DUE-2 | 2026-10-02 (Fri) | `Wednesday` | 2026-10-07 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-59 | DUE-2 | 2026-10-03 (Sat) | `Friday` | 2026-10-09 (Corpus; the meeting date came from the filename) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-60 | DUE-2 | 2026-10-06 (Tue) | `Thursday` | 2026-10-08 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-61 | DUE-2 | 2026-10-09 (Fri) | `Monday` | 2026-10-12 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-62 | DUE-2 | 2026-10-10 (Sat) | `Tuesday` | 2026-10-13 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-63 | DUE-2 | 2026-10-12 (Mon) | `Wednesday` | 2026-10-14 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-64 | DUE-2 | 2026-10-13 (Tue) | `Friday` | 2026-10-16 (Corpus) | `test_DUE_2_weekday_strictly_after` | G | READY |
| TC-DUE-65 | DUE-2 | 2026-09-18 (Fri) | `Friday` | 2026-09-25 (strictly after: the meeting day itself never counts) | `test_DUE_2_weekday_strictly_after` | U | READY |
| TC-DUE-66 | DUE-2 | 2026-09-08 (Tue) | `Tuesday` | 2026-09-15 | `test_DUE_2_weekday_strictly_after` | U | READY |
| TC-DUE-67 | DUE-2 | 2026-12-30 (Wed) | `Friday` | 2027-01-01 (year boundary) | `test_DUE_2_weekday_strictly_after` | U | READY |
| TC-DUE-68 | DUE-2 | 2026-09-08 (Tue) | `friday`, `FRIDAY`, `Fri`, `Friday.`, `Friday!`, `  Friday  ` | each 2026-09-11 (case-insensitive; trailing punctuation and spaces ignored) | `test_DUE_2_weekday_strictly_after` | U | READY |
| TC-DUE-69 | DUE-2 | 2026-09-08 (Tue) | `Mon`, `Tue`, `Wed`, `Thu`, `Fri`, `Sat`, `Sun` | 2026-09-14, 2026-09-15, 2026-09-09, 2026-09-10, 2026-09-11, 2026-09-12, 2026-09-13 | `test_DUE_2_weekday_strictly_after` | U | READY |
| TC-DUE-70 | DUE-5 | 2026-09-08 | `Thurs`, `Tues`, `Weds` | None+W: only full names and three-letter forms are in the spec. Anything else is "unrecognised" until the spec adds it | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |

## E. Day-offset phrases — DUE-2

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-71 | DUE-2 | 2026-09-02 (Wed) | `tomorrow` | 2026-09-03 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-72 | DUE-2 | 2026-09-10 (Thu) | `tomorrow` | 2026-09-11 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-73 | DUE-2 | 2026-09-21 (Mon) | `EOD tomorrow` | 2026-09-22 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-74 | DUE-2 | 2026-09-30 (Wed) | `tomorrow` | 2026-10-01 (Corpus; month boundary) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-75 | DUE-2 | 2026-10-06 (Tue) | `tomorrow` | 2026-10-07 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-76 | DUE-2 | 2026-10-07 (Wed) | `tomorrow` | 2026-10-08 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-77 | DUE-2 | 2026-10-14 (Wed) | `tomorrow` | 2026-10-15 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-78 | DUE-2 | 2026-10-08 (Thu) | `EOD` | 2026-10-08 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-79 | DUE-2 | 2026-10-10 (Sat) | `EOD` | 2026-10-10 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-80 | DUE-2 | 2026-09-08 (Tue) | `today`, `Today`, `TODAY` | each 2026-09-08 | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-81 | DUE-2 | 2026-12-31 (Thu) | `tomorrow` | 2027-01-01 (year boundary) | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-82 | DUE-2 | 2028-02-28 (Mon) | `tomorrow` | 2028-02-29 (leap day) | `test_DUE_2_phrase_table` | U | READY |

## F. Next weekday: that weekday in the following calendar week (Mon–Sun) — DUE-2

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-83 | DUE-2 | 2026-10-05 (Mon) | `next Tuesday` | 2026-10-13 (Corpus) | `test_DUE_2_next_weekday_means_following_calendar_week` | G | READY |
| TC-DUE-84 | DUE-2 | 2026-09-08 (Tue) | `next Tuesday` | 2026-09-15 | `test_DUE_2_next_weekday_means_following_calendar_week` | U | READY |
| TC-DUE-85 | DUE-2 | 2026-09-13 (Sun) | `next Tuesday` | 2026-09-15 (Sunday is the last day of its week; the following week is 14 to 20 Sep) | `test_DUE_2_next_weekday_means_following_calendar_week` | U | READY |
| TC-DUE-86 | DUE-2 | 2026-09-14 (Mon) | `next Tuesday` | 2026-09-22 (a Monday meeting does not mean "tomorrow") | `test_DUE_2_next_weekday_means_following_calendar_week` | U | READY |
| TC-DUE-87 | DUE-2 | 2026-09-14 (Mon) | `next Monday` | 2026-09-21 | `test_DUE_2_next_weekday_means_following_calendar_week` | U | READY |
| TC-DUE-88 | DUE-2 | 2026-09-16 (Wed) | `next Friday` | 2026-09-25, not 2026-09-18 | `test_DUE_2_next_weekday_means_following_calendar_week` | U | READY |
| TC-DUE-89 | DUE-2 | 2026-09-08 (Tue) | `Next tuesday`, `NEXT TUESDAY` | each 2026-09-15 | `test_DUE_2_next_weekday_means_following_calendar_week` | U | READY |

## G. End of next week: Friday of the following calendar week — DUE-2

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-90 | DUE-2 | 2026-09-03 (Thu) | `end of next week` | 2026-09-11 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-91 | DUE-2 | 2026-09-08 (Tue) | `end of next week` | 2026-09-18 | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-92 | DUE-2 | 2026-09-13 (Sun) | `end of next week` | 2026-09-18 | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-93 | DUE-2 | 2026-09-14 (Mon) | `end of next week` | 2026-09-25 | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-94 | DUE-2 | 2026-12-30 (Wed) | `end of next week` | 2027-01-08 (year boundary) | `test_DUE_2_phrase_table` | U | READY |

## H. Mid-month — DUE-2

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-95 | DUE-2 | 2026-09-30 (Wed) | `mid-October` | 2026-10-15 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-96 | DUE-2 | 2026-09-30 | `Mid-October`, `mid-october` | each 2026-10-15 | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-97 | DUE-2 | 2026-10-20 (Tue) | `mid-October` | 2026-10-15 (5 days in the past, within 6 months; not rolled) | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-98 | DUE-2 | 2026-12-10 (Thu) | `mid-March` | 2027-03-15 (rolls like any year-less date) | `test_DUE_4_year_roll_over` | U | READY |
| TC-DUE-99 | DUE-5 | 2026-09-30 | `mid-Foo` | None+W | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |

## I. End of month — DUE-2

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-100 | DUE-2 | 2026-09-14 (Mon) | `end of month` | 2026-09-30 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-101 | DUE-2 | 2026-02-10 (Tue) | `end of month` | 2026-02-28 | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-102 | DUE-2 | 2028-02-10 (Thu) | `end of month` | 2028-02-29 (leap year) | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-103 | DUE-2 | 2026-12-31 (Thu) | `end of month` | 2026-12-31 | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-104 | DUE-2 | 2026-04-10 (Fri) | `end of month` | 2026-04-30 (a 30-day month) | `test_DUE_2_phrase_table` | U | READY |
| TC-DUE-105 | DUE-2 | 2026-09-30 (Wed) | `End of Month` | 2026-09-30 (the meeting day is already the last day) | `test_DUE_2_phrase_table` | U | READY |

## J. Absent phrase, unrecognised phrases, no partial matches — DUE-1, DUE-5

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-106 | DUE-1 | 2026-09-08 | `None` (the line has no due phrase) | date `None`, raw `None`, **no** warning | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-107 | DUE-1 | 2026-09-08 | `""` and `"   "` (an empty table cell) | the same as TC-DUE-106 | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-108 | DUE-5 | 2026-10-14 (Wed) | `for November` | None+W; raw is `for November` (A6; Corpus) | `test_DUE_5_unrecognised_is_null_with_warning` | G | READY |
| TC-DUE-109 | DUE-5 | 2026-10-14 | `November` | None+W (a bare month is not a deadline phrase) | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-110 | DUE-5 | 2026-09-08 | each of `soon`, `ASAP`, `next sprint`, `Q4`, `end of the quarter`, `sometime`, `10%` | None+W | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-111 | DUE-5 | 2026-09-08 | `Friday afternoon`, `Friday or Monday`, `next Tuesday morning` | None+W: a phrase matches a known pattern fully or not at all | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-112 | DUE-5 | 2026-09-30 | `results due 15 October` | None+W (Corpus `…09-30-q4-offsite`; the parser decides whether to pass this text, OI 6) | `test_DUE_5_unrecognised_is_null_with_warning` | G | READY |
| TC-DUE-113 | DUE-5 | 2026-09-08 | `by Friday` (the separator word still attached) | proposed: None+W, because `dates` receives the clean phrase | `test_DUE_5_unrecognised_is_null_with_warning` | U | READY |
| TC-DUE-114 | DUE-1 | 2026-09-08 | `  Friday  ` and `FRIDAY!` | the resolved date as for `Friday`, and `raw` equals the input **exactly as given** (spaces, case, punctuation) | `test_DUE_3_always_absolute_iso` | U | READY |

## K. Unknown meeting date — DUE-5

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-115 | DUE-5 | none | `Friday` (Corpus `untitled.md`) | None+W with code `due-needs-meeting-date` | `test_DUE_5_relative_without_anchor_is_null` | G | READY |
| TC-DUE-116 | DUE-5 | none | each of `tomorrow`, `EOD`, `today`, `next Tuesday`, `end of next week`, `mid-October`, `end of month` | None+W each | `test_DUE_5_relative_without_anchor_is_null` | U | READY |
| TC-DUE-117 | DUE-5 | none | each of `10 Sep`, `Oct 3rd`, `Wed 16 Sep` (year-less: the year needs the meeting date) | None+W each | `test_DUE_5_relative_without_anchor_is_null` | U | READY |
| TC-DUE-118 | DUE-5 | none | `soon` (unrecognised) | None+W (exactly one warning, not two) | `test_DUE_5_relative_without_anchor_is_null` | U | READY |
| TC-DUE-119 | DUE-5 | none | `2026-10-09` | 2026-10-09, no warning | `test_DUE_5_absolute_without_anchor_resolves` | U | READY |

## L. Stored form — DUE-1, DUE-3

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-DUE-120 | DUE-3 | every READY row above | the result's date is a `datetime.date` or `None`; its ISO text matches `^\d{4}-\d{2}-\d{2}$`; no result holds text such as `Friday` | `test_DUE_3_always_absolute_iso` | U | READY |
| TC-DUE-121 | DUE-1 | every row above | `raw` equals the input phrase character for character, including when the date is `None` | `test_DUE_3_always_absolute_iso` | U | READY |
| TC-DUE-122 | DUE-3 | the same phrase and meeting date resolved twice, and with `FixedClock` set to two different "today" values | the same result every time: `dates` never reads the clock | `test_DUE_3_always_absolute_iso` | U | READY |
| TC-DUE-123 | DUE-3 | a meeting on 2026-09-08 and `Friday`, versus a meeting on 2026-09-15 and `Friday` | 2026-09-11 and 2026-09-18: the same words resolve differently because the anchor differs (relative drift is stored as a date, never as text) | `test_DUE_3_always_absolute_iso` | U | READY |

## M. Corpus coverage guard — DUE-2, DUE-5

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-DUE-124 | DUE-2 | the real `notes/` parsed by `parser` (task `PARSE-T5`) | every distinct (meeting date, due phrase) pair is **either** a row above marked Corpus **or** in the expected-unresolved list below | `test_DUE_corpus_phrases_all_have_table_rows` | S | READY |
| TC-DUE-125 | DUE-5 | the expected-unresolved list | `results due 15 October` (`…09-30`) and `Friday` with no anchor (`untitled.md`). Since D-PARSE-2 and D-PARSE-6(d), the parser never hands `for November`, `for Saturday 10 Oct` or `by 10%` to `dates` (`for November` stays a direct-input case, TC-DUE-108) | `test_DUE_corpus_phrases_all_have_table_rows` | S | READY |
| TC-DUE-126 | DUE-2 | a synthetic note added to a temporary copy of the corpus with a new phrase such as `by next Friday-ish` | the guard fails and names the new phrase (proves the guard works) | `test_DUE_corpus_phrases_all_have_table_rows` | S | READY |

## N. Corpus phrases the first draft missed — DUE-2 (added 2026-12-01, T-11)

Found by the corpus guard TC-DUE-124 when the module was implemented: these (meeting date, phrase) pairs really occur in `notes/` but had no row. Expected dates were computed by the module and checked by hand against a calendar.

| ID | Req | Meeting date | Phrase | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUE-127 | DUE-2 | 2026-09-01 (Tue) | `2026-09-08` | 2026-09-08 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-128 | DUE-2 | 2026-09-08 (Tue) | `Friday` | 2026-09-11 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-129 | DUE-2 | 2026-09-10 (Thu) | `2026-09-14` | 2026-09-14 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-130 | DUE-2 | 2026-09-16 (Wed) | `2026-09-21` | 2026-09-21 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-131 | DUE-2 | 2026-09-16 (Wed) | `Friday` | 2026-09-18 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-132 | DUE-2 | 2026-09-17 (Thu) | `2026-09-22` | 2026-09-22 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-133 | DUE-2 | 2026-09-17 (Thu) | `Monday` | 2026-09-21 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-134 | DUE-2 | 2026-09-22 (Tue) | `2026-09-25` | 2026-09-25 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-135 | DUE-2 | 2026-09-24 (Thu) | `Friday` | 2026-09-25 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-136 | DUE-2 | 2026-09-25 (Fri) | `2026-10-02` | 2026-10-02 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-137 | DUE-2 | 2026-09-28 (Mon) | `2026-10-01` | 2026-10-01 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-138 | DUE-2 | 2026-09-29 (Tue) | `2026-10-05` | 2026-10-05 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-139 | DUE-2 | 2026-09-30 (Wed) | `2026-10-02` | 2026-10-02 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-140 | DUE-2 | 2026-10-01 (Thu) | `2026-10-06` | 2026-10-06 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-141 | DUE-2 | 2026-10-01 (Thu) | `Friday` | 2026-10-02 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-142 | DUE-2 | 2026-10-02 (Fri) | `2026-10-09` | 2026-10-09 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-143 | DUE-2 | 2026-10-06 (Tue) | `2026-10-14` | 2026-10-14 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-144 | DUE-2 | 2026-10-08 (Thu) | `2026-10-09` | 2026-10-09 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-145 | DUE-2 | 2026-10-08 (Thu) | `9 Oct` | 2026-10-09 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-146 | DUE-2 | 2026-10-09 (Fri) | `2026-10-16` | 2026-10-16 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-147 | DUE-2 | 2026-10-12 (Mon) | `2026-10-30` | 2026-10-30 (Corpus) | `test_DUE_2_phrase_table` | G | READY |
| TC-DUE-148 | DUE-2 | 2026-10-13 (Tue) | `2026-10-20` | 2026-10-20 (Corpus) | `test_DUE_2_phrase_table` | G | READY |

## O. Added while implementing (T-11): both parts of DUE-1

Added 2026-12-01. DUE-1 had no test whose name carries its ID (the traceability test, T-2).

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-DUE-149 | DUE-1 | `Friday` with meeting 2026-09-08; `for November` with meeting 2026-10-14 | the first gives date 2026-09-11 **and** raw `Friday`; the second gives date `None` **and** raw `for November`: the resolved date and the raw phrase are both kept | `test_DUE_1_resolved_date_and_raw_phrase_are_both_kept` | U | READY |

## Coverage

| Requirement | Cases |
|---|---|
| DUE-1 | TC-DUE-106, 107, 114, 121, 149 |
| DUE-2 | TC-DUE-01 to 03, 08 to 23, 25, 27, 28, 39 to 105, 124, 126, 127 to 148 |
| DUE-3 | TC-DUE-114, 120 to 123 |
| DUE-4 | TC-DUE-29 to 38, 98 |
| DUE-5 | TC-DUE-04 to 07, 24, 26, 70, 99, 106 to 119, 125 |
