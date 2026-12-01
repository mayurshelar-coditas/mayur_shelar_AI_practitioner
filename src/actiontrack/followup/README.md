# `followup` — the followup command and draft composition

**Responsibility:** collect one owner's open and overdue items, compose the plain-text draft (Overdue section first, then Open; own items only), handle `--dry-run`, `--force`, `--all`, and the idempotency hash. Refuses ambiguous owner arguments and owners without an email. Lists skipped unowned, group and ambiguous items.

**Requirements:** FUP-1, 2, 4, 5, 6, 7, 8, 9 (depends on Q6), 10.

**Depends on:** `store`, `status`, `owners`, `config` (roster emails), `gmail`.

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
