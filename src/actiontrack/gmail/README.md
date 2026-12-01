# `gmail` — Gmail MCP client (create-draft only)

**Responsibility:** thin MCP client wrapper for the configured Gmail MCP server. It exposes **only** create-draft; send, reply and forward are not reachable. Surfaces connector errors unchanged. Network access lives here and nowhere else. A fake connector is provided for tests.

**Requirements:** FUP-3 (a test asserts there is no send path), FUP-10, NFR-5. Open: exact MCP tool name and transport (design.md).

**Depends on:** `config` (server settings).

> **Status:** placeholder. No code yet. The module boundary is proposed and will be fixed in `design.md` after approval (SDD phase 2).

**Specification:** [specification.md](specification.md) — read it before changing this module.
**Tasks:** [tasks.md](tasks.md) — the checklist for this module.

**Test cases:** [test_cases.md](test_cases.md) — the exact cases the tests implement.
