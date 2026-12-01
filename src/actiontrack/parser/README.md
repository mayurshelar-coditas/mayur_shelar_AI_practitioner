# `parser` — action-item recognition

**Responsibility:** find items in a note body: checkboxes (`-`, `*`, `+`; `[ ]`, `[x]`, `[X]`; any depth), table rows under `Owner | Action | Due`, and `ACTION:` lines. Ignore blockquotes, fenced code, inline code and HTML comments. Split each line into raw owner phrase, task text and raw due phrase. Records the checked state and source line.

**Requirements:** PARSE-1..6.

**Depends on:** none (pure functions). Does not resolve owners or dates.

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
