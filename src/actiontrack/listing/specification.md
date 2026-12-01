# `listing` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | LIST-1..6, OWN-7, OWN-8 |
| **Depends on** | `store`, `status`, `owners` |
| **Source of truth** | [requirements.md](../../../requirements.md) §9 `list` |

## 1. Purpose

Show the tracked items with filters. This is how unowned, ambiguous and undated items stay visible ("nothing gets lost").

## 2. Scope

**In:** selecting, filtering, sorting and formatting rows; `--json`.
**Out:** reading SQL (`store`), computing status (`status`), resolving the `--owner` argument (`owners`).

## 3. Rules

- **LIST-1** One row per item: id, status, owner, task, due date, source file(s).
- **LIST-2** Filters: `--owner <name>` (OWN-8), `--status open|done|overdue` (STAT-1), `--due-before <YYYY-MM-DD>` (strictly before; items without a due date are **excluded** when this filter is used). Filters combine with AND.
- **LIST-3** Default sort: due date ascending, null dates last, then id.
- **LIST-4** Print **every** matching row. No truncation, no paging. (Cautionary tale: the quote-portal pagination bug in the `…09-15` notes.)
- **LIST-5** No matches: print a clear message, exit 0. Invalid `--status` or malformed date: exit 2 with a usage message.
- **LIST-6** `--json` emits the same rows as JSON.
- **OWN-7** A null owner is shown as `(unassigned)`. Group owners show their group name. Ambiguous owners are shown as ambiguous with the candidates, so they are never mistaken for resolved ones (Q3).
- Status in each row is derived with the injected "today" (STAT-1, NFR-1).

## 4. Output shape (proposed)

Text: one row per item, columns in the order of LIST-1. Never truncate task text. JSON: a list of objects with `id`, `status`, `owner` (string or `null`), `owner_kind`, `candidates` (for ambiguous), `task`, `due` (ISO or `null`), `sources` (list of `{file, line, meeting_date}`).

## 5. Edge cases

| Case | Expected | Req |
|---|---|---|
| `list --owner Priya` (two Priyas) | Exit 2, candidates listed | OWN-8 |
| `list --due-before 2026-10-01` | Excludes undated items | LIST-2 |
| `list --status overdue` with `--today` | Only not-done, due before today | STAT-1 |
| More than 50 rows | All printed | LIST-4 |
| `list --status bogus` | Exit 2 | LIST-5 |

## 6. Tests required

`test_LIST_1_row_fields`, `test_LIST_2_filters_and_combine`, `test_LIST_2_due_before_is_strict_and_excludes_null`, `test_LIST_3_sort_nulls_last_then_id`, `test_LIST_4_prints_more_than_50_rows` (use 200), `test_LIST_5_no_match_message_exit_0`, `test_LIST_5_invalid_status_and_date_exit_2`, `test_LIST_6_json_matches_text_rows`, `test_OWN_7_unassigned_label`, `test_OWN_8_owner_filter_ambiguous_exit_2`. The LIST-4 test is a regression test for the pagination bug the notes describe.

## 7. Module practices

- Sort in one function with an explicit key `(due is None, due, id)`. Never rely on the database's row order.
- No `LIMIT` anywhere in the queries this module issues.
- Format after filtering and sorting. Formatting never changes which rows appear.
- Text and JSON come from the same row objects, so they cannot drift apart.

## 8. Open items

1. JSON for **no matches**: `[]` with exit 0? Proposed: yes (the human message goes to stdout in text mode only).
2. **`--owner Priya Nair`** and items whose ambiguity set contains her: include them or not? Including is a "union"-like guess; excluding hides them. Needs a decision. (They remain visible in an unfiltered `list`.)
3. Exact text of the ambiguous-owner label (proposed: `Priya (ambiguous: Priya Nair | Priya Shah)`).
4. Should the message for no matches go to stdout or stderr (NFR-4)? Proposed: stdout, as it is the result.
