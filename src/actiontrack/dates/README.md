# `dates` — due-date resolution

**Responsibility:** resolve a raw due phrase to an absolute ISO date using the meeting date as anchor (`Friday`, `tomorrow`, `end of next week`, `mid-October`, `Oct 3rd`, `from 9 Oct`, …). Year roll-over rule. Unrecognised phrase or unknown anchor gives `null` plus a warning, never a guess.

**Requirements:** DUE-1..5. Table-driven tests are mandatory (the project's "rounding" risk area).

**Depends on:** none (pure functions).

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
