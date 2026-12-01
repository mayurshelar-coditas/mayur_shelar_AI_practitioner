# Changelog

Every spec or behaviour change is recorded here with the requirement IDs it touches (CLAUDE.md rule 3, D-1). Newest first.

## 2026-12-01 — implementation of the first ten modules

Test-first, against the `test_cases.md` of each module. No requirement wording changed beyond the v0.4 decisions below.

### Added
- Code under `src/actiontrack/` for `status`, `config`, `metadata`, `parser`, `dates`, `owners`, `dedup`, `store`, `ingest`, `listing`. `cli`, `done`, `gmail` and `followup` are not built.
- `tests/` (549 tests), `tests/corpus_manifest.json` (hash guard for `notes/`), static audits (system clock, print/exit, SQL literals, paging, imports, secrets), `pyproject.toml`, `requirements-dev.txt`, `.gitignore`, `actiontrack.example.toml`, `design.md` (draft, pending approval), an expanded `README.md`.
- Extra test cases added to the module `test_cases.md` files before their tests (rule T-11): `config` TC-CFG-28 to 30; `parser` TC-PARSE-85; `dates` TC-DUE-127 to 149 (22 corpus phrases the first draft missed, found by the corpus guard TC-DUE-124).

### Changed
- `test_cases.md`: every row whose open item was answered went from `BLOCKED` to `READY`. Still `BLOCKED`: TC-CFG-22, TC-CFG-23 (D-CFG-5), TC-STORE-09 (D-DUP-5). TC-PARSE-63, TC-PARSE-64 and TC-DUE-125 were rewritten to match D-PARSE-2.
- `dedup.Source` gained a `checked` flag (the store keeps it per source).

### Decisions made while implementing (all in `design.md`; approved by the user on 2026-12-01)
- D-3 merged task wording is the earliest occurrence's; D-4 `done_at` is the earliest ticking occurrence's meeting date; D-7 the parser finds the due-phrase boundary with a closed lexical test and never imports `dates`; D-10 `load_config` treats a missing file as defaults, also for an explicit path; D-11 an alias applies only to a real candidate; D-13 `ingest` and `listing` return data and raise typed errors, `cli` maps them to exit codes.

### Not verified yet
- Exit codes and stderr output (the `cli` tasks); `/code-review` was not run (it may start subagents, which P-1 forbids); `ruff` and `mypy` are not installed (C-3).

## 2026-12-01 — requirements v0.4: open items of the first ten modules answered

The user answered the open items of `status`, `config`, `metadata`, `parser`, `dates`, `owners`, `dedup`, `store`, `ingest` and `listing` in chat and asked for implementation to start. Each decision has an ID (`D-STAT-1` … `D-CLI-1`) in `requirements.md` §11, "Resolved module open items". Summary of the behaviour they fix:

### Changed
- **A3:** the config format is TOML (`tomllib`), not "YAML or TOML". No new dependency (D-CFG-1).
- **DUE-6:** the latest occurrence *that has a due date* wins. A later no-date repeat does not erase the date (D-DUP-1). Requirements affected: DUE-6, DUP-1.
- **PARSE-5:** `for …` is not a separator. The raw due phrase excludes the separator word. The task excludes the due phrase. `@handle:` is an owner marker. A bare trailing `tomorrow`/`today`/`EOD` is a due phrase (D-PARSE-2, 3, 6). Requirements affected: PARSE-5, DUE-5, A6.
- **OWN-7:** a phrase that matches nobody becomes `Unassigned` with an `owner-not-in-roster` warning (D-OWN-6).
- **OWN-8, LIST-2:** `list --owner "Priya Nair"` excludes items whose ambiguity set contains her (D-OWN-5).
- **ING-4, STAT-3:** ingest is incremental and never deletes an item. A note-derived `done` is sticky (D-STORE-1, D-STORE-3).

