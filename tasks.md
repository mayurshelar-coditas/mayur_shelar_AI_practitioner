# actiontrack — master task plan

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval (SDD phase 3) |
| **Source** | [requirements.md](requirements.md), the module specs, and [CLAUDE.md](CLAUDE.md) standards |
| **Module tasks** | one `tasks.md` beside each `specification.md` under `src/actiontrack/` |

This file holds the **order of work** and the **shared work that belongs to no single module**. The detailed tasks for each module live in that module's `tasks.md`. Check a task off in the file where it lives, then tick the module line here when its whole file is done.

## How to use (for the agent doing the work)

1. Work top to bottom. Do not start a phase until the previous phase is fully checked (P-4).
2. Test first (P-5). Check off (`- [ ]` → `- [x]`) only when the **Done when** lines are true and the full suite is green. Fill in **Evidence**.
3. Never delete, renumber or reorder tasks. Unneeded tasks are marked `[withdrawn]` with a reason. New tasks go at the bottom with the next number.
4. If blocked, add `**BLOCKED:** <reason>`, leave it unchecked and tell the user.
5. No subagents (P-1).

---

## Phase 0 — Gate (nothing is implemented before this is checked)

- [ ] **PRJ-T1 — Answer the open items, module by module**
  - Done when: every `XXX-T0` gate in the module `tasks.md` files is fully checked, and each answer is in `requirements.md` with a `CHANGELOG.md` line (P-3). Also Q5–Q10 in requirements §11 are answered or explicitly left at their defaults by the user.
  - Evidence: _pending_

- [ ] **PRJ-T2 — Write and approve `design.md`**
  - Done when: it covers architecture, data model, module boundaries (with the import table from A-2), MCP integration, store rollback path (NFR-2), and the options considered for each decision; the user approved it.
  - Evidence: design.md approved by the user on 2026-12-01 for the ten modules built so far (architecture, A-2 table, data model, store rollback, decisions with options). **Not checked:** the MCP integration section is still missing, so this task stays open until the `gmail` design is written and approved.

- [ ] **PRJ-T3 — Approve dependencies**
  - Done when: the user approved, in writing: `pytest`, the MCP Python SDK (and its pinned version), and decided on `ruff`, `mypy`, `pip-audit` and any YAML library (or its absence).
  - Evidence: _pending_

## Phase 1 — Project scaffolding and shared test infrastructure

- [ ] **PRJ-T4 — Package and tooling skeleton**
  - Needs: PRJ-T2, PRJ-T3
  - Do: `pyproject.toml` (Python 3.12, entry point, pinned dependencies), `src/actiontrack/__init__.py`, `tests/` layout, `.gitignore` (real config, store file, caches), install and test commands written into `CLAUDE.md` and `README.md`.
  - Done when: `pytest` runs and collects zero tests cleanly; the entry point exists and shows `--help`.
  - Evidence: partly done 2026-12-01: `pyproject.toml`, `src/actiontrack/__init__.py`, `tests/` layout, `.gitignore` and the commands in `CLAUDE.md` and `README.md`. The entry point and `--help` wait for the `cli` module. Not checked: PRJ-T2 (design approval) and PRJ-T3 are still pending.

- [ ] **PRJ-T5 — Shared fixtures**
  - Needs: PRJ-T4
  - Do: fixed-clock fixture, temp-store fixture, fake-connector fixture, a helper that copies a note from `notes/` into a temp folder.
  - Done when: no fixture reads the real date, the network or a shared file.
  - Evidence: partly done 2026-12-01: `tests/conftest.py` (corpus copy, `make_folder`, `store_path`, `copy_note`; `FixedClock` lives in `status`). The fake-connector fixture waits for `gmail`.

- [ ] **PRJ-T6 — Traceability test (T-2)**
  - Needs: PRJ-T4
  - Do: `tests/test_traceability.py` reads every requirement ID from `requirements.md` (skipping `[withdrawn]`) and fails when an ID has no test whose name contains it.
  - Done when: it fails today for every ID (red) and goes green as module tasks complete; a deliberately added fake ID makes it fail.
  - Evidence: implemented 2026-12-01 in `tests/test_traceability.py`: the checker (a fake ID fails), a test for the IDs of the completed modules in the normal run, and the repo-wide test marked `final` (red until all modules exist, run with `pytest -m final`). Tick with PRJ-T4.

