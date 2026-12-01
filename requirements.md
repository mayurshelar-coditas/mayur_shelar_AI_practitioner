# actiontrack — Requirements

| | |
|---|---|
| **Status** | Draft v0.4 — Q1–Q4 resolved; Q5–Q10 still open (§11). v0.4 records the open-item decisions for the first ten modules (§11, "Resolved module open items") |
| **Date** | 2026-12-01 |
| **Sources** | The problem statement (as pasted) and an analysis of all 36 files in `notes/` |
| **Method** | Spec-driven development. This file is the source of truth. See `CLAUDE.md`. |

Requirement IDs (`ING-1`, `OWN-3`, …) are stable. Tests, design decisions and tasks cite them. Do not renumber. If a requirement is dropped, mark it `[withdrawn]`.

Words used: **MUST** is mandatory. **SHOULD** is expected unless there is a recorded reason. **MAY** is optional.

---

## 1. Purpose

Team meeting notes pile up as markdown files. Action items get lost, and follow-up emails go out late or not at all. `actiontrack` is a small CLI that:

1. reads meeting notes and extracts the action items,
2. tracks each item's owner, due date and status,
3. drafts, but never sends, a follow-up email per owner in Gmail.

## 2. Scope

**In scope:** four commands: `ingest`, `list`, `done`, `followup`.

**Out of scope:**
- Sending email. The tool never sends.
- Editing or writing back to the markdown notes. Notes are read-only input.
- Calendar or task-manager integration, a web UI, multi-user sync, reminders and scheduling.
- Natural-language understanding beyond the patterns in §6 and §7.

## 3. Glossary

| Term | Meaning |
|---|---|
| **Note** | One `.md` file describing one meeting. |
| **Meeting date** | The date the meeting took place. It anchors relative due dates. |
| **Item** | One tracked action: owner, task, due date, status and sources. |
| **Occurrence** | One appearance of an item in a note. One item can have many occurrences. |
| **Roster** | The set of people known from attendee lists, plus the email map in config. |
| **Today** | The clock used to decide "overdue". It is overridable for tests (NFR-1). |
| **Draft** | A Gmail draft created through the Gmail MCP connector. It is never a sent message. |

## 4. What the notes actually look like

This is evidence from `notes/`, not requirements. It explains why the requirements in §5–§9 exist. The folder is the project's real-world test corpus.

| # | Observation | Examples in `notes/` | Drives |
|---|---|---|---|
| 1 | The folder has 36 files. 35 are `.md` and 1 is `.txt`. The `.txt` file contains a `- [ ]` line but is not a meeting note. | `2026-09-19-offsite-draft.txt` | ING-1 |
| 2 | Some `.md` files are unusable: one is empty and one is binary (PNG bytes). | `2026-09-09-notes-final-v2.md`, `scratch.md` | ING-2 |
| 3 | One note has no header, no date and no attendees. | `untitled.md` | META-5 |
| 4 | Metadata comes in two shapes: `# Meeting:` + `Date:` + `Attendees:` lines, or YAML front matter with `attendees: [a, b]`. | `2026-09-16-standup.md`, `2026-09-30-standup.md` | META-1..4 |
| 5 | Dates appear as `2026-09-08`, `9 September 2026`, `Monday, 14 September 2026` and `sometime last week`. | `…09-09-qa-standup`, `…09-14-onboarding-flow-design`, `…10-03-sales-pipeline` | META-1, META-2 |
| 6 | One note has no `Attendees:` line. | `2026-09-23-standup.md` | META-3, OWN-4 |
| 7 | Checkbox markers vary: `- [ ]`, `- [x]`, `- [X]`, `* [ ]`, `+ [ ]`. Nested sub-items exist. | `…10-02-finance-sync`, `…09-30-q4-offsite` | PARSE-1 |
| 8 | Checkboxes also sit under headings other than "Action items". Two items are not checkboxes at all: a markdown table row and an `ACTION:` line. | `…09-30-q4-offsite` | PARSE-1, PARSE-4 |
| 9 | Lines that look like items but are not actions: a quoted wish, a fenced-code template, a commented-out line. | `…09-21-incident-review`, `…10-09-security-review` | PARSE-2 |
| 10 | Due dates are mostly relative or partial: `by Friday`, `by Wed`, `by tomorrow`, `by EOD tomorrow`, `by end of next week`, `by next Tuesday`, `mid-October`, `Oct 3rd`, `10 Sep`, `from 9 Oct`, `by end of month`, `for November`. | many | DUE-* |
| 11 | The same item is repeated across 2–3 meetings, with wording and due-date drift. Later notes tick it done. Examples: revised quote to Acme, cloud budget, staging environment, invoice export, welcome-email copy, beta deploy, CTO call. | `…09-01` → `…09-08` → `…09-15` | DUP-* |
| 12 | Two Priyas (Nair, Shah) and two Rahuls (Mehta, Verma). Some meetings have both in the room. Disambiguation shows up as `Priya N.`, `Priya S.` and `@anita`. | `…09-17`, `…09-29`, `…09-30-q4-offsite`, `…10-07-standup` | OWN-* |
| 13 | Owner is missing or non-personal: `Someone to…`, `TBD to…`, `Everyone to…`, `Team to…`, `Anita & Rahul to…`, `Lena (with Priya) to…`. | `…09-10`, `…09-18`, `…09-30`, `…10-01` | OWN-5..7 |
| 14 | Many items have no due date at all. | many | DUE-5, STAT-1 |
| 15 | Notes contain no email addresses. | all | FUP-4 |
| 16 | `…09-18-design-review.md` says that nobody has written the changelog since August. The incident note records a double charge caused by retrying a call without an idempotency key. | `…09-21-incident-review` | Engineering practices in `CLAUDE.md`, FUP-7 |

