# `cli` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | NFR-3, NFR-4, STAT-2, LIST-5, ING-8, DONE-2, OWN-8, FUP-4, FUP-10 ([requirements.md](../../../requirements.md)) |

## How to read this file

- **ID** `TC-CLI-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** I integration (calling the command function directly) · E end to end (the installed entry point as a subprocess) · S static audit.
- **Status:** `READY` can be implemented once `CLI-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer.
- "Stdout" and "stderr" are captured separately. "Exit" is the process exit code.
- Commands are written `actiontrack <args>`. Tests that need a store use a temporary store path; how that path reaches the program (flag, variable or config) is OI 2, so cases that need it are marked.
- No test here uses the real clock, the network or a real mailbox. The Gmail connector is replaced by the fake; end-to-end tests use only `--dry-run` for `followup`.

## A. The four commands and nothing else — NFR-3, requirements §2

| ID | Req | Command | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CLI-01 | NFR-3 | `actiontrack` (no arguments) | exit 2; stderr shows a usage message; stdout empty | `test_NFR_3_exit_code_usage_error` | I | READY |
| TC-CLI-02 | NFR-3 | `actiontrack --help` | exit 0; stdout lists exactly the commands `ingest`, `list`, `done`, `followup`; the text contains none of `send`, `reply`, `forward`, `remind` | `test_NFR_3_exit_code_usage_error` | I | READY |
| TC-CLI-03 | NFR-3 | `actiontrack ingest --help`, `list --help`, `done --help`, `followup --help` | exit 0 each; each lists its flags: `--dry-run`; `--owner`, `--status`, `--due-before`, `--json`; none; `--dry-run`, `--force`, `--all` | `test_NFR_3_exit_code_usage_error` | I | READY |
| TC-CLI-04 | NFR-3 | `actiontrack remind`, `actiontrack undone 2`, `actiontrack send` | exit 2; stderr names the bad command and lists the valid four | `test_NFR_3_exit_code_usage_error` | I | READY |
| TC-CLI-05 | NFR-3 | `actiontrack list --bogus` | exit 2 | `test_NFR_3_exit_code_usage_error` | I | READY |
| TC-CLI-06 | NFR-3 | `ingest` with no folder; `ingest a b` | exit 2 | `test_NFR_3_exit_code_usage_error` | I | READY |
| TC-CLI-07 | NFR-3 | `python -m actiontrack list` and the installed script `actiontrack list` | the same behaviour and exit code | `test_NFR_3_exit_code_usage_error` | E | READY |

## B. The exit-code map — NFR-3, NFR-4

One row per row of the specification's map. Each case raises or provokes the situation and checks the exit code, the stream and that the message says what to do next.

| ID | Req | Situation | Exit | Stderr must contain | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-CLI-08 | ING-8 | `ingest` of a missing folder | 1 | the path; "pass an existing directory" | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-09 | ING-8 | `ingest` of a path that is a file | 1 | the path; "not a directory" | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-10 | ING-2 | `ingest` of a folder with one binary file | 0 | the file name and the reason | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-11 | LIST-5 | `list --status bogus` | 2 | the bad value and `open, done, overdue` | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-12 | LIST-5 | `list --due-before 2026-13-01` | 2 | `YYYY-MM-DD` | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-13 | LIST-5 | `list` with no match | 0 | (nothing; the message is on stdout) | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-14 | OWN-8 | `list --owner Priya` (two Priyas) | 2 | `Priya Nair` and `Priya Shah` | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-15 | OWN-8 | `followup Priya` | 2 | `Priya Nair` and `Priya Shah` | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-16 | OWN-8 | an owner argument that matches nobody | 1 | that no such person is on the roster and how to add one | `test_NFR_3_exit_code_*` | I | BLOCKED(OI 4) |
| TC-CLI-17 | DONE-2 | `done 999` | 1 | `999` and `actiontrack list` | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-18 | DONE-1 | `done` of an item already done | 0 | (nothing; the message is on stdout) | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-19 | FUP-4 | `followup` for an owner with no email | 1 | the owner and how to add the address | `test_NFR_3_exit_code_followup_missing_email` | I | READY |
| TC-CLI-20 | FUP-10 | `followup` with a failing connector | 1 | the connector's own error text | `test_NFR_3_exit_code_followup_connector_failure` | I | READY |
| TC-CLI-21 | STAT-2 | `--today 2026-13-01` | 2 | the value and `YYYY-MM-DD` | `test_STAT_2_invalid_today_exits_2` | I | READY |
| TC-CLI-22 | NFR-5 | a config file with a `password` key | 1 | the file, the key and the fix | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-23 | NFR-2 | a store written by a newer version | 1 | that it needs a newer actiontrack | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-24 | NFR-3 | an unexpected `RuntimeError("boom")` raised inside a command | 1 | `boom` and a request to report it; no Python traceback is printed by default | `test_NFR_3_exit_code_*` | I | READY |
| TC-CLI-25 | NFR-3 | every row above | the only exit codes ever produced are 0, 1 and 2 | `test_NFR_3_exit_code_*` | I | READY |

