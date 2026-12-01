# `followup` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | FUP-1, 2, 4, 5, 6, 7, 8, 9, 10 (FUP-3 lives in `gmail`) |
| **Depends on** | `store`, `status`, `owners`, `config`, `gmail` |
| **Source of truth** | [requirements.md](../../../requirements.md) §9 `followup` |

## 1. Purpose

For one owner, prepare a plain-text follow-up email as a **Gmail draft** that a human reviews and sends. The tool never sends.

## 2. Scope

**In:** selecting the owner's items, composing the draft, dry-run, idempotency, `--force`, `--all`.
**Out:** the connector itself (`gmail`), resolving the owner argument (`owners`), reading the roster file (`config`).

## 3. Flow

1. Resolve the argument. Ambiguous → exit 2 with candidates (OWN-8, FUP-5).
2. Collect that owner's **open and overdue** items; done items excluded (FUP-1). None → create nothing, say so.
3. Look up the email in the config roster. Missing → **no draft**, exit 1, message says how to add it (FUP-4).
4. Compose the draft (FUP-2, FUP-8).
5. `--dry-run`: print recipient, subject, body; no connector call and no store write (FUP-6).
6. Compute the item-set hash. Same hash already recorded for this owner and no `--force` → do not create; report the existing draft id (FUP-7).
7. Call `gmail` create-draft. On failure exit 1 with the connector's error and record nothing (FUP-10). On success record `(owner, hash, draft id)` (FUP-7).

## 4. Rules

- **FUP-1** Open and overdue items only. Nothing to send → create nothing and say so.
- **FUP-2** Plain text, easy to scan. Clear subject (e.g. "Your open action items — <name>"). **Overdue** section first (with days overdue), then **Open**. Each item gives the task, the due date and the originating meeting title and date.
- **FUP-4** Recipient from the config roster only. Never guess an address.
- **FUP-5** An ambiguous first-name argument fails like OWN-8, listing candidates.
- **FUP-6** `--dry-run` prints the exact draft and makes no MCP call.
- **FUP-7** Idempotent. Per owner, record a hash of the item set and the returned draft id. An unchanged set creates no second draft. `--force` overrides. (Source: the 2026-09-21 incident, a retried call without an idempotency key.)
- **FUP-8** A draft contains **only the recipient's own items**. Never other people's items, never discussion text from the notes.
- **FUP-9** *(depends on Q6, SHOULD)* `--all` creates one draft per owner with open or overdue items. It skips unowned, group and ambiguous items and **lists them at the end** so they are not lost.
- **FUP-10** Connector failure → exit 1 with the connector's error. The draft is not recorded as created.
- Group owners are never sent a follow-up (OWN-5, Q7).
- A draft has exactly one recipient (the owner). No cc or bcc.
- The draft body is built from item fields only (task, due, meeting title, meeting date). It never copies any other part of a note.

## 5. Draft layout (proposed)

```
Subject: Your open action items — Priya Nair

Hi Priya,

OVERDUE
- Send the revised quote to Acme — due 2026-09-11 (12 days overdue) — Sales sync, 2026-09-08

OPEN
- Draft the case study outline — due 2026-12-05 — Team standup, 2026-09-16
- Review the roadmap — no due date — Planning, 2026-09-10
```

Plain text, short sections, no tables or layout tricks (accessibility practice, `2026-10-05` note).

## 6. Edge cases

| Case | Expected | Req |
|---|---|---|
| Owner without an email | No draft, exit 1 | FUP-4 |
| Run twice, nothing changed | One draft only | FUP-7 |
| Run twice with `--force` | A second draft | FUP-7 |
| Ambiguous argument `Priya` | Exit 2, candidates | FUP-5 |
| Connector raises | Exit 1, nothing recorded | FUP-10 |
| Owner with only done items | Nothing created, message | FUP-1 |

## 7. Tests required

`test_FUP_1_excludes_done_and_says_so_when_empty`, `test_FUP_2_overdue_section_first_with_days`, `test_FUP_2_subject_and_item_fields`, `test_FUP_4_missing_email_no_draft_exit_1`, `test_FUP_5_ambiguous_argument_exit_2`, `test_FUP_6_dry_run_prints_draft_and_makes_no_call_and_no_write`, `test_FUP_7_second_run_creates_no_second_draft`, `test_FUP_7_force_creates_again`, `test_FUP_7_changed_item_set_creates_new_draft`, `test_FUP_8_only_recipients_own_items`, `test_FUP_8_no_note_text_beyond_item_fields`, `test_FUP_9_all_skips_and_lists_unowned_group_ambiguous`, `test_FUP_10_failure_exit_1_and_nothing_recorded`. All use the **fake connector**. No test calls a real mailbox.

## 8. Module practices

- Compose the draft in a pure function (items, owner, today → subject, body) so it is tested without I/O.
- Order items inside each section by due date ascending then id (same as LIST-3), so the draft is deterministic.
- The hash input is built from a fixed, sorted representation. Never rely on dict ordering or the current time.
- Record the draft **after** the connector confirms. Never before.
- A draft generated for a real mailbox during development needs the user's explicit go-ahead (CLAUDE.md). Use `--dry-run` or the fake connector.

## 9. Open items

1. **What goes into the item-set hash.** Ids only, or id plus task, due date and section? If an item moves from Open to Overdue as days pass, should that count as "changed"? Proposed: hash `(id, due, task)` of the selected items, **excluding** the days-overdue number.
2. **Items with several sources**: show the latest meeting, the first, or all? FUP-2 says "the originating meeting". Proposed: the latest-dated source, with the item's earliest meeting noted only if different. Needs a decision.
3. **Meeting title is optional** (META-4). When absent, use the filename. Proposed: yes.
4. **Exit code and message when nothing to send** (see `cli` open item 3).
5. **`--all` failures**: if one owner fails, continue with the others and exit 1 at the end? Proposed: yes. Also depends on Q6.
6. **`--dry-run` when the email is missing**: error as in the real run, or print the draft with a placeholder? Proposed: same error (consistent, never guesses).
7. Per-owner idempotency under `--all` uses the same records.
8. **Draft layout details FUP-2 does not fix** (found while writing `test_cases.md`): the greeting (proposed `Hi <first name>,`); whether an empty section is omitted (proposed: yes, so a draft with no overdue items has no `OVERDUE` heading); the wording for one day (proposed `1 day overdue`, `2 days overdue`); whether there is a closing line (proposed: none); and that the body ends with a single newline. The layout in section 5 is a proposal, and the exact-text test cases depend on it.
