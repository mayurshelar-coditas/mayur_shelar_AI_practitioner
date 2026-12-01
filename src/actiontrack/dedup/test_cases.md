# `dedup` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | DUP-1..5, DUE-6, OWN-9 ([requirements.md](../../../requirements.md) §8, §7) |

## How to read this file

- **ID** `TC-DUP-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** U unit · G golden (the real corpus).
- **Status:** `READY` can be implemented once `DUP-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer.
- An **occurrence** is written `(owner, task, due, checked, meeting date, file:line)`. `—` means no due date. In inline cases the file name is a placeholder such as `a.md`.
- A **merged item** shows `owner | task | due | due history | done | sources | warnings`. Dates are ISO.
- Occurrences are always given to `dedup` in chronological order unless the case says otherwise.

## A. Task normalisation — DUP-1

The normaliser lowercases, deletes punctuation (it does not replace it with a space), removes the whole words `a`, `an`, `the`, and collapses whitespace. It also removes the due phrase if it is still present in the text (see parser OI 3).

| ID | Req | Task text (and due phrase if given) | Normalised | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-DUP-01 | DUP-1 | `send the revised quote to Acme` (due `Friday`) | `send revised quote to acme` | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-02 | DUP-1 | `send revised quote to Acme` | `send revised quote to acme` (equals TC-DUP-01) | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-03 | DUP-1 | `Send, the REVISED quote to Acme!` | `send revised quote to acme` | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-04 | DUP-1 | `estimate the SSO work` | `estimate sso work` | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-05 | DUP-1 | `finalise the welcome-email copy` | `finalise welcomeemail copy` (the hyphen is deleted) | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-06 | DUP-1 | `book the renewal call with Acme's CTO` | `book renewal call with acmes cto` | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-07 | DUP-1 | `collect 5 customer quotes for the landing page` | `collect 5 customer quotes for landing page` (digits kept) | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-08 | DUP-1 | `review another theme for data` | `review another theme for data`: `a` inside other words is untouched (`another`, `theme`, `data`) | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-09 | DUP-1 | `  freeze   invoice\tedits  ` | `freeze invoice edits` | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-10 | DUP-1 | `send revised quote to Acme by Friday` with due phrase `Friday` still in the text | `send revised quote to acme` (the due phrase is removed) | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-11 | DUP-1 | `send revised quote to Acme — by Friday` with due phrase `Friday` | `send revised quote to acme` (the dash and `by` go with it) | `test_DUP_1_normalisation_table` | U | READY |
| TC-DUP-12 | DUP-1 | the same two texts of TC-DUP-10 and 11 | both give the same key, so the spec example pair is one item | `test_DUP_1_example_pair_is_one_item` | U | READY |
| TC-DUP-13 | DUP-1 | the empty string; a text of only articles `the a an` | the empty string, no exception | `test_DUP_1_normalisation_table` | U | READY |