### Test cases that no longer match the specification
These rows in the module `test_cases.md` files were written before the answers. The new answers change them. The tests follow the answers (CLAUDE.md rule 3); the `test_cases.md` rows are marked below and fixed in the same commit as the code:
- `parser` TC-PARSE-63 and TC-PARSE-64: with D-PARSE-2, `for Saturday 10 Oct` and `for November` stay in the task and the due phrase is `None`.
- `dates` TC-DUE-125: `for Saturday 10 Oct` is no longer in the expected-unresolved list. `for November` stays as a direct input to `dates` (TC-DUE-108).

### Still open (not blocking the first ten modules)
- D-CFG-5 Gmail server keys, D-DUP-4 (defaulted: confirm), D-DUP-5 alias re-link and `TC-STORE-09`.
- All open items of `gmail`, `followup`, `cli`, `done`.

## 2026-12-01 — test cases and spec gaps they exposed

### Added
- A `test_cases.md` beside each module's `specification.md` (14 files). Each case has an ID `TC-XXX-nn`, exact inputs and expected results, the test function name, and a status `READY` or `BLOCKED(OI n)`. Golden expectations (120 occurrences, 97 items, 13 done, 7 ambiguous, 2 unassigned, 3 group, 18 merged items, per-owner counts, every due-date resolution) were computed from the real `notes/` and checked by script.
- Rule T-11 in `CLAUDE.md`: tests implement `test_cases.md`.

### Spec gaps found (recorded as new or widened open items; **no requirement was changed**)
- `parser` OI 3 widened: does the task text still contain the due phrase (PARSE-5 "keeps its full wording" versus DUP-1 "removes the due phrase")?
- `parser` OI 6 (new): lines the PARSE-5 separator list does not cover: `@anita: …` (no ` to `), a bare trailing `tomorrow` in an `ACTION:` line, `results due 15 October`, and `by 10% — proposal by 2026-10-09`.
- `owners` OI 7 (new): a phrase that matches nobody. OI 4 widened: are qualifier forms such as `Priya N.` accepted as command-line arguments?
- `followup` OI 8 (new): layout details FUP-2 leaves open (greeting, omitting empty sections, "1 day" wording, closing line).
- `dedup` OI 1 widened: the latest occurrence of 13 of the 18 merged corpus items has no due date, so a literal reading of DUE-6 would erase their due dates. Also whether history records an unchanged repeat. OI 3 widened: where an undated occurrence sorts.
- `store` OI 3 widened: boxes un-ticked in an edited note. `ingest` OI 1 and OI 5 widened: how ING-5 reads for notes dated from their file name, and the definitions of the ING-6 report fields.
- `metadata` OI 1 widened: unclosed front matter, and front matter versus a body `Date:` line.
- Corrected a miscount of mine in `dedup` OI 1 (13 of 18, not 12).

## 2026-12-01 — task plan (no behaviour change)

### Added
- A `tasks.md` checklist beside each module's `specification.md` (14 files, 99 tasks), each starting with an open-items gate (`XXX-T0`).
- A root `tasks.md` with the phase order, the module build order and the shared work (scaffolding, traceability test, static audits, final review).
- The check-off protocol (P-4a) in `CLAUDE.md`.

## 2026-12-01 — requirements v0.3

### Fixed
- **§12 edge-case matrix: `Team` is a group owner, not unassigned.** The row "No owner (`Someone`, `TBD`, `Team`)" contradicted OWN-1, OWN-5 and Q7, which all treat `Team` like `Everyone`. Changes:
  - The "No owner" row now lists `Someone` and `TBD` only, with fixtures `…09-10` and `…09-18`.
  - The "Group owner" row now lists `Everyone` and `Team`, and adds the fixture `…10-01` ("Team to decide on the launch date").
  - Requirements affected: OWN-1, OWN-5, OWN-7. **No requirement wording changed.** Only the §12 test matrix was wrong.
  - Consequence: `Team to …` items get `owner_kind = group`, appear in `list`, and are never sent a follow-up.
- `src/actiontrack/owners/specification.md` open item 1 closed accordingly.

### Added
- This file.
- A `specification.md` for each of the 14 modules under `src/actiontrack/`, and "Development standards (strict)" in `CLAUDE.md`. These contain no behaviour change.
