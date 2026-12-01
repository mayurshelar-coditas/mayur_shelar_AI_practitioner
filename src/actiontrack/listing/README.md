# `listing` — the list command

**Responsibility:** query the store and print rows (id, status, owner, task, due, sources). Filters `--owner`, `--status`, `--due-before`, combined with AND. Sort by due date (nulls last), then id. Always prints every row. `--json` output. Shows `(unassigned)` for null owners.

**Requirements:** LIST-1..6, OWN-7, OWN-8.

**Depends on:** `store`, `status`, `owners`.

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
