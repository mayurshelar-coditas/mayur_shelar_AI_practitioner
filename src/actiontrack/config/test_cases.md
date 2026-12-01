# `config` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | FUP-4, OWN-2, Q3, NFR-2, NFR-5, A3 ([requirements.md](../../../requirements.md) §6, §9, §10, §11) |

## How to read this file

- **ID** `TC-CFG-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** U unit · I integration · S static audit.
- **Status:** `READY` can be implemented once `CFG-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer.
- **File syntax is not fixed yet** (OI 1: TOML proposed). Inputs below give the logical content as `roster: Name → address`. When OI 1 is answered, each input is written once in the chosen syntax. The expected results do not change.
- All addresses are reserved test addresses (`@example.com`). No real address appears anywhere (NFR-5).

Standard roster used below, **R-FAKE**:

| Name | Address |
|---|---|
| Priya Nair | `priya.nair@example.com` |
| Priya Shah | `priya.shah@example.com` |
| Sam Okafor | `sam.okafor@example.com` |

## A. Loading and lookups — A3, FUP-4, OWN-2

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-CFG-01 | A3 | a file with R-FAKE | load, `email_for("Priya Nair")` | `priya.nair@example.com` | `test_A3_roster_loads` | I | READY |
| TC-CFG-02 | A3 | R-FAKE | `email_for("priya nair")` and `email_for("PRIYA NAIR")` | the same address (case-insensitive) | `test_A3_roster_loads` | U | READY |
| TC-CFG-03 | FUP-4 | R-FAKE | `email_for("Karan Joshi")` | not found (`None`); no guessed address such as `karan.joshi@…` | `test_FUP_4_missing_email_returns_not_found` | U | READY |
| TC-CFG-04 | FUP-4 | R-FAKE | `email_for("Priya")` (first name only) | not found. Resolving first names belongs to `owners`, never to `config` | `test_FUP_4_missing_email_returns_not_found` | U | READY |
| TC-CFG-05 | OWN-2 | R-FAKE | `names()` | `["Priya Nair", "Priya Shah", "Sam Okafor"]`, sorted, identical on every call | `test_A3_roster_loads` | U | READY |
| TC-CFG-06 | FUP-4 | R-FAKE | `email_for("")` and `email_for("   ")` | not found | `test_FUP_4_missing_email_returns_not_found` | U | READY |
| TC-CFG-07 | OWN-2 | roster entry `Zed Config` with no email | `names()`, `email_for("Zed Config")` | `names()` includes `Zed Config`; `email_for` is not found | `test_A3_roster_loads` | U | READY |

## B. Defaults and the store path — NFR-2

| ID | Req | Given | When | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-CFG-08 | NFR-2 | no config file | load | no error; settings use defaults; `store_path` equals the documented default | `test_config_missing_file_ok_for_non_followup_commands` | U | READY |
| TC-CFG-09 | NFR-2 | a config that sets `store_path` to `<tmp>/custom.db` | load | `store_path` is that path | `test_NFR_2_store_path_default_and_override` | U | READY |
| TC-CFG-10 | NFR-2 | no config file | `require_roster()` and `require_gmail_settings()` | each raises `ConfigError` saying which setting is missing and which file to create | `test_config_missing_file_ok_for_non_followup_commands` | U | READY |
| TC-CFG-11 | NFR-2 | no config file | `list`, `done`, `ingest` run through the CLI | none fails because of the missing file | `test_config_missing_file_ok_for_non_followup_commands` | I | READY |