## B. Identity: who is the same item — DUP-1, DUP-4, DUP-5, OWN-9

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-DUP-14 | DUP-1 | `(Priya Nair, "send revised quote to Acme", …)` in `a.md` and the same owner and task in `b.md` | 1 item with 2 sources | `test_DUP_1_example_pair_is_one_item` | U | READY |
| TC-DUP-15 | DUP-4 | `(Priya Nair, "write the test plan")` and `(Priya Shah, "write the test plan")` | 2 items, never merged, though the task text is identical | `test_DUP_4_same_first_name_different_people_not_merged` | U | READY |
| TC-DUP-16 | DUP-4 | the same for `Rahul Mehta` and `Rahul Verma` | 2 items | `test_DUP_4_same_first_name_different_people_not_merged` | U | READY |
| TC-DUP-17 | DUP-1 | `(Ambiguous(Priya Nair, Priya Shah), "sign off the cutover checklist")` in two meetings | 1 item (the same ambiguity set) | `test_DUP_1_example_pair_is_one_item` | U | READY |
| TC-DUP-18 | DUP-1 | `Ambiguous(Priya Nair, Priya Shah)` and `Ambiguous(Rahul Mehta, Rahul Verma)`, same task text | 2 items | `test_DUP_4_same_first_name_different_people_not_merged` | U | READY |
| TC-DUP-19 | OWN-9 | `(Ambiguous(Priya Nair, Priya Shah), "send the slides")` and `(Priya Nair, "send the slides")` | 2 items: an ambiguous owner is never merged into a resolved one (it would be a guess) | `test_OWN_9_ambiguous_never_merges_with_resolved` | U | READY |
| TC-DUP-20 | DUP-1 | `(Unassigned, "update the CRM notes")` twice | 1 item | `test_DUP_1_example_pair_is_one_item` | U | READY |
| TC-DUP-21 | DUP-1 | `(Group(Everyone), "review the prototype")` twice | 1 item | `test_DUP_1_example_pair_is_one_item` | U | READY |
| TC-DUP-22 | DUP-4 | `(Group(Everyone), x)` and `(Group(Team), x)` | 2 items | `test_DUP_4_same_first_name_different_people_not_merged` | U | READY |
| TC-DUP-23 | DUP-5 | `(Anita Desai, "share first wireframes")` and `(Anita Desai, "share updated wireframes")` | 2 items | `test_DUP_5_similar_tasks_not_merged` | U | READY |
| TC-DUP-24 | DUP-5 | `(Rahul Verma, "estimate SSO work")` and `(Rahul Verma, "start SSO spike")` | 2 items | `test_DUP_5_similar_tasks_not_merged` | U | READY |
| TC-DUP-25 | DUP-5 | `(Lena Fischer, "collect 5 customer quotes for the landing page")` and `(Lena Fischer, "publish the customer quotes")` | 2 items | `test_DUP_5_similar_tasks_not_merged` | U | READY |
| TC-DUP-26 | DUP-5 | `(Anita Desai, "finalise the welcome-email copy")` and `(Priya Shah, "review the welcome email for accessibility")` | 2 items | `test_DUP_5_similar_tasks_not_merged` | U | READY |
| TC-DUP-27 | DUP-5 | a task that differs by one word (`send quote` versus `send the quote now`) | 2 items: no fuzzy matching, no similarity score | `test_DUP_5_similar_tasks_not_merged` | U | READY |
| TC-DUP-28 | DUP-1 | the fan-out of `Anita & Rahul to agree on the component API` (two occurrences with one shared group reference, owners Anita Desai and Rahul Mehta) | 2 items; both keep the same group reference; the group reference is not part of the identity | `test_DUP_1_example_pair_is_one_item` | U | READY |
| TC-DUP-29 | DUP-1 | after TC-DUP-28, a later `(Rahul Mehta, "agree on the component API")` | merges into Rahul Mehta's item only; Anita's item is untouched | `test_DUP_1_example_pair_is_one_item` | U | READY |

## C. Merged status — DUP-3

Each row has occurrences in meeting-date order, written `[x]` for checked and `[ ]` for unchecked.

| ID | Req | Occurrences | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-DUP-30 | DUP-3 | `[ ]`, `[x]` | done; no warning | `test_DUP_3_latest_checked_is_done` | U | READY |
| TC-DUP-31 | DUP-3 | `[x]`, `[x]` | done; no warning | `test_DUP_3_latest_checked_is_done` | U | READY |
| TC-DUP-32 | DUP-3 | `[ ]`, `[ ]` | not done; no warning | `test_DUP_3_latest_checked_is_done` | U | READY |
| TC-DUP-33 | DUP-3 | one occurrence `[x]` | done | `test_DUP_3_latest_checked_is_done` | U | READY |
| TC-DUP-34 | DUP-3 | `[x]`, `[ ]` | **done**, plus a `reopened-looking` warning naming the item and both files | `test_DUP_3_earlier_checked_later_open_stays_done_and_warns` | U | READY |
| TC-DUP-35 | DUP-3 | `[ ]`, `[x]`, `[ ]` | done, warning | `test_DUP_3_earlier_checked_later_open_stays_done_and_warns` | U | READY |
| TC-DUP-36 | DUP-3 | `[x]`, `[ ]`, `[x]` | done; the warning is still logged (an unchecked occurrence follows a checked one) | `test_DUP_3_earlier_checked_later_open_stays_done_and_warns` | U | READY |
| TC-DUP-37 | DUP-3 | `[x]` and `[ ]` in two notes with the **same** meeting date | the order is decided by the tie-break (file name); the resulting status follows it | `test_DUP_3_latest_checked_is_done` | U | READY |
| TC-DUP-38 | DUP-3 | the real corpus | no item produces a `reopened-looking` warning (in the corpus a ticked item is never un-ticked later); this is why the warning is tested only with the inline rows TC-DUP-34 to 36 | `test_DUP_golden_corpus_rows` | G | READY |

## D. Merged due date, history and sources — DUE-6, DUP-2

