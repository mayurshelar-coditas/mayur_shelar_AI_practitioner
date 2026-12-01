# `gmail` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | FUP-3, FUP-10, NFR-5 ([requirements.md](../../../requirements.md) §9, §10) |

## How to read this file

- **ID** `TC-GML-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** U unit · S static audit · M manual (needs the user's go-ahead).
- **Status:** `READY` can be implemented once `GML-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer.
- **No test in this file contacts a real server or mailbox.** The MCP session is replaced by a **stub session** that records every call and can be told to return a result, raise, or never answer. The only exception is the manual case TC-GML-26, which needs the user's explicit go-ahead in the conversation.
- The create-draft tool name is **`create_draft` as a placeholder** until OI 1 is answered from the real server's tool list. Tests read the name from configuration and never hard-code it.
- All addresses are reserved test addresses (`@example.com`).

## A. The fake connector — FUP-3

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-GML-01 | FUP-3 | a `FakeDraftCreator` | `create_draft` with to `priya.nair@example.com`, subject `S`, body `B` | returns a `DraftResult` with id `fake-draft-1`; the recorded call list has exactly 1 entry equal to (`priya.nair@example.com`, `S`, `B`) | `test_FUP_3_fake_connector_records_only_create_draft` | U | READY |
| TC-GML-02 | FUP-3 | the same fake | a second call | id `fake-draft-2`; the call list has 2 entries in call order | `test_FUP_3_fake_connector_records_only_create_draft` | U | READY |
| TC-GML-03 | FUP-3 | a fresh fake | before any call | the call list is empty (this is how tests prove a dry run made no call) | `test_FUP_3_fake_connector_records_only_create_draft` | U | READY |
| TC-GML-04 | FUP-10 | a fake told to fail with the message `quota exceeded` | `create_draft` | raises `ConnectorError` whose text is exactly `quota exceeded`; the call list still records the attempt | `test_FUP_10_connector_error_is_surfaced` | U | READY |
| TC-GML-05 | FUP-10 | the same fake, then told to succeed | `create_draft` | succeeds with the next id (a failure leaves no hidden state) | `test_FUP_10_connector_error_is_surfaced` | U | READY |

## B. The public surface — FUP-3

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-GML-06 | FUP-3 | the names exported by the `gmail` package | a subset of `DraftRequest`, `DraftResult`, `ConnectorError`, `DraftCreator`, `McpDraftCreator`, `FakeDraftCreator` | `test_FUP_3_public_surface_exposes_only_create_draft` | U | READY |
| TC-GML-07 | FUP-3 | the `DraftCreator` protocol | has exactly one method, `create_draft` | `test_FUP_3_public_surface_exposes_only_create_draft` | U | READY |
| TC-GML-08 | FUP-3 | every public class and function | no attribute or method name matches `send`, `reply`, `forward`, `call_tool`, `invoke` or `execute` (case-insensitive) | `test_FUP_3_public_surface_exposes_only_create_draft` | U | READY |
| TC-GML-09 | FUP-3 | `DraftRequest` | has the fields `to`, `subject`, `body` and nothing else: no `cc`, `bcc`, `attachments`; `to` is a single string | `test_FUP_3_public_surface_exposes_only_create_draft` | U | READY |

## C. The allow-list wrapper — FUP-3

The wrapper is built with one permitted tool name taken from configuration. The stub session counts calls.

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-GML-10 | FUP-3 | permitted name `create_draft` | the wrapper is asked to call `send_email` | raises `ForbiddenToolError` **before** the stub is touched (stub call count 0) | `test_FUP_3_wrapper_rejects_any_tool_other_than_create_draft` | U | READY |
| TC-GML-11 | FUP-3 | the same | each of `send_draft`, `reply`, `forward`, `delete_draft`, `list_drafts`, `gmail_send_message` | each raises `ForbiddenToolError`; stub call count stays 0 | `test_FUP_3_wrapper_rejects_any_tool_other_than_create_draft` | U | READY |
| TC-GML-12 | FUP-3 | the same | `Create_Draft`, ` create_draft`, `create_draft ` , `create-draft`, `` (empty) | each raises `ForbiddenToolError`: the match is exact | `test_FUP_3_wrapper_rejects_any_tool_other_than_create_draft` | U | READY |
| TC-GML-13 | FUP-3 | the same | a call to `create_draft` with (to, subject, body) | the stub receives exactly 1 call: that tool name and those three arguments, nothing more | `test_FUP_3_wrapper_rejects_any_tool_other_than_create_draft` | U | READY |
| TC-GML-14 | FUP-3 | no permitted tool name configured | construct `McpDraftCreator` | raises `ConfigError`: there is **no default** tool name | `test_FUP_3_wrapper_rejects_any_tool_other_than_create_draft` | U | READY |
| TC-GML-15 | FUP-3 | a permitted name of `send_email` set by mistake in the config | construct | proposed: raises `ConfigError` saying the configured tool is not a create-draft operation, because the allow-list must never be configured to a send | `test_FUP_3_wrapper_rejects_any_tool_other_than_create_draft` | U | BLOCKED(OI 1) |

