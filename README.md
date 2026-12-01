# mayur_shelar_AI_practitioner

`actiontrack` reads markdown meeting notes, tracks the action items (owner, task, due date,
status) and, in a later release, drafts follow-up emails in Gmail for review. **It never sends
email.** The specification is [requirements.md](requirements.md); the design is
[design.md](design.md); the work plan is [tasks.md](tasks.md).

## Status

Built and tested (2026-12-01): `status`, `config`, `metadata`, `parser`, `dates`, `owners`,
`dedup`, `store`, `ingest`, `listing`. **Not built yet:** `done`, `gmail`, `followup` and the
`cli` entry point, so there is no `actiontrack` command yet. Until `cli` exists, the modules are
used as a library (see "Try it without the CLI").

## Set up and test

Python 3.12 or newer (developed on 3.14). The only dependency is `pytest` (tests only).

```bash
python3 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements-dev.txt
```

```bash
.venv/bin/python -m pytest
```

`pytest -m final` runs the repo-wide requirement-coverage check (NFR-6). It is red until every
module exists, so the normal run deselects it.

## Configuration

Copy `actiontrack.example.toml` to `actiontrack.toml` (git-ignored) and edit it. It holds the
roster (name and email), owner aliases and the store path. It never holds secrets: Gmail
authentication belongs to the connector. The store defaults to `./actiontrack.db` (git-ignored).
The config file is chosen by `--config`, then `ACTIONTRACK_CONFIG`, then `./actiontrack.toml`
(wired by the `cli` module, not built yet).

## Try it without the CLI

```bash
.venv/bin/python - <<'PY'
import sys; sys.path.insert(0, "src")
from pathlib import Path
from actiontrack.ingest import ingest_folder, format_report
print(format_report(ingest_folder(Path("notes"), Path("/tmp/demo.db"), dry_run=True)))
PY
```

`dry_run=True` opens the store read-only and never creates the file (ING-7).

## Runbook: the store and its rollback (NFR-2)

The store is one SQLite file. Before any schema migration the tool copies it to
`<store>.bak-v<old version>` (`.1`, `.2` are appended if that name exists). A failed migration
rolls back and leaves the original untouched.

- **Undo a migration:** stop the tool, move the new store aside
  (`mv actiontrack.db actiontrack.db.new`), copy the backup back
  (`cp actiontrack.db.bak-v0 actiontrack.db`), and run the previous release.
- **Undo a bad ingest:** notes are never modified, so delete the store and run `ingest` again.
  Ids restart at 1, and manual `done` marks are lost, so copy the store first if it matters.
- **A store from a newer release** is refused with a clear message and not modified.

## Layout

```
requirements.md   spec (source of truth)      design.md      architecture and decisions
tasks.md          work plan                   CHANGELOG.md   every spec or behaviour change
notes/            golden test corpus (read-only; guarded by a hash manifest)
src/actiontrack/  one folder per module: README, specification, tasks, test_cases + code
tests/            pytest suite; test names carry requirement IDs, case ids are TC-XXX-nn
```
