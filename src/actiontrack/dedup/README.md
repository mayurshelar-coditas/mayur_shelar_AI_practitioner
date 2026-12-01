# `dedup` — duplicate merging

**Responsibility:** decide when occurrences are one item (same owner or ambiguity set + same normalised task), merge them, keep every occurrence as a source, compute merged status (latest occurrence wins; done is sticky, with a "reopened-looking" warning) and the latest-dated due date with history. Never merges across people who share a first name.

**Requirements:** DUP-1..5, DUE-6, DUP-3 (Q8).

**Depends on:** none (pure functions over resolved occurrences). `store` assigns ids (DUP-6).

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