## 5. Ingest — `actiontrack ingest <folder>`

**Files**

- **ING-1** The tool MUST process every `*.md` file directly inside `<folder>`. It MUST ignore other extensions and count them in the report. (Recursion is open question Q5.)
- **ING-2** The tool MUST NOT abort when a single file is empty, binary, not valid UTF-8 or unreadable. It MUST skip that file, warn on stderr with the filename and reason, and continue.
- **ING-3** Ingest MUST be idempotent. Running it twice on the same folder produces the same store, with no new items, no duplicates and no status regression.
- **ING-4** Re-ingesting a note that was edited MUST update the store. For example, a box ticked since the last run marks the item done.
- **ING-5** The tool MUST process notes in chronological order of meeting date, not filesystem or filename order, so "latest occurrence wins" is deterministic. Undated notes sort by filename date, then last.
- **ING-6** Every run MUST print a report on stdout: files read, files skipped (with reasons), items found, new, merged, unowned, ambiguous-owner, undated, and warnings.
- **ING-7** `--dry-run` MUST print the same report and MUST NOT write to the store.
- **ING-8** A missing or non-directory `<folder>` is a fatal error (exit code 1, NFR-3).

**Metadata**

- **META-1** The meeting date MUST come from a `Date:` line or front-matter `date:`. Accepted formats: `YYYY-MM-DD`, `D Month YYYY`, and `Weekday, D Month YYYY`. If the weekday contradicts the date, the tool MUST warn and trust the date.
- **META-2** If the date is unparseable (e.g. `sometime last week`), the tool MUST fall back to a leading `YYYY-MM-DD` in the filename and warn. If neither exists, the meeting date is unknown (see DUE-5).
- **META-3** Attendees MUST come from the `Attendees:` line (comma-separated) or front-matter `attendees:` list. A missing list means an empty attendee list.
- **META-4** The title is the `# Meeting: …` heading or front-matter `title:`. It is optional and used for display only.
- **META-5** A note with no recognisable metadata (e.g. `untitled.md`) is still ingested. Its meeting date comes from META-2, its attendees are empty, and its items are flagged `undated`.

**Recognising items**

- **PARSE-1** A checkbox line is an item. It starts with `-`, `*` or `+`, followed by `[ ]` (open) or `[x]`/`[X]` (done). It MUST be recognised anywhere in the note, not only under an "Action items" heading, and at any nesting depth. Nested sub-items are separate items.
- **PARSE-2** The tool MUST NOT extract checkbox-like text inside blockquotes (`>`), fenced code blocks, inline code or HTML comments.
- **PARSE-3** Free-form text is accepted. A line that doesn't fit `<owner> to <task>` is still stored, with owner unknown.
- **PARSE-4** A table row under an `Owner | Action | Due` header, and a line starting `ACTION:`, are also items with status open.
- **PARSE-5** The line splits into owner phrase, task text and an optional due phrase. Separators include `by`, `on`, `from`, `—`, `-` and `,`. The task text keeps its full wording. The raw due phrase is kept.
- **PARSE-6** A checked box means status done at the date of that note.

