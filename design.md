# actiontrack — design

| | |
|---|---|
| **Status** | v0.1, **approved by the user on 2026-12-01** for the ten modules it covers (SDD phase 2). Covers the ten modules built first: `status`, `config`, `metadata`, `parser`, `dates`, `owners`, `dedup`, `store`, `ingest`, `listing`. The `gmail` (MCP), `followup`, `done` and `cli` sections are marked *pending* and will be added when those modules start |
| **Source** | [requirements.md](requirements.md) v0.4 (the decisions `D-*` in §11), the module specs and test cases under `src/actiontrack/`, [CLAUDE.md](CLAUDE.md) |
| **Rule** | Each decision records the options considered and the reason (D-3). Each cites the requirement IDs it serves |

## 1. Architecture

Functional core, thin I/O shell (A-1). Pure modules take values and return values. I/O lives only in `ingest` (reading files), `store` (SQLite), `config` (reading the config file) and, later, `cli` (printing, exit codes) and `gmail` (network).

```
ingest <folder>:  ingest → metadata + parser → owners + dates → dedup → store
list:             cli → listing → store + status (+ owners for --owner)
done <id>:        cli → done → store                                  (pending)
followup <owner>: cli → followup → store + status + owners + config → gmail   (pending)
```

### 1.1 Allowed imports (A-2, enforced by `tests/test_import_boundaries.py`)

| Module | May import |
|---|---|
| `cli` | `ingest`, `listing`, `done`, `followup`, `config`, `status` |
| `ingest` | `metadata`, `parser`, `owners`, `dates`, `dedup`, `store` |
| `listing` | `store`, `status`, `owners` |
| `done` | `store`, `status` |
| `followup` | `store`, `status`, `owners`, `config`, `gmail` |
| `gmail` | `config` |
| `owners`, `store` | `config` (types only; values are passed in) |
| `metadata`, `parser`, `dates`, `dedup`, `status`, `config` | none (standard library only) |

**Decision D-1: modules exchange plain values, not each other's types.** `dedup` and `store` need an owner. `owners` owns `Person`/`Group`/`Ambiguous`, but `dedup` and `store` may not import `owners`. Options: (a) put shared types in a new `types` module, which the A-2 table does not allow without user approval; (b) let each of `dedup` and `store` define a small owner value (`kind`, `name`, `candidates`) and let `ingest` convert; (c) pass strings. Chosen: **(b)**. It keeps the A-2 table as written and the conversion is in one place (`ingest`). `owners` and `store` import nothing from `config`: `config` values (roster names, aliases) are passed in as plain values (A-3).

**Decision D-2: warnings are data.** Each module returns its own frozen warning dataclass (`code`, text, and a line where there is one). `ingest` converts them to one `IngestWarning(code, file, line, message)` and returns them in the report. Only `cli` prints (A-4).

## 2. Per-module design notes (decisions the specs left open)

