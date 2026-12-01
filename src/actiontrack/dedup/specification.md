# `dedup` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | DUP-1..5, DUE-6, DUP-3 (Q8), OWN-9 |
| **Depends on** | none (pure functions over resolved occurrences) |
| **Source of truth** | [requirements.md](../../../requirements.md) §8 |

## 1. Purpose

Notes repeat the same item across meetings with drifting wording and due dates. `dedup` merges those occurrences into one item, without ever merging different people and without losing the trail.

## 2. Scope

**In:** the identity key, normalisation, merged status, merged due date and history, source retention.
**Out:** assigning integer ids (`store`, DUP-6), resolving owners and dates (other modules).

## 3. Contract (proposed)

Input: occurrences in chronological order, each with resolved owner (or ambiguity set), task, due (or null) and raw phrase, checked flag, source (file, line, meeting date). Output: merged items with `sources`, `due`, `due_history`, `done`, `warnings`, and the identity key. `store` matches an item to an existing row by that key.

## 4. Rules

- **DUP-1** Same item = same resolved owner (or the same ambiguity set) **and** the same normalised task. Normalisation: lowercase; remove the due phrase, punctuation and articles (`a`, `an`, `the`); collapse whitespace.
  Example: "Priya to send the revised quote to Acme by Friday" and "Priya N. to send revised quote to Acme — by Friday" are one item.
- **DUP-2** Keep every occurrence as a source (file, line, meeting date).
- **DUP-3** If the latest-dated occurrence is checked, the item is done. If an earlier occurrence is checked and a later one is unchecked, the item **stays done** and a "reopened-looking" warning is logged (Q8).
- **DUP-4** Never merge across different people who share a first name, even with identical task text.
- **DUP-5** Similar but unequal tasks are **not** merged ("share first wireframes" vs "share updated wireframes"; "estimate SSO work" vs "start SSO spike"). The report MAY list them as possible duplicates.
- **DUE-6** When duplicates have different due dates, the date from the latest-dated occurrence wins. Earlier dates stay in `due_history`.
- **OWN-9** Owner resolution never changes the identity of unrelated people.
- Each `A & B` fan-out item is its own identity (one per person). The shared group reference is kept, not used for merging.

## 5. Edge cases (from requirements §12)

| Case | Fixture | Expected |
|---|---|---|
| Repeated, finally ticked | `…09-01`, `…09-08`, `…09-15` (revised quote to Acme) | One item, done |
| Different due dates | cloud budget `…09-01`, `…09-15`, `…09-22` | One item, latest due date wins |
| Done in a later note, open earlier | `…10-02` `[X]` approve Q4 cloud spend, `…09-30-standup` | One item, done |
| Same task, two people | `Priya to…` in `…09-17` | Not merged with the other Priya's items |
| Near-duplicate wording | wireframes, SSO items | Separate items |

## 6. Tests required

`test_DUP_1_normalisation_table`, `test_DUP_1_example_pair_is_one_item`, `test_DUP_2_all_sources_kept`, `test_DUP_3_latest_checked_is_done`, `test_DUP_3_earlier_checked_later_open_stays_done_and_warns`, `test_DUP_4_same_first_name_different_people_not_merged`, `test_DUP_5_similar_tasks_not_merged`, `test_DUE_6_latest_due_wins_history_kept`, `test_OWN_9_ambiguous_never_merges_with_resolved`. Golden: each row above. Property test: merging is order-stable for the same chronological input and idempotent when applied twice.

## 7. Module practices

- Pure and deterministic. Sort inputs by (meeting date, filename, line) before merging so the result never depends on call order.
- The identity key is a plain tuple built in one function; no other code builds keys.
- Normalisation is a single documented function with a table-driven test. Changing it is a behaviour change, so it needs a CHANGELOG line (it changes which items merge).
- Do not use fuzzy matching, similarity scores or stemming to merge. If a near-duplicate looks real, report it (DUP-5), never merge it.

## 8. Open items

1. **Latest occurrence has no due date.** Does `null` replace an earlier date (DUE-6 read literally), or does the latest occurrence *that has a due date* win? This is the common case in the corpus: the final "done" occurrence of an item usually repeats it with no due date (revised quote, cloud budget, staging, invoice export and others; 13 of the 18 merged items). Also: does `due_history` record an earlier date that equals the final due (an unchanged repeat)? Needs a decision.
2. **Ambiguous vs resolved.** "Priya to X" (ambiguous) and "Priya N. to X" in another meeting: separate items under DUP-1/OWN-3. Proposed: keep them separate and report as possible duplicates.
3. **Same meeting date in two notes.** Tie-break by filename (ties with `ingest` open item 1). Also where an occurrence with an unknown meeting date sorts: last, as in ING-5 (so it counts as the "latest occurrence")?
4. **Possible-duplicate listing** (DUP-5 MAY): leave out of v1, or define the similarity rule first.
5. **When an alias later resolves an ambiguous owner**, the item's key changes but its id must not (DUP-6). How `store` re-links is a design question.