## 6. Owners (including same first names)

- **OWN-1** The tool MUST recognise these owner phrases:
  - first name: `Priya`
  - first name plus last initial: `Priya N.`
  - handle: `@anita`
  - full name
  - group: `Everyone`, `Team`
  - unassigned: `Someone`, `TBD`, or no owner
  - several owners: `Anita & Rahul`
  - supporter in parentheses: `Lena (with Priya)`
- **OWN-2** Resolution order: (1) a match against the meeting's attendees; (2) only if the meeting has no attendee match, a match against the roster. Exactly one match resolves to the canonical full name (e.g. `Priya Nair`).
- **OWN-3** If two or more people match (Priya Nair or Shah, Rahul Mehta or Verma) and nothing qualifies the name, the owner MUST be stored as **ambiguous**, with the candidate list. The tool MUST NOT guess, and MUST NOT merge two people into one.
- **OWN-4** A last-initial or full-name qualifier (`Priya N.`, `Priya Shah`) resolves an otherwise ambiguous first name. The tool MUST NOT resolve by elimination (for example, "the other Priya was named on another line").
- **OWN-5** Group owners (`Everyone`, `Team`) are stored with `owner_kind = group`. They appear in `list`. They are never sent a follow-up (Q7).
- **OWN-6** For `A & B to …`, the tool MUST create one item per owner, linked by a shared group reference, so each person's status is independent. For `X (with Y) to …`, X is the owner and Y is recorded as a collaborator, not an owner.
- **OWN-7** An item with no owner is stored with `owner = null`. `list` MUST show it as `(unassigned)`. The follow-up and ingest reports MUST count unowned and ambiguous items so they stay visible.
- **OWN-8** `list --owner` and `followup` MUST accept a full name, or a first name that matches exactly one roster person (case-insensitive). If the argument matches more than one person, the command MUST fail with exit code 2 and print the candidates. It MUST NOT silently pick one or return a union.
- **OWN-9** Owner resolution MUST NOT alter the dedup identity of unrelated people. See DUP-4.

## 7. Due dates and status

- **DUE-1** Each item stores the resolved due date (ISO `YYYY-MM-DD`, or null) and the raw due phrase.
- **DUE-2** Phrases to resolve, using the meeting date as anchor:

  | Phrase | Resolution |
  |---|---|
  | `2026-09-08` | as given |
  | `10 Sep`, `15 October`, `Oct 3rd`, `Wed 16 Sep`, `from 9 Oct` | day and month as given, year from the meeting date |
  | `Friday`, `Wed`, `Mon` | first such weekday strictly after the meeting date |
  | `tomorrow`, `EOD tomorrow` | meeting date + 1 |
  | `EOD`, `today` | meeting date |
  | `next Tuesday` | that weekday in the following calendar week (Mon–Sun) |
  | `end of next week` | Friday of the following calendar week |
  | `mid-October` | the 15th of that month |
  | `end of month` | last day of the meeting's month |
  | table `Due` column | ISO date |

- **DUE-3** Resolved dates are always stored as absolute ISO dates, never as relative text.
- **DUE-4** A year-less date takes the meeting's year. If the result is more than 6 months before the meeting date, the tool rolls it to the next year.
- **DUE-5** A phrase that is unrecognised (e.g. `for November`), or a relative phrase with an unknown meeting date, MUST give `due = null`. The raw phrase is kept and a warning is logged. The tool MUST NOT guess.
- **DUE-6** When duplicates carry different due dates, the date from the latest-dated occurrence wins. The earlier dates stay in the item's history.
- **STAT-1** Status has exactly three values: `open`, `done`, `overdue`.
  - `overdue` is derived, never stored: not done and `due < today`.
  - An item due today is `open`.
  - An item with no due date is never overdue.
  - `open` therefore means not done and not past due (Q9).
- **STAT-2** "Today" comes from the system date, or from `--today YYYY-MM-DD` or `ACTIONTRACK_TODAY` when given (NFR-1).
- **STAT-3** A manual `done` MUST survive re-ingest. The tool never un-does it.

## 8. Duplicates

