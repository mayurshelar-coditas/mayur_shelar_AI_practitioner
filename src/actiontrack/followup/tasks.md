# `followup` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | FUP-1, 2, 4, 5, 6, 7, 8, 9, 10 |
| **Needs modules** | `store`, `status`, `owners`, `config`, `gmail` |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **FUP-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).
7. Every test uses the fake connector. **No task here may create a draft in a real mailbox** without the user's go-ahead in this conversation (S-3).

---

- [ ] **FUP-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [ ] Spec reviewed and approved by the user
    - [ ] #1 What goes into the item-set hash
    - [ ] #2 Which meeting is shown for an item with several sources
    - [ ] #3 Fallback when a meeting has no title
    - [ ] #4 Exit code and message when there is nothing to send
    - [ ] #5 `--all` when one owner fails
    - [ ] #6 `--dry-run` when the email is missing
    - [ ] #7 Per-owner idempotency under `--all`
    - [ ] #8 Draft layout details: greeting, empty sections, "1 day" wording, closing line
    - [ ] Q6 answered (is `--all` required?). If not answered, FUP-T6 stays unchecked and is reported
  - Evidence: _pending_

- [ ] **FUP-T1 — Select the owner's items**
  - Reqs: FUP-1, FUP-5, OWN-5
  - Needs: FUP-T0, STORE-T5, STAT-T2, OWN-T7
  - Do: resolve the argument (ambiguous raises with candidates); collect that owner's open and overdue items with the injected today; exclude done; group owners are never selected; none selected means "create nothing and say so".
  - Done when: done items are excluded; an owner with only done items gives the "nothing to send" result.
  - Tests: `test_FUP_1_excludes_done_and_says_so_when_empty`, `test_FUP_5_ambiguous_argument_exit_2`
  - Evidence: _pending_

- [ ] **FUP-T2 — Compose the draft (pure)**
  - Reqs: FUP-2, FUP-8
  - Needs: FUP-T1, STAT-T3
  - Do: a pure function (items, owner, today to subject and body): plain text; **Overdue** first with days overdue, then **Open**; each item shows task, due date, meeting title and date; sorted by due then id; built from item fields only.
  - Done when: a golden-text test matches the layout in the spec; a test proves no other person's item and no note text beyond item fields can appear.
  - Tests: `test_FUP_2_overdue_section_first_with_days`, `test_FUP_2_subject_and_item_fields`, `test_FUP_8_only_recipients_own_items`, `test_FUP_8_no_note_text_beyond_item_fields`
  - Evidence: _pending_

- [ ] **FUP-T3 — Item-set hash and idempotency decision**
  - Reqs: FUP-7
  - Needs: FUP-T2, STORE-T6
  - Do: a hash over a fixed, sorted representation of the selected items (contents per T0 #1); a decision function: same hash recorded and no `--force` means skip and report the existing draft id.
  - Done when: the hash is stable across runs and independent of dict order and of the days-overdue number (unless T0 says otherwise); a changed item set gives a new hash.
  - Tests: `test_FUP_7_changed_item_set_creates_new_draft`, `test_FUP_7_hash_is_stable`
  - Evidence: _pending_

- [ ] **FUP-T4 — Orchestrate: email, dry run, create, record**
  - Reqs: FUP-4, FUP-6, FUP-7, FUP-10, FUP-3
  - Needs: FUP-T3, CFG-T4, GML-T2
  - Do: look up the email (missing means no draft, exit 1 with how to add it); `--dry-run` prints recipient, subject, body with no connector call and no store write; otherwise call `create_draft`; record `(owner, hash, draft id)` **only after success**; on `ConnectorError` exit 1 and record nothing.
  - Done when: running twice creates one draft; a connector failure leaves no record; dry-run leaves the fake connector's call list empty.
  - Tests: `test_FUP_4_missing_email_no_draft_exit_1`, `test_FUP_6_dry_run_prints_draft_and_makes_no_call_and_no_write`, `test_FUP_7_second_run_creates_no_second_draft`, `test_FUP_10_failure_exit_1_and_nothing_recorded`
  - Evidence: _pending_

- [ ] **FUP-T5 — `--force`**
  - Reqs: FUP-7
  - Needs: FUP-T4
  - Do: `--force` skips the idempotency check and creates a new draft, recording the new draft id.
  - Done when: a forced second run creates a second draft; an unforced third run is a no-op against the newest record.
  - Tests: `test_FUP_7_force_creates_again`
  - Evidence: _pending_

- [ ] **FUP-T6 — `--all` (depends on Q6)**
  - Reqs: FUP-9
  - Needs: FUP-T4, FUP-T0 (Q6 answered)
  - Do: one draft per owner with open or overdue items; skip unowned, group and ambiguous items and list them at the end; failures follow T0 #5; idempotency is per owner.
  - Done when: skipped items are all listed; owners without an email are reported, not guessed.
  - Tests: `test_FUP_9_all_skips_and_lists_unowned_group_ambiguous`
  - Evidence: _pending_

- [ ] **FUP-T7 — Golden drafts from the corpus (dry run only)**
  - Reqs: FUP-1, 2, 8 (requirements §12 rows)
  - Needs: FUP-T4, ING-T7
  - Do: ingest the real corpus into a temp store, set a fixed `--today`, and snapshot-test the dry-run draft for a resolvable owner using a fake roster with `@example.com` addresses.
  - Done when: the snapshot is reviewed by a human and contains only that owner's items; no real address appears.
  - Tests: `test_FUP_golden_dry_run_draft`
  - Evidence: _pending_

## Coverage

| Requirement | Tasks |
|---|---|
| FUP-1 | FUP-T1, T7 |
| FUP-2 | FUP-T2, T7 |
| FUP-3 | see `gmail` (FUP-T4 uses the allow-listed call only) |
| FUP-4 | FUP-T4 |
| FUP-5 | FUP-T1 |
| FUP-6 | FUP-T4 |
| FUP-7 | FUP-T3, T4, T5 |
| FUP-8 | FUP-T2, T7 |
| FUP-9 | FUP-T6 |
| FUP-10 | FUP-T4 |
