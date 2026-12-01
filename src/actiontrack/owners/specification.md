# `owners` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | OWN-1..9, FUP-5, Q3, Q7 |
| **Depends on** | `config` (roster emails, alias map) |
| **Source of truth** | [requirements.md](../../../requirements.md) §6 |

## 1. Purpose

Turn a raw owner phrase into **one** of: a person, a group, unassigned, or **ambiguous** (with the candidate list). Also resolve the `--owner` / `followup` command-line argument. Same-first-name people (two Priyas, two Rahuls) are the reason this module exists.

## 2. Scope

**In:** phrase recognition, attendee-then-roster matching, qualifiers, aliases, multi-owner and supporter splitting, argument resolution.
**Out:** extracting the phrase from a line (`parser`), creating one item per owner (`ingest`), email lookup (`followup` via `config`).

## 3. Contract (proposed)

- `resolve(phrase, attendees, roster) → Resolution`: `owners` (list; one entry per person for `A & B`), `collaborators` (from `X (with Y)`), each owner being `Person(full_name)`, `Group(kind)`, `Unassigned`, or `Ambiguous(candidates)`.
- `resolve_argument(text, roster) → Person`, or raises `AmbiguousOwner(candidates)` or `UnknownOwner`.
- The **roster** is the union of every attendee name from all ingested notes and the names in the config email map (glossary).

## 4. Rules

- **OWN-1** Recognise: first name; first name plus last initial (`Priya N.`); handle (`@anita`); full name; group (`Everyone`, `Team`); unassigned (`Someone`, `TBD`, none); several owners (`Anita & Rahul`); supporter in parentheses (`Lena (with Priya)`).
- **OWN-2** Order: (1) match against the meeting's attendees; (2) only if there is **no** attendee match, match against the roster. Exactly one match resolves to the canonical full name.
- **OWN-3** Two or more matches and no qualifier → **ambiguous**, with the candidate list. No guessing. No merging of two people.
- **OWN-4** A last-initial or full-name qualifier resolves an ambiguous first name. **Never resolve by elimination** (e.g. "the other Priya was named on another line").
- **OWN-5** Group owners are `owner_kind = group`. They appear in `list`. They are never sent a follow-up (Q7).
- **OWN-6** `A & B to …`: each person is resolved independently and gets their own item. `X (with Y) to …`: X owns, Y is a collaborator.
- **OWN-7** No owner → `owner = null`, shown as `(unassigned)`.
- **OWN-8** The command-line argument accepts a full name, or a first name that matches **exactly one** roster person, case-insensitively. More than one match → fail, exit 2, print the candidates. Never pick one, never return a union.
- **OWN-9** Resolution never changes the identity of unrelated people (DUP-4).
- **Q3 (resolved)** Ambiguous items are flagged, never guessed. A config alias file may resolve them. The alias is an explicit user decision, not a guess.

## 5. Worked examples (from the corpus)

| Phrase | Meeting context | Result |
|---|---|---|
| `Priya` | attendees include Priya Nair and Priya Shah | Ambiguous(Priya Nair, Priya Shah) |
| `Priya N.` / `Priya S.` | same meeting | Priya Nair / Priya Shah |
| `Rahul` | `…10-07-standup`, both Rahuls present | Ambiguous(Rahul Mehta, Rahul Verma) |
| `Rahul` | `…09-23-standup`, no attendee list | Roster has two Rahuls: Ambiguous |
| `Sam` | `…09-23-standup`, no attendee list | Roster has one Sam: Sam Okafor |
| `@anita` | `…09-18-design-review` | Anita Desai |
| `Anita & Rahul` | only Rahul Mehta attends | two owners: Anita Desai, Rahul Mehta |
| `Lena (with Priya)` | | owner Lena Fischer; collaborator Priya |
| `Someone`, `TBD` | `…09-10`, `…09-18` | Unassigned |
| `Everyone`, `Team` | `…09-18`, `…09-30-q4-offsite`, `…10-01` | Group |

## 6. Tests required

Table-driven, one row per example above: `test_OWN_1_*` (each phrase form), `test_OWN_2_attendees_before_roster`, `test_OWN_3_two_priyas_is_ambiguous`, `test_OWN_3_never_merges_two_people`, `test_OWN_4_qualifier_resolves`, `test_OWN_4_no_resolution_by_elimination`, `test_OWN_5_group_kind`, `test_OWN_6_multi_owner_and_supporter`, `test_OWN_7_unassigned`, `test_OWN_8_argument_exact_match`, `test_OWN_8_argument_ambiguous_lists_candidates`, `test_OWN_8_argument_case_insensitive`, `test_OWN_9_resolution_does_not_change_identity`. The elimination case needs a dedicated fixture.

## 7. Module practices

- Return a typed result (a small sealed set of dataclasses). Never return a bare string that could be a name or a marker.
- Matching is deterministic and independent of dict or set order. Candidate lists are sorted.
- Match names by comparing normalised tokens (case-folded, whitespace collapsed, trailing `.` removed from initials). Never use fuzzy or substring matching.
- A qualifier that matches nobody is a warning and falls through to the roster step (OWN-2). It never picks the "closest" name.

## 8. Open items

1. ~~**`Team` conflict in the requirements.**~~ **Resolved 2026-12-01.** `Team` is a group owner, like `Everyone` (OWN-1, OWN-5, Q7). The §12 row was corrected in requirements v0.3 and recorded in `CHANGELOG.md`. `…10-01-quote-portal-weekly.md` ("Team to decide on the launch date") is now a fixture for the group case.
2. **Handle meaning.** Is `@anita` matched on first name, or defined in the alias map? Proposed: first-name match like any other, with the alias map as the override.
3. **Alias file format.** Key (phrase? phrase plus note?) and scope. Proposed: `phrase → full name`, applied only when the phrase would otherwise be ambiguous.
4. **Argument matching nobody** (OWN-8 only covers many), and whether qualifier forms such as `Priya N.` are accepted as arguments (OWN-8 names only a full name or a first name). Proposed: `UnknownOwner`, exit 1 (see `cli`); qualifier forms are not accepted, so the user must give the full name.
5. **Collaborator that is ambiguous** (`Lena (with Priya)` in a two-Priya meeting). Proposed: record as ambiguous collaborator, never guess.
6. Should `list --owner Priya Nair` include items whose ambiguity set contains her? (See `listing` open item 2.)
7. **A phrase that matches nobody** (found while writing `test_cases.md`): `Zed to …` (not in the roster), `Everybody`, `Anita and Rahul`, `Desai`. OWN-1 to OWN-7 give no result type for it. Proposed: `Unassigned`, with the raw phrase kept and a warning, counted as unowned in the ingest report. Never the closest name.
