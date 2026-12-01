# `gmail` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | FUP-3, FUP-10, NFR-5 |
| **Depends on** | `config` (server settings) |
| **Source of truth** | [requirements.md](../../../requirements.md) §9 FUP-3, §10 NFR-5 |

## 1. Purpose

The only code that talks to the network. A thin MCP client for the configured Gmail MCP server that can do **one** thing: create a draft.

## 2. Scope

**In:** the create-draft call, the allow-list guard, error surfacing, a fake connector for tests.
**Out:** composing the draft (`followup`), deciding whether to create it (`followup`), Gmail authentication (owned by the connector, NFR-5).

## 3. Contract (proposed)

- `DraftCreator` protocol with one method: `create_draft(request) → DraftResult`, where the request holds `to`, `subject`, `body` and the result holds the draft id.
- `ConnectorError` carries the connector's own message unchanged.
- `McpDraftCreator` (real, uses the MCP Python SDK) and `FakeDraftCreator` (records calls, used in tests).
- There is **no** generic "call any tool" method on the public surface.

## 4. Rules

- **FUP-3** Drafts are created through the connector's create-draft operation. **No code path may call a send operation.** The connector call is wrapped so only create-draft is allowed. A test asserts this.
  - Enforce by **allow-list**: the wrapper holds one permitted tool name (from config) and raises if any other name is requested. Do not rely on a deny-list of "send"-like names.
- **FUP-10** If the call fails, raise `ConnectorError` with the connector's error. The caller must not record a draft.
- **NFR-5** No credentials, tokens or real email addresses in the repo. Authentication belongs to the connector. Network access happens only in `followup`, only to the configured MCP server.
- **No automatic retry.** A failed call is reported. Re-running is the user's decision, and `followup`'s idempotency record (FUP-7) covers duplicates. (Practice from the 2026-09-21 incident.)
- Every call has a finite timeout so the CLI never hangs.

## 5. Tests required

`test_FUP_3_wrapper_rejects_any_tool_other_than_create_draft`, `test_FUP_3_public_surface_exposes_only_create_draft` (inspect the module's public names), `test_FUP_3_source_audit_has_no_send_reply_forward_path` (static scan of `src/` that runs in CI), `test_FUP_3_fake_connector_records_only_create_draft`, `test_FUP_10_connector_error_is_surfaced`, `test_NFR_5_no_network_outside_gmail` (static check that `socket`, `http`, `urllib` and the MCP SDK are imported only here), `test_NFR_5_no_secrets_in_repo` (scan for key-like strings and real-looking addresses in `src/` and `tests/`).

## 6. Module practices

- **Before any real call**, confirm that it is a create-draft call (CLAUDE.md working rules). Never call send, reply or forward.
- Never run against a live mailbox in development without the user's go-ahead. Tests use the fake only.
- The MCP SDK is the only network dependency. Pin its version and run the dependency audit before each release.
- Test addresses use reserved names (`@example.com`, `.invalid`). No real address anywhere.
- Do not log message bodies or recipient addresses.

## 7. Open items

1. **The exact create-draft tool name and argument schema** of the chosen Gmail MCP server, and the transport (stdio or HTTP). These must be read from the real server's tool listing before implementing; do not assume them.
2. How the config names the server (command or URL) without storing any secret (see `config`).
3. The timeout value and whether it is configurable.
4. Does the server return a stable draft id we can store (FUP-7)? If not, FUP-7 needs a different record.
