# `cli` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval (SDD phase 1/2) |
| **Serves** | NFR-3, NFR-4, STAT-2, LIST-5, ING-8, DONE-2, OWN-8, FUP-4, FUP-10 |
| **Depends on** | `ingest`, `listing`, `done`, `followup`, `config`, `status` |
| **Source of truth** | [requirements.md](../../../requirements.md). If this file disagrees with it, requirements.md wins and this file is fixed. |

## 1. Purpose

The only entry point. It parses arguments, builds the dependencies (clock, config, store), calls one command module, prints the result, and turns outcomes into exit codes. **It contains no business logic.**

## 2. Scope

**In:** the four commands and their flags; the `--today` / `ACTIONTRACK_TODAY` clock override; stdout/stderr discipline; the single place where exceptions become exit codes.
**Out:** parsing, resolving, storing, drafting (other modules). A fifth command (out of scope, requirements §2).

## 3. Command surface

| Command | Flags | Module |
|---|---|---|
| `ingest <folder>` | `--dry-run` | `ingest` |
| `list` | `--owner`, `--status`, `--due-before`, `--json` | `listing` |
| `done <id>` | — | `done` |
| `followup <owner>` | `--dry-run`, `--force`, `--all` (FUP-9) | `followup` |
| (all) | `--today YYYY-MM-DD` | `status` |

## 4. Rules

- **CLI-1 (NFR-3)** Exit `0` = success, warnings allowed. `1` = runtime or not-found error. `2` = usage error (bad flag, invalid value, ambiguous owner argument).
- **CLI-2 (NFR-4)** Results to stdout. Warnings and errors to stderr. Every error message says what to do next.
- **CLI-3 (STAT-2)** `--today` and `ACTIONTRACK_TODAY` must be `YYYY-MM-DD`. An invalid value is a usage error (exit 2).
- **CLI-4** The CLI is the **only** layer that catches domain exceptions and maps them to exit codes. Other modules raise typed errors and never call `sys.exit`.
- **CLI-5** The CLI builds the clock once and passes it down. No other module reads the system date (NFR-1).

### Exit-code map (from the requirements)

| Situation | Code | Req |
|---|---|---|
| `ingest` folder missing or not a directory | 1 | ING-8 |
| Bad file inside the folder | 0 (warn) | ING-2 |
| `list` invalid `--status` or malformed date | 2 | LIST-5 |
| `list` no matches | 0 | LIST-5 |
| `--owner` / `followup` argument matches several people | 2 (candidates printed) | OWN-8, FUP-5 |
| `done` unknown id | 1 (names the id) | DONE-2 |
| `done` already done | 0 (no-op message) | DONE-1 |
| `followup` owner has no email | 1 | FUP-4 |
| `followup` connector failure | 1 (connector's error) | FUP-10 |

## 5. Tests required (names follow the ID)

`test_NFR_3_exit_code_*` (one per row above), `test_NFR_4_results_on_stdout_errors_on_stderr`, `test_STAT_2_today_flag_overrides_env`, `test_STAT_2_invalid_today_exits_2`, `test_CLI_4_no_module_calls_sys_exit` (static check outside `cli`).

## 6. Module practices

- Use stdlib `argparse` (no CLI framework without approval).
- A command function takes parsed arguments and returns an exit code; `main()` only wires and exits. This makes every command testable without a subprocess.
- Test with the real entry point in a few smoke tests, and with direct calls elsewhere.

## 7. Open items (need a user answer; do not guess)

1. **Precedence** when both `--today` and `ACTIONTRACK_TODAY` are set. Proposed: flag, then env, then system date.
2. **How the store path and config path are chosen** (flag, env var, default location). NFR-2 says "configurable" only.
3. Exit code when `followup` finds no open items (FUP-1 says "say so"). Proposed: `0`.
4. Exit code when a requested owner argument matches **nobody** (OWN-8 covers only "more than one"). Proposed: `1`.