- **DUP-1** Two occurrences are the same item when they have the same resolved owner (or the same ambiguity set) **and** the same normalised task. Normalisation: lowercase; remove the due phrase, punctuation and articles (`a`, `an`, `the`); collapse whitespace. Example: "Priya to send the revised quote to Acme by Friday" and "Priya N. to send revised quote to Acme — by Friday" are one item.
- **DUP-2** Merged occurrences MUST all be kept as sources (file, line, meeting date), so the item can be traced to every meeting that mentioned it.
- **DUP-3** Merged status: if the latest-dated occurrence is checked, the item is done. If an earlier occurrence is checked and a later one is unchecked, the item stays done and the tool logs a "reopened-looking" warning (Q8).
- **DUP-4** Items MUST NOT merge across different people who share a first name, even when the task text is identical.
- **DUP-5** Similar but unequal tasks (e.g. "share first wireframes" vs "share updated wireframes"; "estimate SSO work" vs "start SSO spike") are NOT merged. The ingest report MAY list them as possible duplicates.
- **DUP-6** Each item has a stable integer `id`, assigned at first insertion. It is never reused or renumbered, including after re-ingest or after an owner is later resolved.

## 9. Commands

### `actiontrack list`

- **LIST-1** Print one row per item: id, status, owner, task, due date, source file(s).
- **LIST-2** Filters: `--owner <name>` (OWN-8), `--status open|done|overdue` (STAT-1), `--due-before <YYYY-MM-DD>` (strictly before; items without a due date are excluded when this filter is used). Filters combine with AND.
- **LIST-3** Default sort: due date ascending, null dates last, then id.
- **LIST-4** `list` MUST print every matching row. No silent truncation or paging (the quote-portal pagination bug in `notes/…09-15` is the cautionary tale).
- **LIST-5** No matches: print a clear message, exit 0. Invalid `--status` or malformed date: exit 2 with a usage message.
- **LIST-6** `--json` SHOULD emit the same rows as JSON, for tests and scripting.

### `actiontrack done <id>`

- **DONE-1** Marks the item done and records when. Marking an already-done item is a no-op that prints a message and exits 0.
- **DONE-2** An unknown id exits 1 with a message that names the id.

### `actiontrack followup <owner>`

- **FUP-1** Collect that owner's open and overdue items. Done items are excluded. If there are none, create nothing and say so.
- **FUP-2** The draft is a plain-text email that is easy to scan. It has a clear subject (e.g. "Your open action items — <name>"), an **Overdue** section first (with days overdue), then **Open**. For each item it gives the task, the due date and the originating meeting title and date.
- **FUP-3** The draft MUST be created through the Gmail MCP connector's create-draft operation. The tool MUST NOT send. No code path may call a send operation, and the connector call is wrapped so only create-draft is allowed. A test MUST assert this.
- **FUP-4** The recipient comes from a config roster (name → email). If the owner has no email, the tool MUST NOT guess: it creates no draft and exits 1 with a message saying how to add the address.
- **FUP-5** An ambiguous first-name argument fails per OWN-8. The error lists the candidates.
- **FUP-6** `--dry-run` prints the exact draft (recipient, subject, body) and makes no MCP call.
- **FUP-7** Creating drafts MUST be idempotent. The tool records, per owner, a hash of the item set and the returned draft id. Re-running with an unchanged item set does not create a second draft. `--force` overrides. (Practice from the 2026-09-21 incident: a retried call without an idempotency key caused a double charge.)
- **FUP-8** A draft contains only the recipient's own items. It never includes other people's items or discussion text from the notes (the security review note says some content must stay inside a small group).
- **FUP-9** *(depends on Q6)* `followup --all` creates one draft per owner who has open or overdue items. It skips unowned, group and ambiguous items and lists them at the end so they are not lost.
- **FUP-10** If the connector call fails, the tool exits 1 with the connector's error. It does not record a draft as created.

## 10. Non-functional requirements