## C. Streams — NFR-4

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CLI-26 | NFR-4 | `list` on a store with rows | stdout has the rows; stderr is empty | `test_NFR_4_results_on_stdout_errors_on_stderr` | I | READY |
| TC-CLI-27 | NFR-4 | any error row of section B with exit 1 or 2 | stdout is empty; stderr is not | `test_NFR_4_results_on_stdout_errors_on_stderr` | I | READY |
| TC-CLI-28 | NFR-4 | `ingest` of the corpus | stdout is the report only; the warnings (2 skips and 1 date fallback) are on stderr; stdout has no line beginning `warning:` | `test_NFR_4_results_on_stdout_errors_on_stderr` | I | READY |
| TC-CLI-29 | NFR-4 | `followup ... --dry-run` | the draft is on stdout; stderr empty | `test_NFR_4_results_on_stdout_errors_on_stderr` | I | READY |
| TC-CLI-30 | NFR-4 | every error message of section B | says what to do next (a command to run, a flag to add, or a file to edit) | `test_NFR_4_results_on_stdout_errors_on_stderr` | I | READY |
| TC-CLI-31 | NFR-4 | `followup` for a subject containing an em dash, run with `LC_ALL=C` and no `PYTHONIOENCODING` | prints without a `UnicodeEncodeError`: output is written as UTF-8 | `test_NFR_4_results_on_stdout_errors_on_stderr` | E | READY |

## D. The clock — STAT-2, NFR-1

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CLI-32 | STAT-2 | `list --today 2026-10-15` | the clock handed down is 2026-10-15 | `test_STAT_2_today_flag_overrides_env` | I | READY |
| TC-CLI-33 | STAT-2 | env `ACTIONTRACK_TODAY=2026-10-16`, no flag | the clock is 2026-10-16 | `test_STAT_2_today_flag_overrides_env` | I | READY |
| TC-CLI-34 | STAT-2 | the flag `2026-10-15` and the env `2026-10-16` | the clock is 2026-10-15 (flag first) | `test_STAT_2_today_flag_overrides_env` | I | BLOCKED(OI 1) |
| TC-CLI-35 | STAT-2 | neither | the system clock is used | `test_STAT_2_today_flag_overrides_env` | I | READY |
| TC-CLI-36 | STAT-2 | `--today 2026-13-01`, `--today 15-10-2026`, `--today ""` | exit 2 each | `test_STAT_2_invalid_today_exits_2` | I | READY |
| TC-CLI-37 | STAT-2 | env `ACTIONTRACK_TODAY=notadate` | exit 2, stderr names the variable | `test_STAT_2_invalid_today_exits_2` | I | READY |
| TC-CLI-38 | NFR-1 | a command that runs one clock-built component | the system clock object is created **once** and the same instance is passed to every module that needs it | `test_STAT_2_today_flag_overrides_env` | I | READY |

## E. Wiring: ingest, list, done — ING-8, LIST-5, DONE-2

| ID | Req | Command | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CLI-39 | ING-7 | `ingest <corpus copy> --dry-run` | exit 0; the report on stdout; no store file | `test_NFR_4_results_on_stdout_errors_on_stderr` | I | BLOCKED(OI 2) |
| TC-CLI-40 | LIST-6 | `list --json` on a seeded store | stdout parses with `json.loads`; nothing else is on stdout | `test_NFR_4_results_on_stdout_errors_on_stderr` | I | READY |
| TC-CLI-41 | LIST-2 | `list --status overdue --owner Sam --due-before 2026-12-01 --json` | all flags are accepted together | `test_NFR_4_results_on_stdout_errors_on_stderr` | I | READY |
| TC-CLI-42 | DONE-1 | `done 2` then `done 2` | exit 0 both times; the second says already done | `test_NFR_4_results_on_stdout_errors_on_stderr` | I | READY |
| TC-CLI-43 | NFR-2 | store path from the flag, the variable and the config | each selects the store; the order of precedence is as decided in OI 2 | `test_NFR_2_store_path_default_and_override` | I | BLOCKED(OI 2) |

