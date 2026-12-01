# `metadata` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | META-1..5 |
| **Depends on** | none (pure functions) |
| **Source of truth** | [requirements.md](../../../requirements.md) §5 "Metadata" |

## 1. Purpose

Extract the meeting date, attendees and title from one note.

## 2. Scope

**In:** the two metadata shapes, meeting-date formats, the filename fallback, attendee list, title.
**Out:** due-date phrases like `by Friday` (`dates`). Reading the file (`ingest`). Finding items (`parser`).

## 3. Contract (proposed; final signature goes in design.md)

Input: note text and filename. Output: `MeetingMetadata` with `date` (a `date` or `None`), `date_source` (`header` / `filename` / `unknown`), `attendees` (list of names, in order), `title` (or `None`), `warnings` (list of structured warnings), and the line where the metadata block ends (so `parser` can skip it).

## 4. Rules

- **META-1** The date comes from a `Date:` line or front-matter `date:`. Accepted formats: `YYYY-MM-DD`, `D Month YYYY`, `Weekday, D Month YYYY`. If the weekday contradicts the date, warn and trust the date.
- **META-2** An unparseable date (e.g. `sometime last week`) falls back to a leading `YYYY-MM-DD` in the filename, with a warning. No such prefix → date unknown.
- **META-3** Attendees come from the `Attendees:` line (comma-separated) or front-matter `attendees:` list. No list → empty list.
- **META-4** Title: the `# Meeting: …` heading or front-matter `title:`. Optional; display only.
- **META-5** A note with no recognisable metadata is still ingested: date from META-2, attendees empty, items flagged `undated` when the date is unknown.
- An impossible date (e.g. `2026-02-30`) counts as unparseable (META-2). It must not raise.

## 5. Examples from the corpus

| Input | Result |
|---|---|
| `Date: 2026-09-08` | 2026-09-08, source `header` |
| `Date: 9 September 2026` | 2026-09-09 |
| `Date: Monday, 14 September 2026` | 2026-09-14 (it is a Monday, no warning) |
| `Date: Tuesday, 14 September 2026` | 2026-09-14 plus a weekday warning |
| `Date: sometime last week` in `2026-10-03-sales-pipeline.md` | 2026-10-03, source `filename`, with a warning |
| front matter `attendees: [Anita Desai, Lena Fischer, Meera Iyer]` | the same three names as the header form |
| `2026-09-23-standup.md` (no `Attendees:`) | empty list |
| `untitled.md` | date `None`, source `unknown`, attendees empty |

## 6. Tests required

Table-driven: `test_META_1_date_formats`, `test_META_1_weekday_mismatch_warns_and_trusts_date`, `test_META_2_filename_fallback_warns`, `test_META_2_unknown_when_no_filename_date`, `test_META_3_header_and_front_matter_attendees_match`, `test_META_3_missing_attendees_is_empty`, `test_META_4_title_both_shapes`, `test_META_5_untitled_note`. Golden: every row of the §12 metadata cases.

## 7. Module practices

- Pure: no file access, no clock, no printing. Warnings are returned as data.
- Parse dates with explicit formats (`datetime.strptime` on a fixed month-name table, or small regexes). Never use a "guess the format" parser.
- Month names are matched case-insensitively against English names; locale must not influence results.
- Trim whitespace around attendee names and drop empty entries from trailing commas.

## 8. Open items

1. **Front-matter parsing without a dependency.** The corpus uses simple `key: value` lines and `[a, b]` lists. A small hand-written parser for that subset avoids adding PyYAML. Proposed: do that; ask before adding a YAML library. The same decision must fix two edge cases the requirements do not cover: front matter that is never closed (proposed: not front matter), and a note that has both front matter and a body `Date:` line (proposed: front matter wins).
2. **META-5 wording.** "Items are flagged `undated`" — does that mean the meeting date is unknown, or any note without header metadata (even if the filename gives a date)? Proposed: undated = meeting date unknown.
3. Are abbreviated months (`9 Sep 2026`) accepted in a *meeting* date? META-1 lists full `Month` only. Proposed: no, treat as unparseable.
