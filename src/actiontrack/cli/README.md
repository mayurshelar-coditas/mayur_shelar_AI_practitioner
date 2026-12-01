# `cli` — command-line entry point

**Responsibility:** parse arguments for the four commands (`ingest`, `list`, `done`, `followup`), dispatch to the modules below, print results to stdout and warnings/errors to stderr, and map outcomes to exit codes. Provides the `--today` / `ACTIONTRACK_TODAY` flags.

**Requirements:** NFR-3 (exit codes 0/1/2), NFR-4 (stdout vs stderr, actionable errors), STAT-2 (clock flags), LIST-5 (usage errors → 2).

**Depends on:** `ingest`, `listing`, `done`, `followup`, `config`, `status`.

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
