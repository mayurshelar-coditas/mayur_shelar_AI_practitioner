# `done` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | DONE-1, DONE-2, STAT-3 |
| **Needs modules** | `store`, `status` |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **DONE-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [ ] **DONE-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [ ] Spec reviewed and approved by the user
    - [ ] #1 What "records when" means (date only from the clock?)
    - [ ] #2 Confirm there is no undo
  - Evidence: _pending_

- [ ] **DONE-T1 — Mark an item done**
  - Reqs: DONE-1, DONE-2
  - Needs: DONE-T0, STORE-T4, STAT-T1
  - Do: look up the id; unknown id raises a typed not-found error naming the id; already done is a no-op that returns "already done" and keeps the original date; otherwise mark done as manual with the injected clock's date.
  - Done when: the three outcomes are distinct return values the CLI can print; the error text says to run `actiontrack list` to see ids.
  - Tests: `test_DONE_1_marks_done_and_records_date`, `test_DONE_1_already_done_is_noop_exit_0`, `test_DONE_1_does_not_overwrite_original_date`, `test_DONE_2_unknown_id_exit_1_names_id`
  - Evidence: _pending_

- [ ] **DONE-T2 — Independence of fan-out and group items**
  - Reqs: DONE-1, OWN-6
  - Needs: DONE-T1, ING-T5
  - Do: tests that marking one half of an `A & B` pair done leaves the other open, and that `done` works on group, unowned and ambiguous items.
  - Done when: each case has a passing test.
  - Tests: `test_done_fanout_items_are_independent`
  - Evidence: _pending_

- [ ] **DONE-T3 — Manual done survives re-ingest**
  - Reqs: STAT-3
  - Needs: DONE-T1, ING-T5
  - Do: end-to-end test: ingest, `done <id>`, edit the note to show the item unchecked, ingest again.
  - Done when: the item is still done; the original done date is unchanged.
  - Tests: `test_STAT_3_manual_done_survives_reingest` (end-to-end version)
  - Evidence: _pending_

- [ ] **DONE-T4 — Usage errors**
  - Reqs: NFR-3
  - Needs: DONE-T1, CLI-T4
  - Do: a non-integer id exits 2 with a usage message.
  - Done when: exit code and message tested through the CLI.
  - Tests: `test_done_non_integer_id_exit_2`
  - Evidence: _pending_

## Coverage

| Requirement | Tasks |
|---|---|
| DONE-1 | DONE-T1, T2 |
| DONE-2 | DONE-T1 |
| STAT-3 | DONE-T3 |
| NFR-3 (usage) | DONE-T4 |
