# `gmail` — tasks

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Requirements** | FUP-3, FUP-10, NFR-5 |
| **Needs modules** | `config` |

## How to use this file (for the agent doing the work)

1. Take the first unchecked task whose **Needs** are all checked. **GML-T0 must be fully checked before any other task** (P-3).
2. Test first (P-5): write the failing tests named under **Tests**, watch them fail, then implement.
3. Change `- [ ]` to `- [x]` only when every line under **Done when** is true and the full suite is green. Fill in **Evidence** (passing test names and the date). Never check off a half-done task.
4. If blocked, leave it unchecked and add `**BLOCKED:** <reason>` under it. Tell the user.
5. Never delete, renumber or reorder tasks. An unneeded task is marked `[withdrawn]` with a reason. New work gets the next number at the bottom.
6. After checking off, update the Coverage table and report which requirement IDs are now covered by passing tests (D-4).
7. **No task here may touch a real mailbox** unless it says so and the user has given a go-ahead in this conversation (S-3).

---

- [ ] **GML-T0 — Gate: open items answered and spec approved**
  - Reqs: P-3
  - Done when (each answer is written into `requirements.md` and `CHANGELOG.md`):
    - [ ] Spec reviewed and approved by the user
    - [ ] #1 Exact create-draft tool name, argument schema and transport of the chosen Gmail MCP server
    - [ ] #2 How config names the server without a secret
    - [ ] #3 Timeout value and whether it is configurable
    - [ ] #4 Does the server return a stable draft id?
    - [ ] MCP Python SDK version chosen and pinned (decided in Q1; the version needs the user's approval)
  - Evidence: _pending_

- [ ] **GML-T1 — Interface and types**
  - Reqs: FUP-3, FUP-10
  - Needs: GML-T0
  - Do: `DraftRequest(to, subject, body)`, `DraftResult(draft_id)`, `ConnectorError(message)`, and a `DraftCreator` protocol with exactly one method, `create_draft`.
  - Done when: no public name suggests sending, replying or forwarding; there is no generic "call any tool" function.
  - Tests: `test_FUP_3_public_surface_exposes_only_create_draft`
  - Evidence: _pending_

- [ ] **GML-T2 — Fake connector for tests**
  - Reqs: FUP-3, FUP-10
  - Needs: GML-T1
  - Do: `FakeDraftCreator` that records every call, returns a predictable draft id, and can be told to raise `ConnectorError`.
  - Done when: `followup` tests can use it with no network.
  - Tests: `test_FUP_3_fake_connector_records_only_create_draft`, `test_FUP_10_connector_error_is_surfaced`
  - Evidence: _pending_

- [ ] **GML-T3 — Allow-list wrapper and MCP client**
  - Reqs: FUP-3, FUP-10, NFR-5
  - Needs: GML-T1, CFG-T3
  - Do: `McpDraftCreator` using the MCP Python SDK; the wrapper holds one permitted tool name from config and raises if any other name is requested; the server's error text is surfaced unchanged as `ConnectorError`; a finite timeout; no automatic retry.
  - Done when: a test with a stub session proves a non-create-draft tool name is rejected before any call; a failing stub session raises `ConnectorError`; no code path names a send, reply or forward operation.
  - Tests: `test_FUP_3_wrapper_rejects_any_tool_other_than_create_draft`, `test_FUP_10_connector_error_is_surfaced`
  - Evidence: _pending_

- [ ] **GML-T4 — Static audits**
  - Reqs: FUP-3, NFR-5
  - Needs: GML-T3
  - Do: tests that scan `src/` for any send, reply or forward path; check that network libraries and the MCP SDK are imported only in `gmail`; scan `src/` and `tests/` for key-like strings and real-looking email addresses.
  - Done when: all pass now, and each fails when a violation is added (prove once with a temporary file, then remove it).
  - Tests: `test_FUP_3_source_audit_has_no_send_reply_forward_path`, `test_NFR_5_no_network_outside_gmail`, `test_NFR_5_no_secrets_in_repo`
  - Evidence: _pending_

- [ ] **GML-T5 — Verify the real server's tool schema (needs user go-ahead)**
  - Reqs: FUP-3
  - Needs: GML-T3
  - Do: **only after the user says go**, connect to the configured server and **list its tools only**. Create no draft and call nothing else. Compare the create-draft tool's schema with what `GML-T3` sends and record the real name and arguments in `design.md`.
  - Done when: the schema matches, or the spec and code are corrected first; the user was told what was contacted.
  - Tests: none (manual check, recorded in `design.md`)
  - Evidence: _pending_

## Coverage

| Requirement | Tasks |
|---|---|
| FUP-3 | GML-T1, T2, T3, T4, T5 |
| FUP-10 | GML-T2, T3 |
| NFR-5 | GML-T3, T4 |