| ID | Req | Occurrences (meeting date, due) | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-DUP-39 | DUE-6 | (2026-09-01, 2026-09-04), (2026-09-08, 2026-09-11) | due 2026-09-11; history `[2026-09-04]` | `test_DUE_6_latest_due_wins_history_kept` | U | READY |
| TC-DUP-40 | DUE-6 | the same two, given in the order (09-08 first, then 09-01) | the same result: input order never matters; occurrences are sorted by meeting date, file name, line | `test_DUE_6_latest_due_wins_history_kept` | U | READY |
| TC-DUP-41 | DUE-6 | (2026-09-01, 2026-09-20), (2026-09-08, 2026-09-12) | due 2026-09-12: the **latest meeting** wins even though its date is earlier than the first one; history `[2026-09-20]` | `test_DUE_6_latest_due_wins_history_kept` | U | READY |
| TC-DUP-42 | DUE-6 | (09-01, 2026-09-04), (09-08, 2026-09-11), (09-15, 2026-09-18) | due 2026-09-18; history `[2026-09-04, 2026-09-11]` in meeting order | `test_DUE_6_latest_due_wins_history_kept` | U | READY |
| TC-DUP-43 | DUE-6 | (09-01, 2026-09-04), (09-08, —) | latest occurrence has no due date: proposed due 2026-09-04 (the latest occurrence that has one) | `test_DUE_6_latest_due_wins_history_kept` | U | READY |
| TC-DUP-44 | DUE-6 | (09-01, 2026-10-09), (09-08, 2026-10-09) (an unchanged repeat) | due 2026-10-09; history `[]` proposed: history holds only dates different from the final one | `test_DUE_6_latest_due_wins_history_kept` | U | READY |
| TC-DUP-45 | DUE-6 | (09-01, —), (09-08, —) | due `None`; history `[]` | `test_DUE_6_latest_due_wins_history_kept` | U | READY |
| TC-DUP-46 | DUP-2 | 3 occurrences from `a.md:9`, `b.md:10`, `c.md:12` dated 2026-09-01, 09-08, 09-15 | 3 sources, each with file, line and meeting date, listed in that order | `test_DUP_2_all_sources_kept` | U | READY |
| TC-DUP-47 | DUP-2 | two identical lines in one note: `a.md:4` and `a.md:9` | 1 item with 2 sources (same file, lines 4 and 9) | `test_DUP_2_all_sources_kept` | U | READY |
| TC-DUP-48 | DUP-2 | an occurrence with meeting date unknown, merged with a dated one | 2 sources; the undated source has `meeting_date = None` and sorts last (ING-5) | `test_DUP_2_all_sources_kept` | U | READY |

## E. Stability — DUP-1..5

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-DUP-49 | DUP-1 | the 120 corpus occurrences, in chronological order, then the same list shuffled 20 times with fixed seeds | the merged output is identical every time, including the order of sources | `test_DUP_merge_is_order_stable` | G | READY |
| TC-DUP-50 | DUP-1 | the same input merged twice | equal outputs (pure, no hidden state) | `test_DUP_merge_is_idempotent` | U | READY |
| TC-DUP-51 | DUP-1 | the inputs of TC-DUP-14 given as one batch versus split into two batches merged one after the other | the same final item (merging is associative over the time order) | `test_DUP_merge_is_idempotent` | U | READY |

## F. Golden corpus — DUP-1..5, DUE-6 (requirements §12 rows)

The real corpus gives **120 occurrences** that merge into **97 items**, so 23 occurrences are merged away. 18 items have more than one occurrence. For each, the status follows DUP-3 and the due follows DUE-6 under the **proposed** answer to OI 1 (rows marked `OI 1` change if the user answers differently).

