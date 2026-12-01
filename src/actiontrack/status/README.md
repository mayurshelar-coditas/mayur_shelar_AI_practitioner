# `status` — status derivation and clock

**Responsibility:** the injectable "today" clock and the derived status: `done`, `overdue` (not done and due < today), `open`. `overdue` is never stored. No due date is never overdue; due today is `open`.

**Requirements:** STAT-1, STAT-2, NFR-1 (determinism).

**Depends on:** none.

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
