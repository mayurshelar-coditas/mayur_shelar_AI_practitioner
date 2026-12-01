# `done` — the done command

**Responsibility:** mark an item done and record when. Already-done is a no-op (exit 0). Unknown id exits 1 and names the id. The manual done survives re-ingest.

**Requirements:** DONE-1, DONE-2, STAT-3.

**Depends on:** `store`, `status` (clock for the done date).

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