| # | Decision | Options considered | Reason | Reqs |
|---|---|---|---|---|
| D-3 | **Task wording of a merged item is the earliest occurrence's wording.** | earliest; latest | Earliest is stable: a new repeat in a later note never rewrites the stored task. Ids also follow first appearance (TC-ING-40). | DUP-1, DUP-6 |
| D-4 | **`done_at` of a merged item is the meeting date of the earliest ticking occurrence.** `None` if that meeting date is unknown. | earliest; latest | "Done as of the date of that note" (PARSE-6): the first note that showed it done. Stable across re-ingest. | PARSE-6, D-STORE-4 |
| D-5 | **A "reopened-looking" warning is raised once per merged item** when any unchecked occurrence follows a checked one. | per pair; once per item | One line per item keeps the report short and still names both files. | DUP-3 |
| D-6 | **Ingest counts (`unowned`, `ambiguous-owner`, `undated`) are over merged items of the run.** `found` is over occurrences. | all occurrences; all items | The report must show what is *stored*. Unit of each count is written in the report labels. | ING-6, D-ING-4 |
| D-7 | **The parser decides the due-phrase boundary with a closed lexical test, without importing `dates`.** A separator (`by`, `on`, `from`, ` — `, ` - `, `, `) introduces a due phrase only when the text after it contains a digit or one of a closed list of date words (weekdays, months, `tomorrow`, `today`, `eod`, `next`, `end of`, `mid-`). The *last* such separator wins. | import `dates` into `parser` (breaks A-2); treat every separator as a due introducer (`Meera to follow up on the demo` would lose `on the demo` from the task) | A-2 forbids the import. The corpus has `follow up on the demo`, which must stay whole. A misjudged phrase is never lost: the raw text is kept as the due phrase and `dates` returns `null` plus a warning. | PARSE-5, D-PARSE-6 |
| D-8 | **Unclosed front matter is not front matter; unclosed fences and comments swallow the rest of the file with a warning.** | guess where it ended | Never guess (C-4). | META-1, PARSE-2 |
| D-9 | **A roster person without an email is an empty string in `[roster]`.** | missing key; a separate table | TOML has no null. A separate table splits one fact in two. | D-CFG-4 |
| D-10 | **`load_config(path)` treats a missing file as defaults**, also when `path` is given. `cli` decides whether an explicit `--config` that does not exist is an error. | raise when explicit | Literal reading of "a missing file is not an error". The explicit-flag rule needs the CLI. | D-CFG-2 |
| D-11 | **An alias is applied only if its target is among the candidates.** | apply always | An alias must never invent a match for someone who is not in the room (never guess). | D-OWN-2 |
| D-12 | **A collaborator that matches nobody is a warning, not a collaborator.** | store as unassigned | `X (with Y)` records Y as a collaborator only when Y is a known person or an ambiguity. | OWN-6, D-OWN-4 |
| D-13 | **`ingest` and `listing` return data and raise typed errors. `cli` maps them to exit codes.** | return exit codes | A-4/A-5: exit-code mapping only in `cli`. Test cases that assert an exit code are checked off with the `cli` tasks. | NFR-3, A-5 |

## 3. Data model and schema v1 (`store`)

One SQLite file. Dates are ISO `YYYY-MM-DD` text. `overdue` is not a column anywhere (STAT-1). Foreign keys are on. Each public write is one transaction.

| Table | Columns | Notes |
|---|---|---|
| `schema_version` | `version INTEGER NOT NULL` | exactly one row |
| `items` | `id INTEGER PRIMARY KEY AUTOINCREMENT`, `key TEXT UNIQUE`, `owner_kind TEXT NOT NULL` (`person`/`group`/`ambiguous`/`unassigned`), `owner TEXT`, `candidates TEXT NOT NULL` (JSON list, sorted), `group_ref TEXT`, `task TEXT NOT NULL`, `due TEXT`, `raw_due TEXT`, `done INTEGER NOT NULL`, `done_at TEXT`, `done_manual INTEGER NOT NULL` | `AUTOINCREMENT` so a deleted id is never reused (DUP-6). `key` is the JSON of the dedup identity tuple |
| `sources` | `item_id`, `file`, `line`, `meeting_date`, `meeting_title`, `checked` | primary key `(item_id, file, line)` |
| `due_history` | `item_id`, `position`, `due` | earlier due dates, in meeting order (DUE-6) |
| `collaborators` | `item_id`, `position`, `kind`, `name`, `candidates` | `X (with Y)` (OWN-6) |
| `drafts` | `id INTEGER PRIMARY KEY AUTOINCREMENT`, `owner`, `item_hash`, `draft_id`, `created` | follow-up records (FUP-7); the latest row per owner wins |

**Save semantics (incremental, D-STORE-1).** `save(items)` matches each item by `key`. A new key inserts a row with the next id. An existing key is compared with the stored item: equal means *unchanged* (no write). Otherwise the row is updated, keeping the id. Items missing from the input are untouched. Sources are replaced per file: the input's sources for a file replace that file's stored sources, and sources of files absent from the input stay. `done` is sticky: a stored `done` is never cleared by `save` (STAT-3, D-STORE-3). A manual done keeps its date and flag.

**Options for reconcile.** (a) rebuild everything from the folder each run and reconcile with manual state: loses items when a note is deleted (against "nothing gets lost"); (b) incremental upsert by key: chosen. Cost: an owner change (alias) creates a second item (D-DUP-5, open).