| ID | Req | Item (owner, normalised task) | Occurrences (note date, due phrase → date, box) | Then: done, due, due history | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-DUP-52 | DUP-1, 3, 6 | Priya Nair, `send revised quote to acme` | 09-01 `Friday` → 09-04 `[ ]`; 09-08 `Friday` → 09-11 `[ ]`; 09-15 — `[x]` | done; due 2026-09-11 (OI 1); history `[2026-09-04]` | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-53 | DUP-1, 3 | Rahul Mehta, `set up staging environment` | 09-01 `2026-09-08` `[ ]`; 09-08 — `[x]` | done; due 2026-09-08 (OI 1) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-54 | DUP-1, 3, DUE-6 | Sam Okafor, `confirm cloud budget with finance` | 09-01 — `[ ]`; 09-15 `Friday` → 09-18 `[ ]`; 09-22 — `[x]` | done; due 2026-09-18 (OI 1); the spec §12 example "latest due date wins" is this item and its literal reading would give `None` | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-55 | DUP-1, 3 | Karan Joshi, `export last quarter invoices` | 09-03 `10 Sep` → 09-10 `[ ]`; 09-17 — `[x]` | done; due 2026-09-10 (OI 1) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-56 | DUP-1, 3 | Rahul Verma, `review schema mapping doc` | 09-03 `Monday` → 09-07 `[ ]`; 09-17 — `[ ]` | not done; due 2026-09-07 (OI 1) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-57 | DUP-1, 3 | Meera Iyer, `book renewal call with acmes cto` | 09-10 — `[ ]`; 09-28 `Wednesday` → 09-30 `[ ]`; 10-14 — `[x]` | done; due 2026-09-30 (OI 1) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-58 | DUP-1, 3 | Anita Desai, `finalise welcomeemail copy` | 09-14 `Wed 16 Sep` → 09-16 `[ ]`; 09-24 `Friday` → 09-25 `[ ]`; 10-05 — `[x]` | done; due 2026-09-25 (OI 1); history `[2026-09-16]` | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-59 | DUP-1, 3 | Priya Shah, `write acceptance tests for signup flow` | 09-14 `18 Sep` → 09-18 `[ ]`; 09-24 — `[x]` | done; due 2026-09-18 (OI 1) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-60 | DUP-1, DUE-6 | Rahul Verma, `estimate sso work` | 09-14 — `[ ]`; 09-24 `Monday` → 09-28 `[ ]` | not done; due 2026-09-28; history `[]` | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-61 | DUP-1, DUE-6 | Lena Fischer, `collect 5 customer quotes for landing page` | 09-14 `end of month` → 09-30 `[ ]`; 09-24 `2 Oct` → 10-02 `[ ]` | not done; due 2026-10-02; history `[2026-09-30]` | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-62 | DUP-1, DUE-6 | Anita Desai, `share updated wireframes` | 09-15 `Thursday` → 09-17 `[ ]`; 09-22 `Thursday` → 09-24 `[ ]` | not done; due 2026-09-24; history `[2026-09-17]` | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-63 | DUP-1, DUE-6 | Rahul Mehta, `fix pagination bug` | 09-15 — `[ ]`; 09-22 `Wednesday` → 09-23 `[ ]` | not done; due 2026-09-23 | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-64 | DUP-1, 3 | Meera Iyer, `send acme procurement form` | 09-22 `2026-09-25` `[ ]`; 10-01 — `[x]` | done; due 2026-09-25 (OI 1) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-65 | DUP-1 | Priya Nair, `prepare renewal onepager` | 09-28 `Friday` → 10-02 `[ ]`; 10-14 — `[ ]` | not done; due 2026-10-02 (OI 1) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-66 | DUP-1, 3 | Priya Nair, `notify customers about maintenance window` | 09-29 `2026-10-05` `[ ]`; 10-08 — `[x]` | done; due 2026-10-05 (OI 1) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-67 | DUP-1, DUE-6 | Karan Joshi, `freeze invoice edits` | 09-29 `from 9 Oct` → 10-09 `[ ]`; 10-08 `from 9 Oct` → 10-09 `[ ]` | not done; due 2026-10-09; history `[]` (OI 1) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-68 | DUP-3 | Karan Joshi, `approve q4 cloud spend` | 09-30 `2026-10-02` `[ ]`; 10-02 — `[X]` | done; due 2026-10-02 (OI 1). This is the §12 row "done in one note, open in an earlier note" | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-69 | DUP-1, 3 | Rahul Mehta, `deploy beta to staging` | 10-01 `Friday` → 10-02 `[ ]`; 10-06 `tomorrow` → 10-07 `[ ]`; 10-13 — `[x]` | done; due 2026-10-07 (OI 1); history `[2026-10-02]` | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-70 | DUP-3 | the 18 items above | 11 are done (TC-DUP-52, 53, 54, 55, 57, 58, 59, 64, 66, 68, 69) and 7 are not (56, 60, 61, 62, 63, 65, 67) | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-71 | DUP-4 | `…09-17` `Priya to sign off the cutover checklist` and any Priya Nair or Priya Shah item with a similar task | the ambiguous item is its own item and is not merged into either person's | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-72 | DUP-5 | Anita Desai: `share first wireframes` (`…09-01`) | stays a separate item from TC-DUP-62 | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-73 | DUP-5 | Rahul Verma: `start SSO spike` (`…10-05`) | stays a separate item from TC-DUP-60 | `test_DUP_golden_corpus_rows` | G | READY |
| TC-DUP-74 | DUP-1 | all items | 97 items in total; 18 with 2 or 3 sources, 79 with exactly 1 source; 13 items done in total (the 11 merged items above plus the single checked items `Karan to revoke access…` and `Lena to update the Acme account notes`) | `test_DUP_golden_corpus_rows` | G | READY |

## Coverage

| Requirement | Cases |
|---|---|
| DUP-1 | TC-DUP-01 to 14, 17, 20 to 21, 28 to 29, 49 to 51, 52 to 69, 74 |
| DUP-2 | TC-DUP-46 to 48 |
| DUP-3 | TC-DUP-30 to 38, 52 to 59, 64 to 66, 68 to 70 |
| DUP-4 | TC-DUP-15, 16, 18, 22, 71 |
| DUP-5 | TC-DUP-23 to 27, 72, 73 |
| DUE-6 | TC-DUP-39 to 45, 60 to 63, 67 |
| OWN-9 | TC-DUP-19 |