## F. Wiring: followup and the connector — FUP-4, FUP-10

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CLI-44 | FUP-6 | `followup "Priya Nair" --dry-run` with a connector factory that raises if built | exit 0; the factory is never called | `test_NFR_3_exit_code_followup_missing_email` | I | READY |
| TC-CLI-45 | FUP-4 | the fake connector injected, `followup "Priya Nair"` with an email on the roster | exit 0; the fake has exactly 1 call | `test_NFR_3_exit_code_followup_missing_email` | I | READY |
| TC-CLI-46 | FUP-4 | `followup "Sam Okafor"` (no email) | exit 1; the fake has 0 calls | `test_NFR_3_exit_code_followup_missing_email` | I | READY |
| TC-CLI-47 | FUP-10 | the fake raises `quota exceeded` | exit 1 and the text on stderr | `test_NFR_3_exit_code_followup_connector_failure` | I | READY |
| TC-CLI-48 | FUP-9 | `followup --all` | wired as specified once Q6 is answered | `test_NFR_3_exit_code_followup_missing_email` | I | BLOCKED(Q6) |

## G. No network outside `followup` — NFR-5

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CLI-49 | NFR-5 | socket creation made to raise, then `ingest`, `list` and `done` run | each exits normally: none touches the network | `test_cli_smoke_end_to_end` | I | READY |
| TC-CLI-50 | NFR-5 | the same with `followup --dry-run` | exits 0: a dry run touches no network either | `test_cli_smoke_end_to_end` | I | READY |

## H. End-to-end smoke test on the real corpus — NFR-3, NFR-4, NFR-6

The test copies `notes/` to a temporary folder, uses a temporary store and config (fake `@example.com` roster), runs the installed entry point as a subprocess, and always passes `--today 2026-10-15`. Steps run in this order and share the store.

| ID | Step | Command | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CLI-51 | 1 | `ingest <folder> --dry-run` | exit 0; the report shows files read 33, skipped 2, ignored 1; no store file exists | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-52 | 2 | `ingest <folder>` | exit 0; the report shows new items 97; stderr has exactly the 2 skip warnings and the 1 date-fallback warning (plus any due warnings that the parser's open items decide) | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-53 | 3 | `ingest <folder>` again | exit 0; new items 0 | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-54 | 4 | `list` | exit 0; 97 data lines; ids 1 to 97 | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-55 | 5 | `list --owner Priya` | exit 2; stderr names `Priya Nair` and `Priya Shah`; stdout empty | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-56 | 6 | `done 1` | exit 0 (id 1 is Priya Nair's `send the revised quote to Acme`, which is already done through a note, so the output says it is already done) | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-57 | 7 | `done 9999` | exit 1; stderr names `9999` | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-58 | 8 | `followup "Meera Iyer" --dry-run` | exit 0; stdout is the draft with 6 overdue and 2 open items (see `followup` TC-FUP-57 and 58) | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-59 | 9 | `followup "Sam Okafor" --dry-run` (no address) | exit 1 | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-60 | 10 | `followup Rahul --dry-run` | exit 2; stderr names `Rahul Mehta` and `Rahul Verma` | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |
| TC-CLI-61 | all | the whole sequence | no step contacts the network; no step writes into the copied notes folder (its files are byte-identical at the end) | `test_cli_smoke_end_to_end` | E | BLOCKED(OI 2) |

## I. Static audits — A-4

Each audit is run on a synthetic tree first to prove it can fail.

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CLI-62 | A-4 | a synthetic module outside `cli` that calls `sys.exit(1)`, `exit()`, `quit()` or `os._exit(1)` | one violation each; the same calls inside `cli` are allowed; the real `src/` is clean | `test_CLI_4_no_module_calls_sys_exit` | S | READY |
| TC-CLI-63 | A-4 | a synthetic module outside `cli` that calls `print(` | a violation; inside `cli` it is allowed; the real `src/` is clean | `test_CLI_no_print_outside_cli` | S | READY |
| TC-CLI-64 | A-4 | the `cli` source | catches domain errors in exactly one place (the mapper); no other module catches `Exception` or a bare `except` | `test_CLI_no_print_outside_cli` | S | READY |

## Coverage

| Requirement | Cases |
|---|---|
| NFR-3 | TC-CLI-01 to 07, 08 to 25, 51 to 61 |
| NFR-4 | TC-CLI-26 to 31, 40 to 42 |
| STAT-2 | TC-CLI-21, 32 to 38 |
| LIST-5 | TC-CLI-11 to 13 |
| ING-8 | TC-CLI-08, 09 |
| DONE-2 | TC-CLI-17 |
| OWN-8 | TC-CLI-14 to 16 |
| FUP-4 | TC-CLI-19, 45, 46 |
| FUP-10 | TC-CLI-20, 47 |
| NFR-5 | TC-CLI-22, 49, 50 |
| A-4 | TC-CLI-62 to 64 |