- **NFR-1 Determinism.** The same notes and the same "today" always give the same output. Tests never depend on the real clock.
- **NFR-2 Storage.** The store is a single local file. Its path is configurable. The tool MUST back the store up before any schema migration or destructive operation, and the rollback path is written down in `design.md`.
- **NFR-3 Exit codes.** `0` success (warnings allowed), `1` runtime or not-found errors, `2` usage errors (bad flag, invalid value, ambiguous owner argument).
- **NFR-4 Output.** Results go to stdout. Warnings and errors go to stderr. Error messages say what to do next.
- **NFR-5 Security and privacy.** No credentials, tokens or real email addresses in the repo or in test fixtures. Gmail auth belongs to the connector. Network access happens only in `followup`, only to the configured MCP server. Dependencies are kept minimal and patched.
- **NFR-6 Testing.** Every requirement ID has at least one automated test. `notes/` is used as the golden corpus, and every row in §12 has a test. Each bug fix lands with a regression test.
- **NFR-7 Performance.** Ingesting the current 36-file corpus completes in under 2 seconds on a laptop. Ingesting 1,000 notes completes in under 30 seconds.
- **NFR-8 Documentation.** `README.md` (usage and runbook), `design.md` (architecture and decisions) and `CHANGELOG.md` are updated with every change.

## 11. Assumptions and open questions

**Assumptions** (the defaults used above; change them if wrong)

| # | Assumption |
|---|---|
| A1 | Notes are UTF-8 markdown, read-only to the tool. |
| A2 | Dates have day precision only. No times or time zones. |
| A3 | A roster email map lives in a TOML config file that the user maintains (D-CFG-1). |
| A4 | `done` is sticky (STAT-3, DUP-3). |
| A5 | `from 9 Oct` (freeze invoice edits from…) is treated as a due date of 9 Oct. |
| A6 | `for November` (schedule the QBR for November) is not a deadline, so it is not parsed (DUE-5). |

**Open questions** (answers will change this spec)

| # | Question | Default used above |
|---|---|---|
| Q1 | ~~Which language and runtime?~~ **Resolved 2026-12-01** | Python 3.12, SQLite store, `pytest`, official MCP Python SDK |
| Q2 | ~~How does the CLI call the Gmail MCP connector, and where do recipient emails come from?~~ **Resolved 2026-12-01** | The CLI is an MCP client for a configured Gmail MCP server. Emails come from the config roster (FUP-4). |
| Q3 | ~~What happens to items whose owner is ambiguous?~~ **Resolved 2026-12-01** | Flag, never guess: stored as ambiguous, shown in `list`, excluded from follow-ups, counted in reports. A config alias file can resolve them. No fifth command. |
| Q4 | ~~Should table rows and `ACTION:` lines count as items? Should undated, header-less notes like `untitled.md` count?~~ **Resolved 2026-12-01** | Yes to both (PARSE-4, META-5) |
| Q5 | Is `ingest` recursive? | No, top level only (ING-1) |
| Q6 | Does `followup` need `--all` (one draft per owner)? The pasted statement is cut off here. | Yes, as SHOULD (FUP-9) |
| Q7 | Should `Everyone` or `Team` items fan out to each attendee? | No. Group items are never sent (OWN-5). |
| Q8 | Can a later unchecked repeat reopen a done item? | No, warn only (DUP-3) |
| Q9 | Does `--status open` include overdue items? | No. The three statuses are mutually exclusive (STAT-1). |
| Q10 | Please paste the complete original problem statement. | See "Source gaps" below. |

### Resolved module open items (2026-12-01)

The user answered the open items of the ten modules `status`, `config`, `metadata`, `parser`, `dates`, `owners`, `dedup`, `store`, `ingest` and `listing`. Answers marked *(proposed)* accepted the answer proposed in the module `specification.md`. Answers marked *(recommended)* accepted a recommendation made in chat where the spec had no proposal. The IDs below are stable. Requirements affected are named so the traceability stays intact.

