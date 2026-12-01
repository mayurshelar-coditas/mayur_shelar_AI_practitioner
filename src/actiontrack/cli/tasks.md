# `cli` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | NFR-3, NFR-4, STAT-2, LIST-5, ING-8, DONE-2, OWN-8, FUP-4, FUP-10 |
| **Needs modules** | `ingest`, `listing`, `done`, `followup`, `config`, `status` (build last) |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **CLI-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [ ] **CLI-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [ ] Spec reviewed and approved by the user
    - [ ] #1 Precedence of `--today` and `ACTIONTRACK_TODAY`
    - [ ] #2 How the store path and config path are chosen
    - [ ] #3 Exit code when `followup` has nothing to send
    - [ ] #4 Exit code when an owner argument matches nobody
  - Evidence: _pending_

- [ ] **CLI-T1 — Argument parser skeleton**
  - Reqs: NFR-3, requirements §2 (four commands only)
  - Needs: CLI-T0
  - Do: stdlib `argparse` with exactly `ingest`, `list`, `done`, `followup` and the flags in the spec; a `main()` that only wires and exits; every command function returns an exit code.
  - Done when: an unknown command or flag exits 2; there is no fifth command; `--help` works.
  - Tests: `test_NFR_3_exit_code_usage_error`
  - Evidence: _pending_

- [ ] **CLI-T2 — Clock wiring**
  - Reqs: STAT-2, NFR-1
  - Needs: CLI-T1, STAT-T1
  - Do: build the clock once from `--today`, `ACTIONTRACK_TODAY` or the system date (precedence from T0 #1) and pass it down; an invalid value exits 2.
  - Done when: precedence tests pass and no other module builds a system clock.
  - Tests: `test_STAT_2_today_flag_overrides_env`, `test_STAT_2_invalid_today_exits_2`
  - Evidence: _pending_

- [ ] **CLI-T3 — Exception-to-exit-code mapper**
  - Reqs: NFR-3, NFR-4
  - Needs: CLI-T1
  - Do: one table that maps typed domain errors to exit codes and messages (see the exit-code map in the spec); the only place that catches domain exceptions and calls `sys.exit`; every message says what to do next.
  - Done when: every row of the map has a test; an unexpected exception exits 1 with a short message and is never silently swallowed.
  - Tests: `test_NFR_3_exit_code_*` (one per row)
  - Evidence: _pending_

- [ ] **CLI-T4 — Wire `ingest`, `list` and `done`**
  - Reqs: ING-8, LIST-5, DONE-2, OWN-8, NFR-4
  - Needs: CLI-T2, CLI-T3, ING-T6, LIST-T5, DONE-T1, CFG-T2
  - Do: call each command module; results to stdout, warnings and errors to stderr.
  - Done when: stream separation is tested; the exit codes match the map.
  - Tests: `test_NFR_4_results_on_stdout_errors_on_stderr`
  - Evidence: _pending_

- [ ] **CLI-T5 — Wire `followup` and the Gmail connector**
  - Reqs: FUP-4, FUP-10, NFR-3
  - Needs: CLI-T4, FUP-T5, GML-T3
  - Do: construct the real connector only for `followup` and only when not `--dry-run`; tests inject the fake.
  - Done when: `--dry-run` never constructs or calls the connector; a missing email and a connector failure both exit 1.
  - Tests: `test_NFR_3_exit_code_followup_missing_email`, `test_NFR_3_exit_code_followup_connector_failure`
  - Evidence: _pending_

- [ ] **CLI-T6 — End-to-end smoke tests through the real entry point**
  - Reqs: NFR-3, NFR-4, NFR-6
  - Needs: CLI-T5, LIST-T6, FUP-T7
  - Do: run the installed entry point as a subprocess on a temp copy of the corpus: `ingest --dry-run`, `ingest`, `ingest` again, `list`, `done`, `followup --dry-run`, all under a fixed `--today`.
  - Done when: exit codes and streams match the spec; the second `ingest` reports nothing new; no network is touched.
  - Tests: `test_cli_smoke_end_to_end`
  - Evidence: _pending_

- [ ] **CLI-T7 — Static audit: only `cli` prints and exits**
  - Reqs: A-4 (CLAUDE.md), NFR-4
  - Needs: CLI-T3
  - Do: a test that fails on `print(` or `sys.exit(` anywhere in `src/` outside `cli`.
  - Done when: passes now and fails on a deliberate violation (prove once, then remove it).
  - Tests: `test_CLI_4_no_module_calls_sys_exit`, `test_CLI_no_print_outside_cli`
  - Evidence: _pending_

## Coverage

| Requirement | Tasks |
|---|---|
| NFR-3 | CLI-T1, T3, T5, T6 |
| NFR-4 | CLI-T3, T4, T6, T7 |
| STAT-2 | CLI-T2 |
| LIST-5 | CLI-T4 |
| ING-8 | CLI-T4 |
| DONE-2 | CLI-T4 |
| OWN-8 | CLI-T4 |
| FUP-4 | CLI-T5 |
| FUP-10 | CLI-T5 |