- [ ] **PRJ-T7 — Corpus guard (T-4)**
  - Needs: PRJ-T4
  - Do: a test that stores a hash of every file in `notes/` and fails if any file changes.
  - Done when: touching a note makes it fail; `notes/` is never written by any test.
  - Evidence: implemented 2026-12-01 in `tests/test_corpus_guard.py` with `tests/corpus_manifest.json`; passing and proven to detect a changed file. Tick with PRJ-T4.

- [ ] **PRJ-T8 — Import-boundary test (A-2)**
  - Needs: PRJ-T4
  - Do: a test that parses the imports in each module and fails on any import not in the allowed table, and on cycles.
  - Done when: it passes on the empty skeleton and fails on a deliberate violation (prove once, then remove it).
  - Evidence: implemented 2026-12-01 in `tests/test_import_boundaries.py`; passing on the real tree and proven on synthetic violations and a cycle. Tick with PRJ-T4.

## Phase 2 — Build the modules (in this order)

Each line is checked when **every task** in that module's `tasks.md` is checked and the suite is green.

- [ ] 1. [`status`](src/actiontrack/status/tasks.md) — STAT-T0 to T4 done; STAT-T5 waits for CLI-T2
- [x] 2. [`config`](src/actiontrack/config/tasks.md)
- [x] 3. [`metadata`](src/actiontrack/metadata/tasks.md)
- [x] 4. [`parser`](src/actiontrack/parser/tasks.md)
- [x] 5. [`dates`](src/actiontrack/dates/tasks.md)
- [x] 6. [`owners`](src/actiontrack/owners/tasks.md)
- [x] 7. [`dedup`](src/actiontrack/dedup/tasks.md)
- [x] 8. [`store`](src/actiontrack/store/tasks.md)
- [x] 9. [`ingest`](src/actiontrack/ingest/tasks.md)
- [x] 10. [`listing`](src/actiontrack/listing/tasks.md)
- [ ] 11. [`done`](src/actiontrack/done/tasks.md)
- [ ] 12. [`gmail`](src/actiontrack/gmail/tasks.md)
- [ ] 13. [`followup`](src/actiontrack/followup/tasks.md)
- [ ] 14. [`cli`](src/actiontrack/cli/tasks.md)

Some tasks in later modules need tasks from earlier ones (shown under **Needs**). The order above satisfies all of them except these cross-links, which are deliberate:

| Task | Waits for | Why |
|---|---|---|
| STAT-T5 | CLI-T2 | tests flag and env through the CLI |
| DONE-T4 | CLI-T4 | tests the usage error through the CLI |

Check these when their prerequisites are done, even though their module line is earlier.

## Phase 3 — Verify and release

- [ ] **PRJ-T9 — Edge-case matrix complete (requirements §12)**
  - Needs: all of Phase 2
  - Done when: every row in §12 maps to a named passing test; the mapping is written in `design.md` or `README.md`.
  - Evidence: _pending_

- [ ] **PRJ-T10 — Every requirement ID covered (NFR-6)**
  - Needs: PRJ-T9
  - Done when: `test_traceability` is green with no exceptions.
  - Evidence: _pending_

- [ ] **PRJ-T11 — Non-functional checks**
  - Needs: PRJ-T9
  - Done when: NFR-7 timing tests pass; the static audits pass (no send path, clock only in `status`, network only in `gmail`, print and exit only in `cli`, no secrets).
  - Evidence: _pending_

- [ ] **PRJ-T12 — Dry runs by hand**
  - Needs: PRJ-T11
  - Done when: `ingest --dry-run` on the real `notes/` and `followup --dry-run` for one owner were run with a fixed `--today` and the output was shown to the user. **No real draft was created** unless the user gave a go-ahead in this conversation.
  - Evidence: _pending_

- [ ] **PRJ-T13 — Documentation and dependency audit (NFR-8, S-6)**
  - Needs: PRJ-T11
  - Done when: `README.md` (usage and runbook, including store rollback), `design.md` and `CHANGELOG.md` are current; the dependency audit ran and its result is recorded.
  - Evidence: _pending_

- [ ] **PRJ-T14 — Final review**
  - Needs: PRJ-T10, PRJ-T12, PRJ-T13
  - Done when: `/code-review` was run on the whole change and its findings were fixed or answered; the report to the user lists any rule that was bent.
  - Evidence: _pending_
