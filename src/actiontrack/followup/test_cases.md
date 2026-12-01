# `followup` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | FUP-1, 2, 4, 5, 6, 7, 8, 9, 10 ([requirements.md](../../../requirements.md) §9). FUP-3 is tested in `gmail`. |

## How to read this file

- **ID** `TC-FUP-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** U unit (pure functions) · I integration (through the command with the **fake connector**) · G golden (the real corpus).
- **Status:** `READY` can be implemented once `FUP-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec unless another is named; the value shown is the *proposed* answer.
- **No case creates a draft in a real mailbox.** Every `I` and `G` case uses `FakeDraftCreator` (see `gmail`). "Calls" means the fake's recorded call list.
- All addresses are reserved test addresses (`@example.com`).
- **The draft layout is a proposal** (specification §5 and OI 8). The exact-text cases are therefore `BLOCKED(OI 8)`; the structural cases (order, fields, counts) are `READY`.

## The seeded store F10

Today is **2026-10-01** unless a case says otherwise. The roster has emails for Priya Nair (`priya.nair@example.com`), Priya Shah (`priya.shah@example.com`), Karan Joshi (`karan.joshi@example.com`) and Meera Iyer (`meera.iyer@example.com`). **Sam Okafor has no email.**

| id | Owner | Task | Due | Done | Source meeting (title, date) |
|---|---|---|---|---|---|
| 10 | Priya Nair | send the revised quote to Acme | 2026-09-11 | no | Quote portal weekly, 2026-09-08 |
| 11 | Priya Nair | prepare the renewal one-pager | 2026-10-02 | no | Acme renewal check-in, 2026-09-28 |
| 12 | Priya Nair | write the beta test checklist | — | no | Quote portal weekly, 2026-09-22 |
| 13 | Priya Nair | notify customers about the maintenance window | 2026-10-05 | **yes** | Billing migration cutover planning, 2026-09-29 |
| 14 | Priya Shah | triage the open bug list | 2026-09-28 | no | QA sync, 2026-09-25 |
| 15 | ambiguous: Priya Nair, Priya Shah | sign off the cutover checklist | 2026-09-21 | no | Billing migration sync, 2026-09-17 |
| 16 | group `Everyone` | review the prototype | — | no | Design review (brain dump), 2026-09-18 |
| 17 | unassigned | update the CRM notes | — | no | Acme renewal prep, 2026-09-10 |
| 18 | Karan Joshi | freeze invoice edits | 2026-10-09 | no | Billing migration cutover planning, 2026-09-29 |
| 19 | Sam Okafor | confirm cloud budget with finance | — | no | Quote portal kickoff, 2026-09-01 |
| 20 | Meera Iyer | book the renewal call with Acme's CTO | — | **yes** | Acme renewal wrap-up, 2026-10-14 |

**Expected draft for Priya Nair** (today 2026-10-01). Item 10 is 20 days overdue (11 to 30 September is 19 days, plus 1).

```
To: priya.nair@example.com
Subject: Your open action items — Priya Nair

Hi Priya,

OVERDUE
- send the revised quote to Acme — due 2026-09-11 (20 days overdue) — Quote portal weekly, 2026-09-08

OPEN
- prepare the renewal one-pager — due 2026-10-02 — Acme renewal check-in, 2026-09-28
- write the beta test checklist — no due date — Quote portal weekly, 2026-09-22
```

The body passed to `create_draft` is everything from `Hi Priya,` to the end, with a single trailing newline. The `To:` and `Subject:` lines are the other two arguments.

## A. Which items are selected — FUP-1, OWN-5

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-FUP-01 | FUP-1 | F10 | select for `Priya Nair` | ids `10, 11, 12`. Excluded: 13 (done), 14 (other Priya), 15 (ambiguous), 16 (group), 17 (unassigned), 18 to 20 | `test_FUP_1_excludes_done_and_says_so_when_empty` | U | READY |
| TC-FUP-02 | FUP-1 | the same | split into sections | overdue `[10]`; open `[11, 12]` | `test_FUP_1_excludes_done_and_says_so_when_empty` | U | READY |
| TC-FUP-03 | FUP-1 | F10 | select for `Priya Shah` | `[14]` only; the ambiguous item 15 is **not** selected for either Priya | `test_FUP_8_only_recipients_own_items` | U | READY |
| TC-FUP-04 | FUP-1 | F10 | `followup "Meera Iyer"` (her only item is done) | no draft; stdout `No open or overdue items for Meera Iyer; no draft created.`; calls 0; no store record | `test_FUP_1_excludes_done_and_says_so_when_empty` | I | READY |
| TC-FUP-05 | FUP-1 | the same | the exit code of TC-FUP-04 | 0 | `test_FUP_1_excludes_done_and_says_so_when_empty` | I | BLOCKED(cli OI 3) |
| TC-FUP-06 | STAT-1 | an item for Priya Nair due exactly today (2026-10-01) | select | it is in the **open** section, not the overdue one | `test_FUP_1_excludes_done_and_says_so_when_empty` | U | READY |
| TC-FUP-07 | OWN-5 | F10, `followup Everyone` | run | the argument is not a person on the roster, so it fails like any unknown owner; no draft; calls 0. No code path creates a draft for a group | `test_FUP_1_excludes_done_and_says_so_when_empty` | I | BLOCKED(owners OI 4) |

