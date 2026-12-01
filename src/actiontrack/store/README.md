# `store` — SQLite persistence

**Responsibility:** the single local SQLite file (path configurable): items, sources, due-date history, manual-done records, and follow-up draft records (owner, item-set hash, draft id). Assigns stable integer ids. Backs the file up before any migration or destructive operation. Rollback path is documented in `design.md`.

**Requirements:** NFR-2, DUP-6, ING-3, ING-4, STAT-3, DONE-1, FUP-7 (draft records).

**Depends on:** `config` (store path).

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
