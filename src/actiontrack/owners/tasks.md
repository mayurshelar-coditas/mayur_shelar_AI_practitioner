# `owners` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | OWN-1..9, FUP-5, Q3, Q7 |
| **Needs modules** | `config` (roster names, aliases) |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **OWN-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **OWN-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 `Team` is a group owner (resolved 2026-12-01, requirements v0.3)
    - [x] #2 What `@handle` matches
    - [x] #3 Alias file shape and scope
    - [x] #4 Argument that matches nobody (error and exit code), and whether `Priya N.` is accepted as an argument
    - [x] #5 Ambiguous collaborator handling
    - [x] #6 Does `--owner X` include items whose ambiguity set contains X? (shared with `listing`)
    - [x] #7 A phrase that matches nobody (`Zed`, `Everybody`, `Anita and Rahul`)
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **OWN-T1 — Result types and roster**
  - Reqs: OWN-1, OWN-2
  - Needs: OWN-T0, CFG-T4
  - Do: frozen `Person`, `Group`, `Unassigned`, `Ambiguous(candidates)`, `Resolution` (owners, collaborators); a roster built from all attendee names plus config names, deduplicated and sorted.
  - Done when: the types make it impossible to confuse a name with a marker; the roster is deterministic.
  - Tests: `test_OWN_2_roster_is_union_of_attendees_and_config`
  - Evidence: `test_OWN_2_roster_is_union_of_attendees_and_config` pass in `tests/test_owners.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **OWN-T2 — Name matching engine**
  - Reqs: OWN-1, OWN-4
  - Needs: OWN-T1
  - Do: match first name, first name plus last initial, full name and handle by normalised tokens (case-folded, trailing `.` removed). No fuzzy or substring matching.
  - Done when: `Priya N.` matches only Priya Nair; `Priya` matches both Priyas; results are sorted.
  - Tests: `test_OWN_1_first_name_initial_handle_full_name`
  - Evidence: `test_OWN_1_first_name_initial_handle_full_name` pass in `tests/test_owners.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **OWN-T3 — Resolve a single phrase against attendees, then roster**
  - Reqs: OWN-2, OWN-3, OWN-4
  - Needs: OWN-T2
  - Do: attendees first; the roster only when no attendee matches; one match resolves to the full name; two or more without a qualifier give `Ambiguous`; never resolve by elimination.
  - Done when: the worked examples pass: `Priya` ambiguous; `Priya N.` and `Priya S.` resolve; `Sam` resolves through the roster in a meeting with no attendees; `Rahul` stays ambiguous where two Rahuls exist.
  - Tests: `test_OWN_2_attendees_before_roster`, `test_OWN_3_two_priyas_is_ambiguous`, `test_OWN_4_qualifier_resolves`, `test_OWN_4_no_resolution_by_elimination`
  - Evidence: `test_OWN_2_attendees_before_roster`, `test_OWN_3_two_priyas_is_ambiguous`, `test_OWN_4_qualifier_resolves`, `test_OWN_4_no_resolution_by_elimination` pass in `tests/test_owners.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **OWN-T4 — Group and unassigned phrases**
  - Reqs: OWN-1, OWN-5, OWN-7, Q7
  - Needs: OWN-T1
  - Do: `Everyone`, `Team` give a group; `Someone`, `TBD` and no owner give unassigned.
  - Done when: matching is case-insensitive; group kind is recorded; groups never fan out.
  - Tests: `test_OWN_5_group_kind`, `test_OWN_7_unassigned`
  - Evidence: `test_OWN_5_group_kind`, `test_OWN_7_unassigned` pass in `tests/test_owners.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **OWN-T5 — Multiple owners and supporters**
  - Reqs: OWN-6
  - Needs: OWN-T3, OWN-T4
  - Do: `A & B` resolves each person independently; `X (with Y)` gives owner X and collaborator Y.
  - Done when: `Anita & Rahul` with only Rahul Mehta present gives two owners; `Lena (with Priya)` gives owner Lena and collaborator Priya.
  - Tests: `test_OWN_6_multi_owner_and_supporter`
  - Evidence: `test_OWN_6_multi_owner_and_supporter` pass in `tests/test_owners.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **OWN-T6 — Alias support**
  - Reqs: Q3
  - Needs: OWN-T3, CFG-T3
  - Do: apply an alias from config only where a phrase would otherwise be ambiguous, as decided in T0 #3.
  - Done when: an alias resolves a named ambiguous case; with no alias the result stays ambiguous.
  - Tests: `test_Q3_alias_resolves_ambiguity`, `test_Q3_no_alias_stays_ambiguous`
  - Evidence: `test_Q3_alias_resolves_ambiguity`, `test_Q3_no_alias_stays_ambiguous` pass in `tests/test_owners.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **OWN-T7 — Command-line argument resolution**
  - Reqs: OWN-8, FUP-5
  - Needs: OWN-T2
  - Do: `resolve_argument(text, roster)` accepts a full name or a first name matching exactly one roster person, case-insensitively; more than one raises `AmbiguousOwner(candidates)`; none raises `UnknownOwner`.
  - Done when: errors carry sorted candidates; no union and no silent pick.
  - Tests: `test_OWN_8_argument_exact_match`, `test_OWN_8_argument_ambiguous_lists_candidates`, `test_OWN_8_argument_case_insensitive`
  - Evidence: `test_OWN_8_argument_exact_match`, `test_OWN_8_argument_ambiguous_lists_candidates`, `test_OWN_8_argument_case_insensitive` pass in `tests/test_owners.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **OWN-T8 — Identity guard and golden corpus tests**
  - Reqs: OWN-9, OWN-3, OWN-4, OWN-5, OWN-6, OWN-7 (requirements §12 rows)
  - Needs: OWN-T5, OWN-T6, META-T5, PARSE-T5
  - Do: run owners over the real notes for: two Priyas (`…09-17`, `…09-30-q4-offsite`, `…09-29`), two Rahuls (`…10-07-standup`), `@anita` (`…09-18`), no attendee line (`…09-23-standup`), `Someone`/`TBD`, `Everyone`/`Team`, `Anita & Rahul`, `Lena (with Priya)`.
  - Done when: every owner row in §12 has a passing test; a test shows resolving one person never changes another's identity.
  - Tests: `test_OWN_9_resolution_does_not_change_identity`, `test_OWN_golden_corpus_rows`
  - Evidence: `test_OWN_9_resolution_does_not_change_identity`, `test_OWN_golden_corpus_rows` pass in `tests/test_owners.py`; the full suite is green (549 passed, 2026-12-01).

## Coverage

| Requirement | Tasks |
|---|---|
| OWN-1 | OWN-T1, T2, T4 |
| OWN-2 | OWN-T1, T3 |
| OWN-3 | OWN-T3, T8 |
| OWN-4 | OWN-T2, T3, T8 |
| OWN-5 | OWN-T4, T8 |
| OWN-6 | OWN-T5, T8 |
| OWN-7 | OWN-T4, T8 |
| OWN-8 | OWN-T7 |
| OWN-9 | OWN-T8 |
| FUP-5 | OWN-T7 |
| Q3 | OWN-T6 |
| Q7 | OWN-T4 |
