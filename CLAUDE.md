# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this project is

`actiontrack` is a small CLI that reads markdown meeting notes, tracks the action items (owner, task, due date, status), and drafts follow-up emails in Gmail for review. It never sends email.

Commands: `ingest <folder>`, `list`, `done <id>`, `followup <owner>`.

The full specification is [requirements.md](requirements.md). It is the source of truth.

## How we develop: spec-driven development (SDD)

We write the spec first, then the design, then the tasks, then the code. The spec leads and the code follows.

| Phase | Artifact | Rule |
|---|---|---|
| 1. Specify | `requirements.md` | Behaviour is written as numbered requirements (`ING-1`, `OWN-3`, …) with testable wording. Open questions are listed, not guessed. |
| 2. Design | `design.md` | Architecture, data model, module boundaries, MCP integration, rollback path. Each decision records the options considered and the reason. Every design point cites the requirement IDs it serves. |
| 3. Plan | `tasks.md` | Small, ordered tasks. Each task cites requirement IDs and says what "done" means. |
| 4. Implement | `src/`, `tests/` | One task at a time, test first. Tests are named after the requirement IDs. |
| 5. Verify | tests plus `requirements.md` §12 | Every ID has a passing test. Spec, design and code agree. |

Rules:

1. **Do not move to the next phase without the user's approval.** Show the artifact, then wait.
2. **No code without a requirement ID.** If behaviour is not in the spec, ask. Do not invent it.
3. **If implementation reveals a gap or a wrong requirement, change the spec first.** Then change the design and tasks, then the code. Record the change in `CHANGELOG.md`.
4. **Never silently resolve an open question.** The list is in `requirements.md` §11. Use the stated default only if the user has not answered, and say so.
5. **Keep IDs stable.** Mark dropped requirements `[withdrawn]`. Never renumber.
6. When finishing a task, update `tasks.md` and say which requirement IDs are now covered by passing tests.

## Project layout (planned)

```
requirements.md   spec (source of truth)
design.md         architecture and decisions
tasks.md          ordered work plan
CHANGELOG.md      every spec or behaviour change
README.md         usage and runbook
notes/            real meeting notes: the golden test corpus. Read-only.
src/actiontrack/  the tool, one folder per module (see below)
tests/            unit tests, golden tests, fixtures
```

### Modules (proposed, fixed in `design.md` after approval)

Each folder under `src/actiontrack/` has a `README.md` (responsibility, requirement IDs), a `specification.md` (rules, edge cases, required tests, module practices, open items) and a `tasks.md` (the checklist of work for that module) and a `test_cases.md` (the exact test cases, with expected values). Read a module's `specification.md`, `tasks.md` and `test_cases.md` before touching that module. The order of work and the shared tasks (scaffolding, traceability test, static audits) are in the root [tasks.md](tasks.md). The module map and data flow are in [src/actiontrack/README.md](src/actiontrack/README.md). If a `specification.md` disagrees with `requirements.md`, `requirements.md` wins and the module spec is fixed first.

| Module | Serves |
|---|---|
| `cli` | NFR-3, NFR-4, STAT-2: entry point, exit codes, output streams |
| `ingest` | ING-1..8: folder scan, ordering, dry-run, report |
| `metadata` | META-1..5: meeting date, attendees, title |
| `parser` | PARSE-1..6: recognise action items |
| `owners` | OWN-1..9: owner resolution, ambiguity, groups |
| `dates` | DUE-1..5: due-phrase resolution |
| `dedup` | DUP-1..5, DUE-6: merge repeated items |
| `store` | NFR-2, DUP-6, STAT-3, FUP-7: SQLite, ids, backup |
| `status` | STAT-1, STAT-2, NFR-1: clock, derived status |
| `listing` | LIST-1..6: `list` command |
| `done` | DONE-1..2: `done` command |
| `followup` | FUP-1..10: `followup` command, drafts, idempotency |
| `gmail` | FUP-3, FUP-10, NFR-5: MCP client, create-draft only |
| `config` | FUP-4, Q3, NFR-2, NFR-5: roster, aliases, settings |

`notes/` is test data, so do not edit or "tidy" it. It includes files that are deliberately broken (empty, binary, header-less, decoy checkboxes). To test a variation, copy a file into `tests/fixtures/`.

## Stack and commands

Decided (2026-12-01): **Python 3.12**, **SQLite** (stdlib `sqlite3`) for the store, **`pytest`** for tests, and the **official MCP Python SDK** as the client for the Gmail MCP server. Recipient emails come from a roster file in config. Ambiguous owners are flagged, never guessed, and can be resolved through a config alias file. There is no fifth command.

