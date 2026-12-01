# `parser` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | PARSE-1..6 |
| **Depends on** | none (pure functions) |
| **Source of truth** | [requirements.md](../../../requirements.md) §5 "Recognising items" |

## 1. Purpose

Find action-item lines in a note and split each into raw owner phrase, task text and raw due phrase. It does **not** resolve owners or dates.

## 2. Scope

**In:** checkbox lines, table rows, `ACTION:` lines, exclusion zones, splitting, checked state, source line number.
**Out:** deciding who an owner is (`owners`), what a due phrase means (`dates`), merging (`dedup`).

## 3. Contract (proposed)

Input: the note text (and the line where metadata ends). Output: an ordered list of `RawItem`: `line` (1-based, in the file), `kind` (`checkbox` / `table` / `action`), `checked` (bool), `owner_phrase` (or `None`), `task` (full wording), `due_phrase` (or `None`), `raw_line`.

## 4. Rules

- **PARSE-1** A line starting with `-`, `*` or `+`, then `[ ]` (open) or `[x]` / `[X]` (done), is an item. Recognised anywhere in the note, not only under "Action items", and at any nesting depth. Nested sub-items are separate items.
- **PARSE-2** Never extract from blockquotes (`>`), fenced code blocks, inline code or HTML comments. This includes multi-line HTML comments.
- **PARSE-3** Free-form text is accepted. A line that does not fit `<owner> to <task>` is stored with owner unknown. Nothing is dropped.
- **PARSE-4** A table row under an `Owner | Action | Due` header, and a line starting `ACTION:`, are items with status open.
- **PARSE-5** Split into owner phrase, task text and optional due phrase. Separators include `by`, `on`, `from`, `—`, `-` and `,`. The task keeps its full wording. The raw due phrase is kept.
- **PARSE-6** A checked box means done as of the date of that note (the caller attaches the date).

## 5. Edge cases (from requirements §12)

| Case | Fixture | Expected |
|---|---|---|
| Marker variants `*`, `+`, `[X]` | `…10-02-finance-sync`, `…09-30-q4-offsite` | All items found |
| Items outside "Action items", nested | `…09-30-q4-offsite` | Found |
| Table row and `ACTION:` line | `…09-30-q4-offsite` | Found, status open |
| Quoted wish plus real item | `…09-21-incident-review` | "Refund affected customers" appears once |
| Template inside a code fence | `…10-09-security-review` | No item |
| HTML comment | `…10-09-security-review` ("Sam to buy hardware tokens") | No item |

## 6. Tests required

`test_PARSE_1_marker_variants`, `test_PARSE_1_any_heading_any_depth`, `test_PARSE_1_nested_items_are_separate`, `test_PARSE_2_blockquote_fence_inline_code_html_comment` (one case each, plus a multi-line comment), `test_PARSE_3_free_form_line_kept_unowned`, `test_PARSE_4_table_row`, `test_PARSE_4_action_line`, `test_PARSE_5_split_table` (table-driven: every separator, dashes inside task text, no due phrase), `test_PARSE_6_checked_state`. Golden: every parser row of §12.

## 7. Module practices

- This is the highest-risk text code in the tool. Keep the zone tracking (fence open/closed, comment open/closed) in one small state machine, separate from the splitting.
- A line that is inside a zone is skipped **before** any checkbox test. Never "fix up" afterwards.
- Preserve the original line number for every item (DUP-2 needs it).
- Do not normalise the task text here. `dedup` owns normalisation.
- Unclosed fences or comments: treat the rest of the file as inside the zone and return a warning. Do not guess where it ended.

## 8. Open items

1. **Where the owner phrase ends.** `<owner> to <task>` splits on the first ` to `, but a free-form line such as "Update wireframes to match the new brand" would give owner phrase "Update wireframes". Proposed: `parser` proposes a candidate, `owners` validates it, and if it is not a valid owner phrase the whole text is the task with owner unknown (PARSE-3).
2. **Due phrase boundary.** The separator list has no `for`, yet `for November` (A6) must keep its raw phrase with `due = null` (DUE-5). Does the parser treat `for …` as a due-phrase candidate? Needs a decision.
3. **What the stored fields contain.** (a) Is the raw due phrase `Friday` or `by Friday`? Proposed: without the separator word, so `dates` gets clean input. (b) Does the task text still contain the due phrase? PARSE-5 says the task "keeps its full wording", but DUP-1 says normalisation "removes the due phrase" from the task, which implies it is still there. Proposed: the task excludes the due phrase (DUP-1 then removes nothing for parsed items, and stays as a safety net).
4. Is `ACTION:` case-sensitive, and may it be indented? Proposed: case-sensitive `ACTION:` after optional indentation.
5. The text of a table `Due` column: ISO only (DUE-2 table) or any phrase? Proposed: pass the cell through to `dates` unchanged.
6. **Lines in the corpus that the PARSE-5 separator list does not cover** (found while writing `test_cases.md`). The expected result for each needs a decision:
   - (a) `@anita: audit colour contrast on the dashboard by Mon` (`…09-18`) uses `@handle:` and has no ` to `. Without a rule it falls under PARSE-3 (owner unknown), yet §12 says `@anita` resolves to Anita Desai. Proposed: `@handle:` is an owner marker like ` to `.
   - (b) `ACTION: Karan to circulate the offsite summary tomorrow` (`…09-30-q4-offsite`) ends in a bare `tomorrow` with no separator, yet §12 says `ACTION:` lines are found "with owners and dates". Proposed: a bare trailing phrase that `dates` recognises is the due phrase.
   - (c) `Lena to run the customer survey, results due 15 October`: the comma is followed by extra words before the date. Proposed: raw due phrase `results due 15 October`, which `dates` does not recognise, so `due = null` with a warning (never guess).
   - (d) `Sam to cut cloud costs by 10% — proposal by 2026-10-09`: the first `by` is not a date. Proposed: the due phrase is the last separator-introduced phrase (`2026-10-09`); `by 10%` stays in the task text.