### 3.1 Migrations and rollback (NFR-2)

- Migrations are numbered, forward-only functions. `SCHEMA_VERSION = 1`. A fresh path is created straight at version 1 (no backup: nothing to back up).
- Opening an existing store with an older version: **copy the file to `<store>.bak-v<old version>` first** (`.1`, `.2` appended if the name exists), then run the migrations in one transaction. A failure rolls back, raises `StoreError`, leaves the original byte-identical and keeps the backup.
- A store with a **newer** version than the code, or a file that is not a database: `StoreError`, nothing is modified.
- A dry run opens the store **read-only** (`mode=ro`). A missing file is treated as empty and is not created. An old-version store raises `StoreError` telling the user to run `ingest` once without `--dry-run`.

**Rollback runbook (also in README.md).** To undo a migration: stop the tool, move the new store aside (`mv actiontrack.db actiontrack.db.new`), copy the backup back (`cp actiontrack.db.bak-v0 actiontrack.db`), and run the previous release of the tool. To undo a bad `ingest`: the notes are never modified, so delete the store and run `ingest` again; ids restart at 1 (manual `done` marks are lost: keep a copy of the store before a destructive step).

## 4. Config file (TOML, D-CFG-*)

```toml
store_path = "actiontrack.db"          # optional; default ./actiontrack.db

[roster]                                # name = email ("" means: no email)
"Priya Nair" = "priya.nair@example.com"

[aliases]                               # phrase = full name (must be a roster name)
"Priya" = "Priya Nair"

[gmail]                                 # keys defined by the gmail module (open: D-CFG-5)
```

Unknown top-level keys are an error. Credential-looking keys (`password`, `token`, `api_key`, `secret`, `client_secret`) and values starting `sk-` or `ghp_` are rejected anywhere (NFR-5). Emails need exactly one `@`, a non-empty local part, and a dot in the domain.

## 5. Output layouts (fixed here; tests assert content and order, not spacing)

**Ingest report (ING-6, stdout), plain text, one label per line:**

```
files read: 33
files skipped: 2
  - 2026-09-09-notes-final-v2.md: empty
  - scratch.md: binary
files ignored (not .md): 1
items found: 120
new: 97
merged: 23
unowned: 2
ambiguous-owner: 7
undated: 2
warnings: 14
```

**Skip warning (stderr):** `warning: skipped <file>: <reason>`. Reasons: `empty`, `binary`, `not valid UTF-8`, `unreadable`. Other warnings: `warning: <message>` where the message names the file, the line when there is one, and the value.

**List text (LIST-1, stdout):** a header line `ID<TAB>STATUS<TAB>OWNER<TAB>TASK<TAB>DUE<TAB>SOURCES`, then one tab-separated line per item. Missing due is `-`. Sources are `file:line` joined by `; ` in meeting order. Messages: `No items match the given filters.` and `No items found. Run actiontrack ingest <folder> first.`

**List JSON (LIST-6):** a list of objects with `id`, `status`, `owner` (string or `null`), `owner_kind`, `candidates`, `task`, `due`, `sources` (`file`, `line`, `meeting_date`).

## 6. Warning codes

`weekday-mismatch`, `date-fallback-filename`, `date-unknown` (metadata); `unclosed-fence`, `unclosed-comment` (parser); `due-unrecognised`, `due-needs-meeting-date`, `weekday-mismatch` (dates); `owner-not-in-roster` (owners); `reopened-looking` (dedup).

## 7. Pending sections

*MCP integration (`gmail`), `followup`, `done`, `cli`:* not designed yet. Their open items are unanswered, and the `gmail` section must be written from the real server's tool listing (never assumed).

## 8. Test strategy

`pytest` only. `tests/` mirrors the modules; test names follow `test_<ID>_<behaviour>` and the case ids `TC-XXX-nn` are the pytest ids (T-11). A fixed clock and temp directories everywhere (T-5). `notes/` is read-only and guarded by a hash manifest (T-4). Static audits (T-6) and the import table run with the suite. The repo-wide traceability test (`NFR-6`) is marked `final`: it stays red until every module exists, so it is deselected by default and run with `pytest -m final`. A second traceability test covers the modules completed so far and is part of the normal run.