## B. The draft text — FUP-2, FUP-8

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-FUP-08 | FUP-2 | F10, owner `Priya Nair` | the full text equals the expected draft shown above, character for character | `test_FUP_2_subject_and_item_fields` | U | BLOCKED(OI 8) |
| TC-FUP-09 | FUP-2 | the same | the subject is `Your open action items — Priya Nair` with an em dash (U+2014) | `test_FUP_2_subject_and_item_fields` | U | BLOCKED(OI 8) |
| TC-FUP-10 | FUP-2 | the same | the `OVERDUE` heading appears before the `OPEN` heading | `test_FUP_2_overdue_section_first_with_days` | U | READY |
| TC-FUP-11 | FUP-2 | the same | the overdue line for item 10 contains its task, its due date `2026-09-11`, the number `20` as days overdue, the meeting title `Quote portal weekly` and the meeting date `2026-09-08` | `test_FUP_2_overdue_section_first_with_days` | U | READY |
| TC-FUP-12 | FUP-2 | the same | the open line for item 11 contains its task, due `2026-10-02`, `Acme renewal check-in` and `2026-09-28`; the open line for item 12 says there is no due date | `test_FUP_2_subject_and_item_fields` | U | READY |
| TC-FUP-13 | FUP-2 | five overdue items with dues 2026-09-30, 09-29, 09-11, 09-11 (ids 5, 4) and 09-20 | their order in the section | 09-11 (id 4), 09-11 (id 5), 09-20, 09-29, 09-30: by due, then id | `test_FUP_2_overdue_section_first_with_days` | U | READY |
| TC-FUP-14 | FUP-2 | open items with dues 2026-10-09, none (id 3), 2026-10-05 and none (id 2) | order | 10-05, 10-09, then id 2, id 3 (undated last) | `test_FUP_2_overdue_section_first_with_days` | U | READY |
| TC-FUP-15 | FUP-2 | due 2026-09-30 and today 2026-10-01; due 2026-09-29 and the same today | the day counts in the text | `1` and `2` | `test_FUP_2_overdue_section_first_with_days` | U | READY |
| TC-FUP-16 | FUP-2 | the same | the wording | `1 day overdue` and `2 days overdue` | `test_FUP_2_overdue_section_first_with_days` | U | BLOCKED(OI 8) |
| TC-FUP-17 | FUP-2 | F10, owner `Karan Joshi` (one open item, no overdue) | the text has an `OPEN` section and **no** `OVERDUE` heading | `test_FUP_2_subject_and_item_fields` | U | BLOCKED(OI 8) |
| TC-FUP-18 | FUP-2 | any draft | plain text: no `<` or `>` tags, no tab characters, no `\|` table bars, no `**` or `#` markdown, lines end with `\n` | `test_FUP_2_subject_and_item_fields` | U | READY |
| TC-FUP-19 | FUP-2 | any draft | the body ends with exactly one newline | `test_FUP_2_subject_and_item_fields` | U | BLOCKED(OI 8) |
| TC-FUP-20 | FUP-2 | an item whose source meeting has no title | the line names the file name instead of a title | `test_FUP_2_subject_and_item_fields` | U | BLOCKED(OI 3) |
| TC-FUP-21 | FUP-2 | an item with two sources (meetings 2026-09-01 and 2026-09-08) | the line shows one meeting: the latest-dated source | `test_FUP_2_subject_and_item_fields` | U | BLOCKED(OI 2) |

