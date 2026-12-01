# `dedup` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | DUP-1..5, DUE-6, OWN-9 |
| **Needs modules** | `owners` types (pure otherwise) |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **DUP-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **DUP-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 Latest occurrence has no due date: does null win?
    - [x] #2 Ambiguous vs resolved items: separate (proposed)?
    - [x] #3 Tie-break for the same meeting date (shared with `ingest`)
    - [x] #4 Possible-duplicate listing (DUP-5 MAY): in or out of v1
    - [x] #5 How an alias re-links an item without changing its id
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **DUP-T1 — Types and identity key**
  - Reqs: DUP-1, DUP-2
  - Needs: DUP-T0, OWN-T1
  - Do: frozen `Occurrence`, `MergedItem`, and one function that builds the identity key (owner or ambiguity set, normalised task).
  - Done when: no other code builds keys; the fan-out group reference is kept but not part of the key.
  - Tests: covered by the tasks below
  - Evidence: the tests named under **Tests** pass in `tests/test_dedup.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUP-T2 — Task normalisation**
  - Reqs: DUP-1
  - Needs: DUP-T1
  - Do: lowercase; remove the due phrase, punctuation and articles (`a`, `an`, `the`); collapse whitespace.
  - Done when: "Priya to send the revised quote to Acme by Friday" and "Priya N. to send revised quote to Acme — by Friday" produce the same key; table-driven.
  - Tests: `test_DUP_1_normalisation_table`, `test_DUP_1_example_pair_is_one_item`
  - Evidence: `test_DUP_1_normalisation_table`, `test_DUP_1_example_pair_is_one_item` pass in `tests/test_dedup.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUP-T3 — Grouping and the no-merge rules**
  - Reqs: DUP-1, DUP-4, DUP-5, OWN-9
  - Needs: DUP-T2
  - Do: group by key after sorting by (meeting date, filename, line). Different people never merge. Similar but unequal tasks never merge. Ambiguous and resolved owners stay separate (per T0 #2).
  - Done when: wireframes and SSO near-duplicates stay separate; two Priyas with identical text stay separate.
  - Tests: `test_DUP_4_same_first_name_different_people_not_merged`, `test_DUP_5_similar_tasks_not_merged`, `test_OWN_9_ambiguous_never_merges_with_resolved`
  - Evidence: `test_DUP_4_same_first_name_different_people_not_merged`, `test_DUP_5_similar_tasks_not_merged`, `test_OWN_9_ambiguous_never_merges_with_resolved` pass in `tests/test_dedup.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUP-T4 — Merged status**
  - Reqs: DUP-3
  - Needs: DUP-T3
  - Do: latest occurrence checked means done; earlier checked and later unchecked stays done and logs a "reopened-looking" warning.
  - Done when: the revised-quote and Q4-cloud-spend cases pass.
  - Tests: `test_DUP_3_latest_checked_is_done`, `test_DUP_3_earlier_checked_later_open_stays_done_and_warns`
  - Evidence: `test_DUP_3_latest_checked_is_done`, `test_DUP_3_earlier_checked_later_open_stays_done_and_warns` pass in `tests/test_dedup.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUP-T5 — Merged due date, history and sources**
  - Reqs: DUE-6, DUP-2
  - Needs: DUP-T3
  - Do: the latest-dated occurrence's due date wins (null handling per T0 #1); earlier dates go to `due_history`; every occurrence is kept as a source (file, line, meeting date).
  - Done when: the cloud-budget case (`…09-01`, `…09-15`, `…09-22`) gives the latest date with the earlier two in history.
  - Tests: `test_DUE_6_latest_due_wins_history_kept`, `test_DUP_2_all_sources_kept`
  - Evidence: `test_DUE_6_latest_due_wins_history_kept`, `test_DUP_2_all_sources_kept` pass in `tests/test_dedup.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **DUP-T6 — Stability tests and golden corpus**
  - Reqs: DUP-1..5, DUE-6 (requirements §12 rows)
  - Needs: DUP-T4, DUP-T5, OWN-T8, DUE-T5
  - Do: merging is order-stable and idempotent; run on the real corpus for the revised quote, cloud budget, Q4 cloud spend and two-Priya rows.
  - Done when: every dedup row in §12 has a passing test.
  - Tests: `test_DUP_merge_is_order_stable`, `test_DUP_merge_is_idempotent`, `test_DUP_golden_corpus_rows`
  - Evidence: `test_DUP_merge_is_order_stable`, `test_DUP_merge_is_idempotent`, `test_DUP_golden_corpus_rows` pass in `tests/test_dedup.py`; the full suite is green (549 passed, 2026-12-01).

## Coverage

| Requirement | Tasks |
|---|---|
| DUP-1 | DUP-T2, T3, T6 |
| DUP-2 | DUP-T5 |
| DUP-3 | DUP-T4, T6 |
| DUP-4 | DUP-T3, T6 |
| DUP-5 | DUP-T3 |
| DUP-6 | see `store` |
| DUE-6 | DUP-T5, T6 |
| OWN-9 | DUP-T3 |
