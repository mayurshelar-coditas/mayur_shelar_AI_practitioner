# `config` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | FUP-4, OWN-2, Q3, NFR-2, NFR-5, A3 |
| **Needs modules** | none (build first) |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **CFG-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).

---

- [x] **CFG-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (check each; each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [x] Spec reviewed and approved by the user
    - [x] #1 Config format (TOML proposed) and dependency decision
    - [x] #2 Where the config file lives and how it is chosen
    - [x] #3 Alias file shape and scope (same file or separate)
    - [x] #4 Roster entries without an email allowed?
    - [x] #5 Gmail server keys allowed in the file: **deferred to the `gmail` module by D-CFG-5**; `config` only checks a `[gmail]` section for credential-looking keys, and TC-CFG-22/23 stay BLOCKED
  - Evidence: all open items answered by the user in chat on 2026-12-01 and recorded in `requirements.md` §11 (decisions `D-*`) and `CHANGELOG.md`; the user asked for implementation to start ("first 10 modules are done so you can proceed"), taken as spec approval.

- [x] **CFG-T1 — Typed settings objects and errors**
  - Reqs: A3, NFR-2
  - Needs: CFG-T0
  - Do: frozen dataclasses for roster, aliases, store settings, Gmail settings; `ConfigError` subclasses (missing key, invalid value, duplicate name).
  - Done when: all types fully annotated; no I/O in this file; errors carry file and key.
  - Tests: `test_config_error_names_file_and_key`
  - Evidence: `test_config_error_names_file_and_key` pass in `tests/test_config.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **CFG-T2 — Locate and load the config file**
  - Reqs: A3, NFR-2
  - Needs: CFG-T1
  - Do: find the file as decided in T0 #2, parse it with the chosen format, return the typed settings; defaults when the file is absent; documented default store path.
  - Done when: missing file returns defaults and is not an error; store path default and override both work.
  - Tests: `test_A3_roster_loads`, `test_NFR_2_store_path_default_and_override`, `test_config_missing_file_ok_for_non_followup_commands`
  - Evidence: `test_A3_roster_loads`, `test_NFR_2_store_path_default_and_override`, `test_config_missing_file_ok_for_non_followup_commands` pass in `tests/test_config.py`; the full suite is green (549 passed, 2026-12-01). TC-CFG-11 (`list`, `done`, `ingest` through the CLI) is checked with the `cli` tasks; TC-CFG-22 and TC-CFG-23 stay BLOCKED (D-CFG-5).

- [x] **CFG-T3 — Validation**
  - Reqs: NFR-5, Q3, NFR-4
  - Needs: CFG-T2
  - Do: unique roster names after case-folding; alias targets must exist in the roster; plausible email shape; reject credential-looking keys; every error names file, key and the fix.
  - Done when: each invalid case is rejected with an actionable message; nothing is silently accepted.
  - Tests: `test_config_duplicate_roster_name_rejected`, `test_Q3_alias_loads_and_validates_target_is_in_roster`, `test_NFR_5_credential_looking_key_rejected`
  - Evidence: `test_config_duplicate_roster_name_rejected`, `test_Q3_alias_loads_and_validates_target_is_in_roster`, `test_NFR_5_credential_looking_key_rejected` pass in `tests/test_config.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **CFG-T4 — Roster lookups**
  - Reqs: FUP-4, OWN-2
  - Needs: CFG-T3
  - Do: `email_for(name)` returns the address or "not found" (never a guess); `names()` returns roster names, sorted, for `owners`.
  - Done when: unknown name returns not-found; lookup is case-insensitive; results are sorted.
  - Tests: `test_FUP_4_missing_email_returns_not_found`
  - Evidence: `test_FUP_4_missing_email_returns_not_found` pass in `tests/test_config.py`; the full suite is green (549 passed, 2026-12-01).

- [x] **CFG-T5 — Example config and ignore rules**
  - Reqs: NFR-5
  - Needs: CFG-T2
  - Do: commit `actiontrack.example.<ext>` with fake people and `@example.com` addresses only; git-ignore the real config and the store file; document both in `README.md`.
  - Done when: the example loads cleanly through `CFG-T2`; the scan test finds only reserved addresses.
  - Tests: `test_NFR_5_example_config_has_only_reserved_addresses`
  - Evidence: `test_NFR_5_example_config_has_only_reserved_addresses` pass in `tests/test_config.py`; the full suite is green (549 passed, 2026-12-01). `README.md` documents the example file and the ignore rules.

## Coverage

| Requirement | Tasks |
|---|---|
| A3 | CFG-T1, T2 |
| FUP-4 | CFG-T4 |
| OWN-2 (roster names) | CFG-T4 |
| Q3 | CFG-T3 |
| NFR-2 | CFG-T2 |
| NFR-5 | CFG-T3, T5 |
