# `config` — configuration

**Responsibility:** load the user's config file (YAML or TOML): roster of name → email, owner alias map for ambiguous names, store path, Gmail MCP server settings. Contains no secrets and no real addresses in the repo.

**Requirements:** FUP-4, OWN-2 (roster), Q3 (alias file), NFR-2 (store path), NFR-5, assumption A3.

**Depends on:** none.

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
