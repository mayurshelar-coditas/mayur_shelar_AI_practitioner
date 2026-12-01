# `metadata` — meeting metadata extraction

**Responsibility:** read the meeting date, attendees and title from a note, in `# Meeting:` header form or YAML front matter. Falls back to the filename date when the date is unparseable, and warns when the weekday contradicts the date.

**Requirements:** META-1..5. (Date *formats* here; relative due-date phrases belong in `dates`.)

**Depends on:** none (pure functions).

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