## C. Only the recipient's own items — FUP-8

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-FUP-22 | FUP-8 | F10, whose source note for item 10 has the discussion sentence `CANARY-DISCUSSION-TEXT` | the draft for Priya Nair does not contain `CANARY-DISCUSSION-TEXT` | `test_FUP_8_no_note_text_beyond_item_fields` | I | READY |
| TC-FUP-23 | FUP-8 | F10, draft for Priya Nair | contains none of: `triage the open bug list`, `sign off the cutover checklist`, `review the prototype`, `update the CRM notes`, `freeze invoice edits`, `confirm cloud budget`, `Priya Shah`, `Karan`, `Sam Okafor`, `Meera`, and none of the other roster addresses | `test_FUP_8_only_recipients_own_items` | U | READY |
| TC-FUP-24 | FUP-8 | the draft for Priya Shah | contains `triage the open bug list` and none of Priya Nair's tasks; not the ambiguous item 15 | `test_FUP_8_only_recipients_own_items` | U | READY |
| TC-FUP-25 | FUP-8 | any draft | every non-blank line is exactly one of: the greeting, a section heading, or an item line made only of task, due, and meeting title and date (a line-by-line pattern check) | `test_FUP_8_no_note_text_beyond_item_fields` | U | READY |
| TC-FUP-26 | FUP-4 | the `DraftRequest` of any run | has exactly one `to`, equal to the roster address of the owner; no `cc` or `bcc` field exists | `test_FUP_8_only_recipients_own_items` | I | READY |