## D. Errors, timeout, no retry — FUP-10

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-GML-16 | FUP-10 | a stub session that raises an exception with the message `invalid_grant` | `create_draft` | raises `ConnectorError` whose text contains `invalid_grant` | `test_FUP_10_connector_error_is_surfaced` | U | READY |
| TC-GML-17 | FUP-10 | a stub that returns a result flagged as an error with the text `Forbidden` | `create_draft` | raises `ConnectorError` with that text | `test_FUP_10_connector_error_is_surfaced` | U | READY |
| TC-GML-18 | FUP-10 | a stub that never answers; timeout set to 0.2 s | `create_draft` | raises `ConnectorError` saying it timed out after 0.2 s, in under 1 s of real time | `test_FUP_10_connector_error_is_surfaced` | U | BLOCKED(OI 3) |
| TC-GML-19 | FUP-10 | a stub that fails on its first call and would succeed on a second | `create_draft` | the error is raised and the stub call count is exactly 1: **no automatic retry** | `test_FUP_10_connector_error_is_surfaced` | U | READY |
| TC-GML-20 | FUP-10 | a stub result with no draft id | `create_draft` | raises `ConnectorError` saying the response had no draft id | `test_FUP_10_connector_error_is_surfaced` | U | BLOCKED(OI 4) |

## E. Static audits — FUP-3, NFR-5

Each audit is a function that takes a source tree and returns violations. It is tested on **synthetic** trees first (to prove it can fail), then on the real `src/` (which must be clean). The send audit reads the syntax tree and ignores comments and docstrings.

| ID | Req | Given (synthetic file in `src/`) | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-GML-21 | FUP-3 | a function named `send_email`, a call `.send(`, a string literal `"gmail_send"`, a name `reply_all`, a string `"forward"` | each is one violation with file and line | `test_FUP_3_source_audit_has_no_send_reply_forward_path` | S | READY |
| TC-GML-22 | FUP-3 | the word "send" only inside a comment and inside a docstring | no violation | `test_FUP_3_source_audit_has_no_send_reply_forward_path` | S | READY |
| TC-GML-23 | FUP-3 | the real `src/` | no violations | `test_FUP_3_source_audit_has_no_send_reply_forward_path` | S | READY |
| TC-GML-24 | NFR-5 | a synthetic module outside `gmail` that imports `socket`, `http.client`, `urllib.request`, `ssl`, `requests`, `httpx` or `mcp` | one violation per import; the same imports inside `gmail` are allowed; the real `src/` is clean | `test_NFR_5_no_network_outside_gmail` | S | READY |
| TC-GML-25 | NFR-5 | synthetic files containing: a string starting `sk-` followed by 20 letters, `AKIA` plus 16 capitals, `ghp_` plus 36 characters, `xoxb-` tokens, `-----BEGIN PRIVATE KEY-----`, `password = "hunter2"`, and a real-looking address `person@gmail.com` | each is flagged. Not flagged: `@example.com`, `@example.org`, `@example.net`, addresses ending `.invalid`. The real `src/` and `tests/` are clean | `test_NFR_5_no_secrets_in_repo` | S | READY |

## F. Logging and the real server — S-5, FUP-3

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-GML-26 | FUP-3 | **only after the user says go**: the configured real server | connect and **list its tools only**. Create no draft. Record the real create-draft tool name and its argument names in `design.md`; compare with what `McpDraftCreator` sends; if they differ, fix the spec first. Tell the user what was contacted | manual, recorded in `design.md` | M | BLOCKED(OI 1) |
| TC-GML-27 | NFR-5 | a successful fake call and a failing fake call, with logging captured | the captured log contains neither the recipient address nor any part of the body | `test_S_5_no_body_or_address_in_logs` | U | READY |
| TC-GML-28 | NFR-5 | the server start command given in configuration | it is never written to a log line or an error message | `test_S_5_no_body_or_address_in_logs` | U | BLOCKED(OI 2) |

## Coverage

| Requirement | Cases |
|---|---|
| FUP-3 | TC-GML-01 to 03, 06 to 15, 21 to 23, 26 |
| FUP-10 | TC-GML-04, 05, 16 to 20 |
| NFR-5 | TC-GML-24, 25, 27, 28 |
