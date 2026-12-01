# `ingest` — folder scan and ingest pipeline

**Responsibility:** orchestrate `ingest <folder>`: pick up `*.md` files, skip bad files with a warning, order notes chronologically, run parse → resolve → dedup → store, honour `--dry-run`, and print the run report.

**Requirements:** ING-1..8. Counts unowned / ambiguous / undated items for the report (OWN-7). Fans out `A & B to …` into one item per owner (OWN-6).

**Depends on:** `metadata`, `parser`, `owners`, `dates`, `dedup`, `store`.

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