## C. Validation — NFR-5, Q3, NFR-4

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CFG-12 | NFR-4 | roster has `Priya Nair` and `priya nair` | `ConfigError`; message names the file, the key `priya nair` and says to remove one entry | `test_config_duplicate_roster_name_rejected` | U | READY |
| TC-CFG-13 | Q3 | alias `Priya → Priya Nair`, roster R-FAKE | loads; `aliases["Priya"] == "Priya Nair"` | `test_Q3_alias_loads_and_validates_target_is_in_roster` | U | READY |
| TC-CFG-14 | Q3 | alias `Priya → Priya Nair`, roster without Priya Nair | `ConfigError` names the alias key and the missing target | `test_Q3_alias_loads_and_validates_target_is_in_roster` | U | READY |
| TC-CFG-15 | NFR-4 | email `no-at-sign` | `ConfigError` names the person and the bad value | `test_config_error_names_file_and_key` | U | READY |
| TC-CFG-16 | NFR-4 | emails `@example.com`, `x@`, `x@y` | each rejected (rule: exactly one `@`, non-empty local part, domain contains a `.`) | `test_config_error_names_file_and_key` | U | READY |
| TC-CFG-17 | NFR-4 | emails `a.b@example.com`, `a+tag@example.org` | accepted | `test_A3_roster_loads` | U | READY |
| TC-CFG-18 | NFR-5 | any key named `password`, `token`, `api_key`, `secret`, `client_secret` (each tried at top level and inside the Gmail section) | `ConfigError`: names the key and says Gmail authentication belongs to the connector | `test_NFR_5_credential_looking_key_rejected` | U | READY |
| TC-CFG-19 | NFR-5 | a value that looks like a credential, e.g. a string starting `sk-` or `ghp_`, in any key | `ConfigError` | `test_NFR_5_credential_looking_key_rejected` | U | READY |
| TC-CFG-20 | NFR-4 | any invalid file above | the error text contains the file path, the key and a fix hint; exit code mapping is `cli`'s job | `test_config_error_names_file_and_key` | U | READY |
| TC-CFG-21 | NFR-4 | a file that is not valid in the chosen syntax | `ConfigError` with the line number when the parser gives one; never a raw traceback | `test_config_error_names_file_and_key` | U | READY |

## D. Gmail settings — NFR-5, FUP-3

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CFG-22 | FUP-3 | Gmail section with the server start command and the create-draft tool name | `require_gmail_settings()` returns both | `test_A3_roster_loads` | U | BLOCKED(OI 5) |
| TC-CFG-23 | FUP-3 | Gmail section without the create-draft tool name | `ConfigError`; there is **no default** tool name | `test_config_error_names_file_and_key` | U | BLOCKED(OI 5) |

## E. Immutability and example file — NFR-5

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CFG-24 | A3 | a loaded settings object | assigning to any attribute raises `FrozenInstanceError`; the roster mapping cannot be mutated | `test_A3_roster_loads` | U | READY |
| TC-CFG-25 | NFR-5 | the committed `actiontrack.example.*` | loads without error through the normal loader | `test_NFR_5_example_config_has_only_reserved_addresses` | I | READY |
| TC-CFG-26 | NFR-5 | the same file | every address ends in `@example.com`, `@example.org`, `@example.net` or `.invalid`; no credential-looking key | `test_NFR_5_example_config_has_only_reserved_addresses` | S | READY |
| TC-CFG-27 | NFR-5 | `.gitignore` | lists the real config filename and the store filename | `test_NFR_5_example_config_has_only_reserved_addresses` | S | READY |

## F. Added while implementing (T-11): strict shape of the file — NFR-4

Added 2026-12-01. The spec says "validate fully before use; no partial loading", so a misspelled key must be an error, not silently ignored.

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-CFG-28 | NFR-4 | a top-level key that is not `store_path`, `roster`, `aliases` or `gmail` (for example `store-path`) | `ConfigError` naming the file and the key, listing the allowed keys | `test_config_error_names_file_and_key` | U | READY |
| TC-CFG-29 | NFR-4 | `store_path` that is not a string; a roster value that is not a string; `roster` that is not a table | `ConfigError` naming the key and the expected type | `test_config_error_names_file_and_key` | U | READY |
| TC-CFG-30 | NFR-5 | a roster person named `Token` | loads; only top-level and `[gmail]` keys are checked for credential-looking names | `test_NFR_5_roster_name_that_looks_like_a_credential_key_is_allowed` | U | READY |

## Coverage

| Requirement | Cases |
|---|---|
| A3 | TC-CFG-01, 02, 05, 17, 24 |
| FUP-4 | TC-CFG-03, 04, 06 |
| OWN-2 | TC-CFG-05, 07 |
| Q3 | TC-CFG-13, 14 |
| NFR-2 | TC-CFG-08 to 11 |
| NFR-4 | TC-CFG-12, 15, 16, 20, 21, 28, 29 |
| NFR-5 | TC-CFG-18, 19, 25 to 27, 30 |
| FUP-3 (settings) | TC-CFG-22, 23 |