| ID | Module | Decision | Req |
|---|---|---|---|
| D-STAT-1 | status, cli | `--today` beats `ACTIONTRACK_TODAY`, which beats the system date *(proposed)* | STAT-2 |
| D-CFG-1 | config | Config format is **TOML**, read with the standard library `tomllib`. No new dependency. A3 now reads "TOML" *(proposed)* | A3 |
| D-CFG-2 | config, cli | Config file is chosen by `--config <path>`, else env `ACTIONTRACK_CONFIG`, else `./actiontrack.toml`. A missing file is not an error for commands that do not need it *(recommended)* | NFR-2 |
| D-CFG-3 | config, owners | Aliases live in the same TOML file, in an `[aliases]` table (`"Priya" = "Priya Nair"`). Keys match case-insensitively. The target must be a roster name *(recommended)* | Q3 |
| D-CFG-4 | config | A roster person may be listed without an email. In the file an empty string means "no email" *(proposed; the empty-string syntax is an implementation detail)* | OWN-2, FUP-4 |
| D-CFG-5 | config, gmail | The allowed Gmail server keys stay **open** until the `gmail` module is specified against a real server. Until then a `[gmail]` section is checked only for credential-looking keys and values | NFR-5 |
| D-CFG-6 | config | Default store path is `./actiontrack.db`. A `store_path` key in the config file overrides it. No separate flag or env var in v1 *(recommended)* | NFR-2 |
| D-META-1 | metadata | Front matter is parsed by a small hand-written parser for `key: value` lines and `[a, b]` lists. Front matter that is never closed is not front matter. When front matter and a body `Date:` line both exist, front matter wins *(proposed)* | META-1, META-3 |
| D-META-2 | metadata, ingest | "Undated" (META-5) means the meeting date is unknown *(proposed)* | META-5 |
| D-META-3 | metadata | Abbreviated months (`9 Sep 2026`) are not accepted in a *meeting* date. They are unparseable and fall back to the filename (META-2) *(proposed)* | META-1 |
| D-PARSE-1 | parser, ingest | The parser proposes an owner phrase (text before the first ` to `). `owners` validates it. If it matches nobody, the whole text is the task and the owner is unknown (PARSE-3) *(proposed)* | PARSE-3 |
| D-PARSE-2 | parser | `for …` is **not** a due-phrase separator. `for November` and `for Saturday 10 Oct` stay in the task text and the item has no due phrase *(recommended)*. `dates` still returns `null` plus a warning if it is handed `for November` (DUE-5) | PARSE-5, DUE-5, A6 |
| D-PARSE-3 | parser | The raw due phrase excludes the separator word (`Friday`, not `by Friday`). The task text excludes the due phrase. DUP-1 normalisation still removes a due phrase if one is present *(proposed)* | PARSE-5, DUP-1 |
| D-PARSE-4 | parser | `ACTION:` is case-sensitive and may be indented *(proposed)* | PARSE-4 |
| D-PARSE-5 | parser | A table `Due` cell is passed through unchanged to `dates` *(proposed)* | PARSE-4 |
| D-PARSE-6 | parser | (a) `@handle:` is an owner marker like ` to `. (b) A bare trailing `tomorrow`, `today`, `EOD` or `EOD tomorrow` is the due phrase. (c) `, results due 15 October` keeps the whole text after the comma as the raw due phrase. (d) When several separators occur, the last separator whose following text contains a date-like word or digit introduces the due phrase; earlier ones (`by 10%`) stay in the task *(proposed; the date-like test is an implementation of "the last separator-introduced phrase")* | PARSE-5 |
| D-DUE-1 | dates | "More than 6 months before" means the result is earlier than the meeting date minus 6 calendar months (day clamped to the month length) *(proposed)* | DUE-4 |
| D-DUE-2 | dates | DUE-4 roll-over applies to `mid-<month>`. It does not apply to `end of month` *(proposed)* | DUE-2, DUE-4 |
| D-DUE-3 | dates | `Wed 16 Sep` with a wrong weekday: trust the date and warn *(proposed)* | DUE-2 |
| D-DUE-4 | dates | Month names accepted: full names, three-letter abbreviations, and `Sept` *(proposed)* | DUE-2 |
| D-DUE-5 | dates, parser | `dates` receives the clean phrase, without the separator word (same as D-PARSE-3) *(proposed)* | DUE-1 |
| D-OWN-1 | owners | `@anita` matches like a first name. The alias map is the override *(proposed)* | OWN-1 |
| D-OWN-2 | owners, config | An alias maps a phrase to a full name. It is applied only where the phrase would otherwise be ambiguous, and only when the target is one of the candidates *(proposed; the candidate check is an implementation safeguard so an alias never invents a match)* | Q3 |
| D-OWN-3 | owners, cli | An `--owner` argument that matches nobody raises `UnknownOwner` (exit code 1). Qualifier forms such as `Priya N.` are not accepted as arguments *(proposed)* | OWN-8 |
| D-OWN-4 | owners | An ambiguous collaborator is recorded as an ambiguous collaborator, never guessed *(proposed)* | OWN-6 |
| D-OWN-5 | owners, listing | `list --owner "Priya Nair"` does **not** include items whose ambiguity set contains her. They stay visible in an unfiltered `list` *(recommended)* | OWN-8, LIST-2 |
| D-OWN-6 | owners | A phrase that matches nobody (`Zed`, `Everybody`, `Anita and Rahul`, `Desai`) is `Unassigned`, keeps the raw phrase, and raises a `owner-not-in-roster` warning. Ingest counts it as unowned *(proposed)* | OWN-7 |
| D-DUP-1 | dedup | When the latest occurrence has no due date, the latest occurrence **that has** a due date wins. `due_history` holds earlier dates that differ from the final one *(recommended)* | DUE-6 |
| D-DUP-2 | dedup | An ambiguous item and a resolved item with the same task are separate items *(proposed)* | OWN-9, DUP-1 |
| D-DUP-3 | dedup, ingest | Notes with the same meeting date are ordered by file name. Occurrences with an unknown meeting date sort last and count as the latest *(proposed)* | ING-5, DUP-3 |
| D-DUP-4 | dedup | Possible-duplicate listing (DUP-5 MAY) is **not** built in v1, because no similarity rule is defined and C-11 forbids invented behaviour. *Defaulted, not answered by the user: please confirm.* | DUP-5 |
| D-DUP-5 | dedup, store | How an alias re-links an item without changing its id is **still open**. Until it is decided, adding an alias creates a new item for the resolved owner and leaves the old ambiguous item in place. `TC-STORE-09` stays blocked | DUP-6 |
| D-STORE-1 | store, ingest | `ingest` updates the store incrementally. It matches an item by its identity key, never deletes an item, and never deletes a source whose file is absent from the run *(recommended)* | ING-3, ING-4 |
| D-STORE-2 | store | Backup file is `<store>.bak-v<schema_version>`, with a numeric suffix (`.1`, `.2`) if the name exists *(proposed)* | NFR-2 |
| D-STORE-3 | store, ingest | An item removed from an edited note stays in the store. A note-derived `done` is sticky: un-ticking the box later does not reopen it *(recommended, proposed)* | ING-4, STAT-3 |
| D-STORE-4 | store | `done_at` for a note-derived done is the meeting date of the earliest ticking occurrence (PARSE-6). For a manual done it is the clock date *(proposed)* | DONE-1, PARSE-6 |
| D-ING-1 | ingest | Notes with the same meeting date are ordered by file name. A note whose date comes from its filename sorts by that date. Only a wholly undated note goes last, ordered by file name *(proposed)* | ING-5 |
| D-ING-2 | ingest | The `.md` extension is matched case-insensitively *(proposed)* | ING-1 |
| D-ING-3 | ingest | "Undated" for the report counts items with at least one source whose meeting date is unknown (same as D-META-2) *(proposed)* | ING-6 |
| D-ING-4 | ingest | The report is plain text on stdout. *found* = occurrences after fan-out and before merging; *new* = items created in this run; *merged* = occurrences folded into another occurrence's item. *unowned*, *ambiguous-owner* and *undated* count the merged items of the run. For the real corpus: 120 / 97 / 23 *(proposed)* | ING-6 |
| D-LIST-1 | listing | `list --json` with no match prints `[]` and exits 0 *(proposed)* | LIST-6 |
| D-LIST-2 | listing | Ambiguous owner label: `Priya (ambiguous: Priya Nair \| Priya Shah)` *(proposed)* | OWN-7 |
| D-LIST-3 | listing | The "no matches" message goes to stdout in text mode *(proposed)* | LIST-5, NFR-4 |
| D-CLI-1 | cli | `followup` with nothing to draft exits `0`; an `--owner` argument that matches nobody exits `1` *(proposed; recorded for the later `cli` module)* | FUP-1, OWN-8 |