Commands (2026-12-01; `design.md` is still pending the user's approval):

| Task | Command |
|---|---|
| Create the environment | `python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt` |
| Run the tests | `.venv/bin/python -m pytest` |
| Run the repo-wide requirement-coverage check (red until all modules exist) | `.venv/bin/python -m pytest -m final` |
| Syntax check | `.venv/bin/python -m compileall -q src` |
| Run the tool | not available yet: the `cli` module is not built. Modules are used as a library (see `README.md`) |

Lint and type tools (`ruff`, `mypy`) are not approved yet (C-3); keep lines to 100 characters.

## Product principles

- **Never send.** The Gmail integration is limited to creating drafts. There is no send code path, and a test asserts that (FUP-3).
- **Never guess.** If an owner is ambiguous (two Priyas, two Rahuls), a date is unparseable, or an email is missing, store or report it as unknown. Do not pick a plausible answer.
- **Nothing gets lost.** Unowned, ambiguous, undated and skipped things are counted and reported, not dropped.
- **Deterministic.** The clock is injectable (`--today`, `ACTIONTRACK_TODAY`). Tests never use the real date.
- **Absolute dates.** Store resolved ISO dates, never "by Friday". Notes show how relative dates drift (the same item re-promised "by Friday" for weeks).

## Development standards (strict)

These rules apply to every task. **MUST** and **MUST NOT** mean no exceptions without the user's written approval. A rule that does not fit gets raised with the user. It is never quietly skipped.

### P. Process

- **P-1 No subagents.** Do not use subagents in this project: no Agent tool, no forks, no multi-agent workflows, and no other sessions started for project work. Read, write, test and review directly in this session. (The request said "no use of subjects", read as "subagents". Correct this line if something else was meant.)
- **P-2 Spec first.** Read the module's `specification.md` and the cited requirement IDs before writing code. No requirement ID, no code.
- **P-3 Open items block implementation.** A module's `specification.md` has an "Open items" list. Every item must be answered by the user and folded into `requirements.md` (with a `CHANGELOG.md` line) before that module is implemented. Never pick the "proposed" answer silently.
- **P-4 One task at a time**, from the module's `tasks.md`, in the order given by the root `tasks.md`. Do not start the next task before the current one is done and reported.
- **P-4a Check-off protocol.** A task is checked off (`- [ ]` → `- [x]`) in the file where it lives, and only when: every **Done when** line is true; the tests under **Tests** (the matching cases in `test_cases.md`, T-11) were written first and pass; and the full suite is green. Then fill in its **Evidence** line (passing test names and the date), update that file's Coverage table, and tick the module line in the root `tasks.md` when the whole file is done. Never check off a half-done task. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Never delete, renumber or reorder tasks: an unneeded task is marked `[withdrawn]` with a reason, and new work gets the next number at the bottom. The first task in every module, `XXX-T0`, is the open-items gate (P-3) and must be fully checked before any other task in that module.
- **P-5 Test first.** Write the failing test, run it and see it fail for the right reason, then write the least code that passes, then refactor with tests green.
- **P-6 Commits.** Commit only when the user asks. One task per commit. The message names the task and requirement IDs. Never commit secrets, a real config, or a store file.
- **P-7 Review before done.** Run `/code-review` before calling a task done (peer-review practice below).

### A. Architecture

- **A-1 Functional core, thin I/O shell.** `metadata`, `parser`, `owners`, `dates`, `dedup` and the pure parts of `status` do no file, database, network or clock access. They take values and return values. I/O lives only in `cli` (printing, exit), `ingest` (reading files), `store` (SQLite), `config` (reading the config file) and `gmail` (network).
- **A-2 Allowed imports** (anything not listed is forbidden, and there must be no import cycles). A test enforces this.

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

- **A-3 Inject dependencies** (clock, store, connector, config). No module-level singletons, no global mutable state, no hidden reads of environment variables outside `cli` and `config`.
- **A-4 Typed errors and data warnings.** Modules raise specific exception classes and return warnings as data. Only `cli` prints, decides exit codes, and calls `sys.exit`.
- **A-5 Single owner per concern.** The system date is read only in `status`. Network only in `gmail`. SQL only in `store`. Name normalisation for merging only in `dedup`. Exit-code mapping only in `cli`.

### C. Code

- **C-1** Python 3.12, standard library only unless the user approves a dependency (see Working rules). `pytest` is the only test dependency decided so far.
- **C-2** Full type hints on every function and attribute. No `Any` without a comment saying why. Value objects are `@dataclass(frozen=True)`. Closed sets (status, owner kind, source) are `Enum` or `Literal`, never loose strings.
- **C-3** Linters: `ruff` and `mypy --strict` are the proposed tools. They are dependencies, so ask before adding them. Until approved, keep the code to PEP 8 with lines up to 100 characters and run `python -m compileall src`.
- **C-4** Never guess. Unknown is a value (`None`, `Ambiguous(candidates)`, `Unassigned`), never a plausible default. Never resolve by elimination, fuzzy match, or "closest name".
- **C-5** Dates are `datetime.date` with ISO `YYYY-MM-DD` text at the edges. No times, no time zones, no relative text in storage or output (DUE-3, A2).
- **C-6** Determinism (NFR-1). Sort with an explicit key everywhere. Never rely on directory, dict, set or SQL row order. Candidate lists are sorted.
- **C-7** Use `pathlib` for paths. Open text with an explicit `encoding="utf-8"` and strict errors. Never use `errors="replace"` or `errors="ignore"`.
- **C-8** Forbidden: bare `except:`, `except Exception` (except in the `cli` boundary), mutable default arguments, `print` or `sys.exit` outside `cli`, `eval`, `exec`, `pickle`, `shell=True`, wildcard imports, and commented-out code.
- **C-9** Small and clear. A function does one job. If it passes about 40 lines or 5 parameters, justify it in review or split it. Names say what a thing is (`resolve_owner`, not `process`). No abbreviations except well-known ones.
- **C-10** Docstring on every public function or class, citing the requirement ID it serves (for example `"""... (DUP-3)"""`). Comments explain *why*, never *what*. A non-obvious rule gets the ID in a comment.
- **C-11** No behaviour that is not in the spec. No extra flags, formats, or "helpful" fallbacks.

### T. Testing

- **T-1 Names carry the ID:** `test_<ID>_<behaviour>`, for example `test_DUP_4_same_first_name_not_merged`. One behaviour per test.
- **T-2 Every requirement ID has at least one test.** `tests/test_traceability.py` reads the IDs from `requirements.md` (skipping `[withdrawn]`) and fails when an ID has no test. This test must exist before the first feature task is called done.
- **T-3 Table-driven tests** (`pytest.mark.parametrize` with readable ids) for dates, owners, parsing and normalisation. A new pattern or phrase gets its test row first.
- **T-4 Golden corpus.** `notes/` is the fixture set. Every row of `requirements.md` §12 has a test. Tests read `notes/` but never write to it. A guard test checks it is unchanged. Variants go in `tests/fixtures/`.
- **T-5 Hermetic tests.** Fixed clock only, no network, fake connector, temporary directories, no shared state, no test depends on another or on run order. A test that reads the real date or a real mailbox is a bug.
- **T-6 Static audit tests** run with the suite: no send, reply or forward path (FUP-3); the system clock is read only in `status`; network imports only in `gmail`; `print` and `sys.exit` only in `cli`; the import table in A-2; no secrets or real-looking email addresses in `src/` and `tests/`.
- **T-7 Idempotency tests.** `ingest` twice (ING-3) and `followup` twice (FUP-7) are tested explicitly, with the second run asserted as a no-op.
- **T-8 Regression test with every bug fix.** Reproduce it in a failing test first, then fix.
- **T-9 Performance guard** (NFR-7): the 36-file corpus in under 2 seconds and 1,000 generated notes in under 30 seconds, marked `slow`.
- **T-10** Do not weaken, skip or delete a test to get green. Fix the code, or change the spec first.
- **T-11 Tests implement `test_cases.md`.** Each module's `test_cases.md` is the source of the test cases: IDs (`TC-XXX-nn`), inputs and exact expected results. Write the tests from it, use the TC id as the pytest id, and use the test function name given in its **Test** column. A case marked `BLOCKED(OI n)` is not written until that open item is answered and the value is confirmed; its shown value is only a proposal. If a test needs a case the file does not have, add the case to `test_cases.md` first (next number, never renumber), then write the test. If a test and its case disagree, stop and fix the file or the code, never both silently.

### S. Security and privacy

- **S-1** No credentials, tokens or real email addresses in code, fixtures, logs, docs or commits. Test addresses use `@example.com` or `.invalid`. The real config file and the store file are git-ignored.
- **S-2** SQL is parameterised. Never build SQL from strings.
- **S-3** Gmail: create-draft only, through the allow-list wrapper. Before any call that touches Gmail, confirm it is a create-draft call. No retries. Never run against a live mailbox without the user's go-ahead.
- **S-4** A draft contains only the recipient's own items and only item fields (FUP-8). Never copy other note text.
- **S-5** Do not log message bodies or email addresses. Error messages name files, keys and ids, not personal data.
- **S-6** Before each release run the dependency audit (`pip-audit` is the proposed tool; ask before adding) and keep dependencies pinned and few.

### E. Errors and output

- **E-1** Exit codes: `0` success (warnings allowed), `1` runtime or not-found, `2` usage (NFR-3).
- **E-2** Results to stdout, warnings and errors to stderr. Every error says what to do next (NFR-4).
- **E-3** Warnings are stable, specific and include the file and line when there is one. Never swallow a problem: if something is skipped, it is counted in the report.
- **E-4** Destructive or irreversible steps (migration, overwrite) are preceded by a backup (NFR-2). Provide `--dry-run` for `ingest` and `followup`.

### D. Documentation and change control

- **D-1** Every change updates `README.md`, `design.md` and `CHANGELOG.md` where affected (NFR-8). A spec or behaviour change is recorded in `CHANGELOG.md` with the requirement IDs.
- **D-2** When code and spec disagree, stop. Fix `requirements.md` first, then the module spec, `design.md` and `tasks.md`, then the code.
- **D-3** Decisions record the options considered and why, in `design.md`.
- **D-4** When a task finishes, check it off in its `tasks.md` (P-4a) and report which requirement IDs are now covered by passing tests.

### Definition of done (all must be true, and stated in the report)

1. The module's open items were answered and recorded in `requirements.md`.
2. Tests were written first and pass. The full suite is green, including the static audits and the traceability test.
3. Every cited requirement ID and §12 row has a passing test.
4. No rule above was bent. Any exception is named in the report.
5. `--dry-run` was tried where the task touches ingest or follow-up behaviour.
6. `/code-review` was run and its findings addressed.
7. `README.md`, `design.md`, `CHANGELOG.md` and `tasks.md` are current.

## Engineering practices taken from the meeting notes

The notes carry few explicit engineering rules. These practices come from the incidents, decisions and plans in them. Treat them as team norms. Tell the user if you believe one does not fit.

| Practice | Where it comes from | How we apply it |
|---|---|---|
| **Idempotency keys on side effects** | `2026-09-21-incident-review`: a payment call was retried without an idempotency key and 41 customers were charged twice. | Re-running `ingest` changes nothing. `followup` records a hash per owner and never creates a second draft for the same item set unless `--force` (ING-3, FUP-7). |
| **A regression test with every bug fix** | `2026-09-21` (regression test for double charge), `2026-09-25` (critical bug list), `2026-09-15` (pagination bug past 50 rows). | Reproduce the bug in a failing test first, then fix it. `list` has a test with more than 50 rows (LIST-4). |
| **Write a test plan for the known risk area, using realistic data** | `2026-09-03` (rounding is the main test risk), `2026-09-09` (test data blocked QA), `2026-09-14` (acceptance tests for the flow). | Date resolution and owner resolution are our "rounding". They get table-driven tests. The real `notes/` corpus is the fixture set. Acceptance tests are derived from requirement wording. |
| **Dry run before anything irreversible** | `2026-09-17` (dry run on staging), `2026-09-29` and `2026-10-08` (cutover and go/no-go). | `ingest --dry-run` and `followup --dry-run` show exactly what would happen. Try `--dry-run` before a real run. |
| **Snapshot first, and have a written rollback plan** | `2026-09-03` (snapshot the production DB), `2026-10-08` (rollback plan written before "go"). | Back up the store before any migration or destructive operation. Document the rollback in `design.md` (NFR-2). |
| **Security hygiene** | `2026-10-09` (MFA, patch advisories, revoke access, keep findings inside the group), `2026-09-23` (rotate credentials). | No secrets or real emails in the repo or fixtures. Run the dependency audit before each release and keep dependencies few. Drafts contain only the recipient's own items (FUP-8). |
| **Every task has an owner and a date** | `2026-09-17` (checklist needs a sign-off owner), `2026-09-30` (someone has to own the plan). | This is the product's reason to exist. Reports surface unowned and undated items. |
| **Write it down: runbook, architecture overview, changelog** | `2026-10-12` (migration runbook), `2026-09-30` (architecture overview to stop repeated questions), `2026-09-18` (changelog not kept since August), `2026-10-09` (incident response doc). | Keep `README.md` (usage and runbook), `design.md` and `CHANGELOG.md` current with every change (NFR-8). |
| **Settle API disagreements in writing** | `2026-09-18` (agree on the component API). | Decisions and rejected options go in `design.md`. |
| **Communication should be accessible** | `2026-10-05` (review the welcome email for accessibility). | Draft emails are plain text, short sections, no layout tricks (FUP-2). |
| **Peer review before merge** | `2026-10-07` (PR review requested in standup). | Changes go through review. Use `/code-review` before calling work done. |

## Working rules

- **Ask before assuming.** If the spec is silent or contradictory, ask the user.
- **Before any call that touches Gmail,** confirm that it is a create-draft call. Never call send, reply or forward operations.
- **Do not run `followup` for real** against a live mailbox during development without the user's go-ahead. Use `--dry-run` or a fake connector in tests.
- **Keep dependencies small.** Ask before adding one.
- **Make sure tests are green** and §12 coverage is current before saying a task is done.
- **No subagents** (P-1). Do the work directly. Do not delegate to the Agent tool, forks, workflows or other sessions.
- **Follow the strict standards** in "Development standards (strict)" above for every task.
- **Report faithfully.** If a test fails or a step was skipped, say so.
