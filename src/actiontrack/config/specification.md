# `config` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | FUP-4, OWN-2 (roster), Q3 (alias file), NFR-2 (store path), NFR-5, A3 |
| **Depends on** | none |
| **Source of truth** | [requirements.md](../../../requirements.md) §6, §9, §10, §11 |

## 1. Purpose

Load the user-maintained configuration: who is who, how to reach them, how to settle ambiguous names, and where things live.

## 2. Scope

**In:** locating and parsing the config file, validating it, handing typed settings to other modules, a committed example file.
**Out:** using the settings (other modules), storing secrets (never).

## 3. Contents (proposed)

| Setting | Used by | Req |
|---|---|---|
| Roster: `name → email` | `followup` (recipient), `owners` (names for the roster) | FUP-4, OWN-2 |
| Aliases: ambiguous phrase → full name | `owners` | Q3 |
| Store path | `store` | NFR-2 |
| Gmail MCP server: how to start or reach it, and the create-draft tool name | `gmail` | FUP-3, NFR-5 |

## 4. Rules

- **A3** A roster email map lives in a config file the user maintains. Format: YAML or TOML (see open item 1).
- **FUP-4** An owner with no email is never given a guessed address. `config` returns "not found"; `followup` fails with exit 1 and a message that says how to add the address.
- **Q3** The alias map is the only way to resolve an ambiguous owner. It is an explicit user decision and never guesses.
- **NFR-2** The store path is configurable and has a documented default.
- **NFR-5** The config holds **no secrets**. Gmail authentication belongs to the connector. If the file contains a key that looks like a credential, fail with a message instead of silently accepting it.
- Validation errors name the file, the key and the fix (NFR-4), and exit 1.
- A missing config file is **not** an error for commands that do not need it (`list`, `done`, `ingest` with defaults). `followup` needs the roster and the server settings and reports what is missing.
- Roster names must be unique after case-folding. Duplicates are a validation error (never silently pick one).
- The repository ships `actiontrack.example.toml` (or `.yaml`) containing only fake people and reserved addresses (`@example.com`). The real file is git-ignored.

## 5. Tests required

`test_FUP_4_missing_email_returns_not_found`, `test_A3_roster_loads`, `test_Q3_alias_loads_and_validates_target_is_in_roster`, `test_NFR_2_store_path_default_and_override`, `test_NFR_5_credential_looking_key_rejected`, `test_config_duplicate_roster_name_rejected`, `test_config_missing_file_ok_for_non_followup_commands`, `test_config_error_names_file_and_key`, `test_NFR_5_example_config_has_only_reserved_addresses`.

## 6. Module practices

- Parse once at start-up into immutable typed objects. Other modules never read the file.
- Validate fully before use; no partial loading.
- Never print email addresses in logs or error text beyond what the user needs to fix the file.
- Tests build config objects directly or from temp files. They never read the user's real config.

## 7. Open items

1. **Format.** TOML is read by the standard library (`tomllib`, no new dependency). YAML needs a library (`PyYAML`) or a hand-written subset parser. Proposed: **TOML**. Needs approval (dependency rule) and a note in requirements A3.
2. **Where the file lives and how it is chosen** (flag, env var, default location). See `cli` open item 2.
3. **Alias file shape and scope** (see `owners` open item 3). Is it in the same file or a separate one? Q3 says "a config alias file".
4. Should the roster include people **without** an email (names only, for resolution), or only those with one? Proposed: a person may be listed without an email.
5. Where the Gmail server settings live and which keys are allowed (see `gmail` open item 2).