Still open for later modules: `gmail`, `followup` and `cli` open items; D-CFG-5, D-DUP-4 (confirm) and D-DUP-5 above.

**Source gaps.** The pasted problem statement is garbled in several places: "free- appear as lines like", "resolved to a real daurce file", "Overdu", "followup <ownerper owner", "Edge cases the tool must handl". The list of edge cases may also be longer than the three shown. This document is written from what is readable plus the evidence in `notes/`. Anything resting on a cut-off phrase is flagged above.

## 12. Edge-case matrix (traceability to `notes/`)

Each row needs a fixture-based test. A "fixture" is a note in `notes/` or a trimmed copy in `tests/fixtures/`.

| Edge case | Fixture | Expected behaviour | Req |
|---|---|---|---|
| Item repeated and finally ticked | `…09-01`, `…09-08`, `…09-15` (revised quote to Acme) | One item, status done | DUP-1, DUP-3 |
| Item repeated with different due dates | cloud budget (`…09-01`, `…09-15`, `…09-22`) | One item. The latest due date wins. | DUE-6 |
| Done in one note, open in an earlier note | `…10-02` (`[X]` approve Q4 cloud spend) and `…09-30-standup` | One item, done | DUP-3 |
| Same task, different people | `Priya to…` in `…09-17` | Not merged with the other Priya's items | DUP-4 |
| Quoted wish plus real item | `…09-21` | "Refund affected customers" appears once, from the real list | PARSE-2 |
| Code-fence template | `…10-09` ("Owner to remediate finding by `<date>`") | No item | PARSE-2 |
| HTML comment | `…10-09` ("Sam to buy hardware tokens") | No item | PARSE-2 |
| `.txt` file | `…09-19-offsite-draft.txt` | Ignored ("Book the venue" not an item) | ING-1 |
| Empty file | `…09-09-notes-final-v2.md` | Skipped with a warning | ING-2 |
| Binary file with `.md` extension | `scratch.md` | Skipped with a warning | ING-2 |
| No header, date or attendees | `untitled.md` | Items kept, undated, owners unresolved where ambiguous | META-5 |
| Date as `9 September 2026` | `…09-09-qa-standup` | Resolves to 2026-09-09 | META-1 |
| Date with weekday | `…09-14-onboarding-flow-design` | Resolves to 2026-09-14 | META-1 |
| Date `sometime last week` | `…10-03-sales-pipeline` | Falls back to filename date 2026-10-03, with a warning | META-2 |
| Front-matter metadata | `…09-16-standup`, `…09-30-standup` | Same result as header form | META-1, META-3 |
| No attendees line | `…09-23-standup` | `Sam` resolves via roster. `Rahul` is ambiguous. | OWN-2, OWN-4 |
| Marker variants | `…10-02-finance-sync`, `…09-30-q4-offsite` | `*`, `+`, `[X]` all recognised | PARSE-1 |
| Items outside "Action items", nested, table and `ACTION:` | `…09-30-q4-offsite` | All found, with owners and dates | PARSE-1, PARSE-4 |
| Two Priyas in one meeting | `…09-17`, `…09-30-q4-offsite` | `Priya` is ambiguous. `Priya N.` and `Priya S.` resolve (`…09-29`). | OWN-3, OWN-4 |
| Two Rahuls in one meeting | `…10-07-standup` | `Rahul to review Anita's PR` is ambiguous | OWN-3 |
| `@handle` owner | `…09-18` (`@anita`) | Resolves to Anita Desai | OWN-1 |
| No owner (`Someone`, `TBD`) | `…09-10`, `…09-18` | `owner = null`, shown as `(unassigned)` | OWN-7 |
| Group owner (`Everyone`, `Team`) | `…09-18`, `…09-30-q4-offsite`, `…10-01` (`Team to decide on the launch date`) | `owner_kind = group` | OWN-5 |
| Multiple owners | `…09-18` (`Anita & Rahul`) | One item per owner. Only one Rahul attends, so Rahul Mehta. | OWN-6 |
| Supporter in parentheses | `…09-18` (`Lena (with Priya)`) | Owner Lena. Priya is a collaborator. | OWN-6 |
| No due date | many | `due = null`, never overdue | DUE-5, STAT-1 |
| Relative due dates | many | Anchored on the meeting date | DUE-2 |
| Overdue on a fixed clock | any, with `--today` | Overdue = open and due before today | STAT-1, NFR-1 |
| First-name filter with two people | `list --owner Priya` | Exit 2, candidates listed | OWN-8 |
| `followup` for an owner without an email | any | No draft, exit 1 | FUP-4 |
| `followup` run twice | any | One draft only | FUP-7 |
| Anything that could send | code audit and test | No send path exists | FUP-3 |
| More than 50 rows | `list` on a full corpus | All rows printed | LIST-4 |
