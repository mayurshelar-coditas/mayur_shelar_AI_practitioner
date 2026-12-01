# `owners` — owner resolution and roster

**Responsibility:** turn a raw owner phrase into a canonical person, a group, unassigned, or **ambiguous** (with the candidate list). Handles first name, `Priya N.`, `@anita`, full name, `Everyone`/`Team`, `Someone`/`TBD`, `A & B`, and `X (with Y)`. Resolves against attendees first, then the roster. Never resolves by elimination. Also resolves the `--owner` / `followup` argument.

**Requirements:** OWN-1..9. Alias file from Q3 (via `config`).

**Depends on:** `config` (roster, aliases).

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
