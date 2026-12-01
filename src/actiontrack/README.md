# actiontrack — module map

Proposed modules, derived from `requirements.md`. Each folder has a README with its responsibility and the requirement IDs it serves. The boundaries are provisional until `design.md` is approved.

| Module | Serves | Purpose |
|---|---|---|
| `cli` | NFR-3, NFR-4, STAT-2 | Entry point, argument parsing, exit codes, output streams |
| `ingest` | ING-1..8 | Folder scan, ordering, dry-run, run report |
| `metadata` | META-1..5 | Meeting date, attendees, title |
| `parser` | PARSE-1..6 | Recognise action items in a note |
| `owners` | OWN-1..9 | Owner resolution, ambiguity, groups, `--owner` argument |
| `dates` | DUE-1..5 | Due-phrase resolution to ISO dates |
| `dedup` | DUP-1..5, DUE-6 | Merge repeated items across meetings |
| `store` | NFR-2, DUP-6, STAT-3, FUP-7 | SQLite store, ids, backup, draft records |
| `status` | STAT-1, STAT-2, NFR-1 | Injectable clock, derived status |
| `listing` | LIST-1..6 | `list` command |
| `done` | DONE-1..2 | `done` command |
| `followup` | FUP-1..10 | `followup` command, draft composition, idempotency |
| `gmail` | FUP-3, FUP-10, NFR-5 | MCP client, create-draft only |
| `config` | FUP-4, Q3, NFR-2, NFR-5 | Roster, aliases, store path, MCP settings |

## Data flow

```
ingest <folder>:  ingest → metadata + parser → owners + dates → dedup → store
list:             cli → listing → store + status (+ owners for --owner)
done <id>:        cli → done → store
followup <owner>: cli → followup → store + status + owners + config → gmail
```

## Specifications

Every module has a `specification.md` (rules, edge cases, required tests, module practices, open items) and a `tasks.md` (checklist) and a `test_cases.md` (the exact test cases) next to its `README.md`. The build order and shared work are in the root `tasks.md`. Project-wide standards are in `CLAUDE.md` under "Development standards (strict)".

| Module | Spec |
|---|---|
| `cli` | [specification.md](cli/specification.md), [tasks.md](cli/tasks.md), [test_cases.md](cli/test_cases.md) |
| `ingest` | [specification.md](ingest/specification.md), [tasks.md](ingest/tasks.md), [test_cases.md](ingest/test_cases.md) |
| `metadata` | [specification.md](metadata/specification.md), [tasks.md](metadata/tasks.md), [test_cases.md](metadata/test_cases.md) |
| `parser` | [specification.md](parser/specification.md), [tasks.md](parser/tasks.md), [test_cases.md](parser/test_cases.md) |
| `owners` | [specification.md](owners/specification.md), [tasks.md](owners/tasks.md), [test_cases.md](owners/test_cases.md) |
| `dates` | [specification.md](dates/specification.md), [tasks.md](dates/tasks.md), [test_cases.md](dates/test_cases.md) |
| `dedup` | [specification.md](dedup/specification.md), [tasks.md](dedup/tasks.md), [test_cases.md](dedup/test_cases.md) |
| `store` | [specification.md](store/specification.md), [tasks.md](store/tasks.md), [test_cases.md](store/test_cases.md) |
| `status` | [specification.md](status/specification.md), [tasks.md](status/tasks.md), [test_cases.md](status/test_cases.md) |
| `listing` | [specification.md](listing/specification.md), [tasks.md](listing/tasks.md), [test_cases.md](listing/test_cases.md) |
| `done` | [specification.md](done/specification.md), [tasks.md](done/tasks.md), [test_cases.md](done/test_cases.md) |
| `followup` | [specification.md](followup/specification.md), [tasks.md](followup/tasks.md), [test_cases.md](followup/test_cases.md) |
| `gmail` | [specification.md](gmail/specification.md), [tasks.md](gmail/tasks.md), [test_cases.md](gmail/test_cases.md) |
| `config` | [specification.md](config/specification.md), [tasks.md](config/tasks.md), [test_cases.md](config/test_cases.md) |