## D. Creating, recording, idempotency — FUP-4, 6, 7, 10

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-FUP-27 | FUP-7 | F10, empty draft records | `followup "Priya Nair"` | exit 0; calls 1, with `to` `priya.nair@example.com`, the subject, and the body of the expected draft; one record saved: owner `Priya Nair`, the hash, draft id `fake-draft-1`, date 2026-10-01; stdout names the draft id and `Priya Nair` | `test_FUP_7_second_run_creates_no_second_draft` | I | READY |
| TC-FUP-28 | FUP-7 | after TC-FUP-27 | run the same command again | exit 0; calls still 1; stdout says a draft already exists for this item set (`fake-draft-1`) and mentions `--force`; still one record | `test_FUP_7_second_run_creates_no_second_draft` | I | READY |
| TC-FUP-29 | FUP-7 | after TC-FUP-28 | `followup "Priya Nair" --force` | calls 2; the latest record is `fake-draft-2`; two records exist | `test_FUP_7_force_creates_again` | I | READY |
| TC-FUP-30 | FUP-7 | after TC-FUP-29 | run without `--force` | calls still 2 (the newest record's hash still matches) | `test_FUP_7_force_creates_again` | I | READY |
| TC-FUP-31 | FUP-7 | after TC-FUP-27, item 11 is marked done | run | calls 2; the new body has only items 10 and 12; a new hash is recorded | `test_FUP_7_changed_item_set_creates_new_draft` | I | READY |
| TC-FUP-32 | FUP-7 | after TC-FUP-27, a new open item is added for Priya Nair | run | calls 2; the new body lists the new item | `test_FUP_7_changed_item_set_creates_new_draft` | I | READY |
| TC-FUP-33 | FUP-7 | after TC-FUP-27, item 11's due date changes to 2026-10-03 | run | proposed: a new draft (the hash includes the due date) | `test_FUP_7_changed_item_set_creates_new_draft` | I | BLOCKED(OI 1) |
| TC-FUP-34 | FUP-7 | after TC-FUP-27, the same items, `--today 2026-10-02` (item 10 is now 21 days overdue; item 11 is due today) | run | proposed: no new draft, because the hash excludes the days-overdue number | `test_FUP_7_second_run_creates_no_second_draft` | I | BLOCKED(OI 1) |
| TC-FUP-35 | FUP-7 | the item set of Priya Nair, in each of 20 shuffled orders | compute the hash | the same value every time; identical across 20 separate runs | `test_FUP_7_hash_is_stable` | U | READY |
| TC-FUP-36 | FUP-7 | the set, then the set plus one item, then the set minus one item | hash | three different values | `test_FUP_7_hash_is_stable` | U | READY |
| TC-FUP-37 | FUP-7 | records for Priya Nair and Karan Joshi | run for each | each is judged against **its own** latest record; one owner's record never blocks the other's draft | `test_FUP_7_second_run_creates_no_second_draft` | I | READY |
| TC-FUP-38 | FUP-6 | F10, empty records | `followup "Priya Nair" --dry-run` | exit 0; stdout equals the expected draft (including the `To:` and `Subject:` lines); calls **0**; the number of draft records is still 0 | `test_FUP_6_dry_run_prints_draft_and_makes_no_call_and_no_write` | I | READY |
| TC-FUP-39 | FUP-6 | the same | run `--dry-run` twice | identical stdout | `test_FUP_6_dry_run_prints_draft_and_makes_no_call_and_no_write` | I | READY |
| TC-FUP-40 | FUP-6 | the same | compare the dry-run body with the body of a real run | byte-for-byte equal | `test_FUP_6_dry_run_prints_draft_and_makes_no_call_and_no_write` | I | READY |
| TC-FUP-41 | FUP-6 | a connector factory that raises if it is ever built | `--dry-run` | exit 0: the connector is never even constructed | `test_FUP_6_dry_run_prints_draft_and_makes_no_call_and_no_write` | I | READY |
| TC-FUP-42 | FUP-4 | F10 | `followup "Sam Okafor"` (no email) | exit 1; stderr names `Sam Okafor` and says to add the address to the roster in the config file; calls 0; no record; stdout empty | `test_FUP_4_missing_email_no_draft_exit_1` | I | READY |
| TC-FUP-43 | FUP-4 | the same | `followup "Sam Okafor" --dry-run` | proposed: the same error and exit 1 (a draft is never printed with a guessed or blank recipient) | `test_FUP_4_missing_email_no_draft_exit_1` | I | BLOCKED(OI 6) |
| TC-FUP-44 | FUP-5 | F10 | `followup Priya` | exit 2; stderr lists `Priya Nair` and `Priya Shah`; calls 0; no record | `test_FUP_5_ambiguous_argument_exit_2` | I | READY |
| TC-FUP-45 | FUP-5 | the corpus roster | `followup Rahul` | exit 2; stderr lists `Rahul Mehta` and `Rahul Verma` | `test_FUP_5_ambiguous_argument_exit_2` | I | READY |
| TC-FUP-46 | FUP-10 | a fake that fails with `quota exceeded` | `followup "Priya Nair"` | exit 1; stderr contains `quota exceeded`; **no** record saved; stdout has no "created" message | `test_FUP_10_failure_exit_1_and_nothing_recorded` | I | READY |
| TC-FUP-47 | FUP-10 | after TC-FUP-46, the fake is healthy | run again | the draft is created (nothing was recorded, so nothing is skipped) | `test_FUP_10_failure_exit_1_and_nothing_recorded` | I | READY |
| TC-FUP-48 | FUP-10 | a failing fake | `followup "Priya Nair" --force` | the same: exit 1, no record | `test_FUP_10_failure_exit_1_and_nothing_recorded` | I | READY |
| TC-FUP-49 | FUP-10 | a failing fake | the number of calls | exactly 1 (no retry) | `test_FUP_10_failure_exit_1_and_nothing_recorded` | I | READY |

## E. `--all` — FUP-9 (depends on Q6)

Every case here also needs Q6 answered (is `--all` required?). F10, today 2026-10-01.

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-FUP-50 | FUP-9 | F10 | `followup --all` | drafts are created for `Karan Joshi`, `Priya Nair`, `Priya Shah` (3 calls, in that alphabetical order). `Meera Iyer` (all done) gets none. `Sam Okafor` has an open item but no email, so it is reported as not drafted | `test_FUP_9_all_skips_and_lists_unowned_group_ambiguous` | I | BLOCKED(Q6) |
| TC-FUP-51 | FUP-9 | the same run | the closing list of items that no draft covers | lists, with ids and tasks: unowned `17 update the CRM notes`; group `16 review the prototype`; ambiguous `15 sign off the cutover checklist` | `test_FUP_9_all_skips_and_lists_unowned_group_ambiguous` | I | BLOCKED(Q6) |
| TC-FUP-52 | FUP-9 | the same run | the exit code | 1, because `Sam Okafor` could not be drafted | `test_FUP_9_all_skips_and_lists_unowned_group_ambiguous` | I | BLOCKED(Q6, OI 5) |
| TC-FUP-53 | FUP-9 | after TC-FUP-50 | run `--all` again | 0 new calls: each owner is judged by its own record | `test_FUP_9_all_skips_and_lists_unowned_group_ambiguous` | I | BLOCKED(Q6, OI 7) |
| TC-FUP-54 | FUP-9 | a fake that fails only for Karan Joshi's address | `--all` | Priya Nair's and Priya Shah's drafts are still created; exit 1; Karan has no record | `test_FUP_9_all_skips_and_lists_unowned_group_ambiguous` | I | BLOCKED(Q6, OI 5) |
| TC-FUP-55 | FUP-9 | F10 | `--all --dry-run` | every draft is printed, separated clearly; calls 0; no records | `test_FUP_9_all_skips_and_lists_unowned_group_ambiguous` | I | BLOCKED(Q6) |
| TC-FUP-56 | FUP-9 | F10 | `followup "Priya Nair" --all` (an owner and `--all`) | proposed: exit 2, a usage error | `test_FUP_9_all_skips_and_lists_unowned_group_ambiguous` | I | BLOCKED(Q6) |

## F. Golden corpus — FUP-1, 2, 8 (requirements §12 rows)

The real `notes/` is ingested into a temporary store; today is **2026-10-15**; the roster has fake `@example.com` addresses for the nine people. No real mailbox is used.

| ID | Req | Command | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-FUP-57 | FUP-1 | `followup "Meera Iyer" --dry-run` | 8 items: 6 overdue and 2 open. Her 10 items include 2 done (`book the renewal call`, `send the procurement form`) | `test_FUP_golden_dry_run_draft` | G | READY |
| TC-FUP-58 | FUP-2 | the same | overdue in this order with these day counts: `update the pipeline sheet` due 2026-09-18 (27), `finalise the Q4 sales targets` 2026-10-03 (12), `share the Q4 pipeline forecast` 2026-10-07 (8), `chase Orbit Labs` 2026-10-09 (6), `send the proposal to Orbit Labs` 2026-10-13 (2), `demo the portal to Acme` 2026-10-14 (1). Open, no due date: `ask Acme for their procurement contact` and `follow up on the demo` | `test_FUP_golden_dry_run_draft` | G | READY |
| TC-FUP-59 | FUP-2 | the same | each line's meeting is: `Team standup, 2026-09-16`; `Q4 planning offsite, 2026-09-30`; `Finance sync, 2026-10-02`; `Sales pipeline, 2026-10-03`; `Sales weekly, 2026-10-10`; `Quote portal weekly, 2026-10-06`; `Quote portal weekly, 2026-09-08`; `Quote portal weekly, 2026-10-13` | `test_FUP_golden_dry_run_draft` | G | READY |
| TC-FUP-60 | FUP-2 | the same | the task strings are exactly the ones above (without the due phrase) and the text equals the layout of the F10 example | `test_FUP_golden_dry_run_draft` | G | BLOCKED(parser OI 3, OI 8) |
| TC-FUP-61 | FUP-1 | `followup "Rahul Verma" --dry-run` | 7 items, none done: 6 overdue in this order with day counts: `review the schema mapping doc` due 2026-09-07 (38), `add idempotency keys to the payment call` 2026-09-25 (20), `estimate SSO work` 2026-09-28 (17), `fix the top three critical bugs` 2026-10-02 (13), `patch the outdated express dependency` 2026-10-12 (3), `start SSO spike` 2026-10-13 (2); 1 open without a due date: `write the migration runbook` | `test_FUP_golden_dry_run_draft` | G | READY |
| TC-FUP-62 | FUP-5 | `followup Priya`, `followup Rahul` | exit 2 each; both candidates listed | `test_FUP_golden_dry_run_draft` | G | READY |
| TC-FUP-63 | FUP-4 | `followup "Sam Okafor"` with no address in the roster | exit 1; no draft | `test_FUP_golden_dry_run_draft` | G | READY |
| TC-FUP-64 | FUP-8 | the dry-run drafts of all nine people | the union of item ids across the nine drafts contains none of the 12 items that have no single person as owner (2 unassigned, 3 group, 7 ambiguous) | `test_FUP_golden_dry_run_draft` | G | READY |
| TC-FUP-65 | FUP-8 | the nine drafts | no draft contains another person's name or address | `test_FUP_golden_dry_run_draft` | G | READY |

## G. Module shape — A-2, S-3

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-FUP-66 | S-3 | the `followup` source | imports only `store`, `status`, `owners`, `config`, `gmail` from the project and no network library; it calls `create_draft` and nothing else on the connector | `test_FUP_4_missing_email_no_draft_exit_1` | I | READY |
| TC-FUP-67 | FUP-6 | the draft-composing function | is pure: the same inputs give the same text; it does no I/O and reads no clock | `test_FUP_2_subject_and_item_fields` | U | READY |

## Coverage

| Requirement | Cases |
|---|---|
| FUP-1 | TC-FUP-01 to 07, 57, 61 |
| FUP-2 | TC-FUP-08 to 21, 58 to 60 |
| FUP-4 | TC-FUP-26, 42, 43, 63, 66 |
| FUP-5 | TC-FUP-44, 45, 62 |
| FUP-6 | TC-FUP-38 to 41, 67 |
| FUP-7 | TC-FUP-27 to 37 |
| FUP-8 | TC-FUP-03, 22 to 26, 64, 65 |
| FUP-9 | TC-FUP-50 to 56 |
| FUP-10 | TC-FUP-46 to 49 |
| OWN-5, STAT-1 | TC-FUP-06, 07 |
