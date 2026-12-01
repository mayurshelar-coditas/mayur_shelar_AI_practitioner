"""Typed, immutable settings and their validation (A3, Q3, NFR-2, NFR-4, NFR-5).

Pure: nothing here reads a file. ``loader`` reads the file and calls ``parse_config``.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from actiontrack.config.errors import (
    ConfigError,
    DuplicateNameError,
    InvalidValueError,
    MissingSettingError,
)

DEFAULT_STORE_PATH = Path("actiontrack.db")  # documented default (D-CFG-6, NFR-2)
EXAMPLE_FILE_HINT = "create actiontrack.toml (see actiontrack.example.toml)"
_ALLOWED_KEYS = ("aliases", "gmail", "roster", "store_path")
_CREDENTIAL_KEYS = frozenset({"password", "token", "api_key", "secret", "client_secret"})
_CREDENTIAL_PREFIXES = ("sk-", "ghp_")


def fold(name: str) -> str:
    """Normalise a person name for comparison: collapse spaces and case-fold (OWN-2)."""
    return " ".join(name.split()).casefold()


@dataclass(frozen=True)
class Settings:
    """Everything the user configures. Built once at start-up; other modules never read the file.

    ``roster`` maps a canonical name to an email, or to ``None`` for a person without one
    (D-CFG-4). ``aliases`` maps an ambiguous phrase to a full name (Q3, D-CFG-3).
    ``gmail`` is the raw ``[gmail]`` section, or ``None`` when absent (D-CFG-5).
    """

    store_path: Path
    roster: Mapping[str, str | None]
    aliases: Mapping[str, str]
    gmail: Mapping[str, str] | None
    source: str

    def email_for(self, name: str) -> str | None:
        """Return the email for ``name`` (case-insensitive), or ``None``. Never guesses (FUP-4)."""
        wanted = fold(name)
        if not wanted:
            return None
        for known, email in self.roster.items():
            if fold(known) == wanted:
                return email
        return None

    def names(self) -> list[str]:
        """Return the roster names, sorted and identical on every call (OWN-2)."""
        return sorted(self.roster, key=lambda name: (fold(name), name))

    def require_roster(self) -> Mapping[str, str | None]:
        """Return the roster, or raise if there is none (needed by ``followup``, FUP-4)."""
        if not self.roster:
            raise MissingSettingError(
                self.source, "roster", "no [roster] table with names and emails", EXAMPLE_FILE_HINT
            )
        return self.roster

    def require_gmail_settings(self) -> Mapping[str, str]:
        """Return the ``[gmail]`` section, or raise if it is absent (FUP-3, D-CFG-5)."""
        if self.gmail is None:
            raise MissingSettingError(
                self.source, "gmail", "no [gmail] section for the Gmail MCP server",
                EXAMPLE_FILE_HINT,
            )
        return self.gmail


def default_settings() -> Settings:
    """Return the settings used when there is no config file (NFR-2)."""
    return Settings(
        store_path=DEFAULT_STORE_PATH,
        roster=MappingProxyType({}),
        aliases=MappingProxyType({}),
        gmail=None,
        source="(no config file)",
    )


def _is_credential_value(value: object) -> bool:
    return isinstance(value, str) and value.startswith(_CREDENTIAL_PREFIXES)


def _reject_credentials(value: object, path: str, source: str, *, check_keys: bool) -> None:
    """Fail on credential-looking keys (only where ``check_keys``) and values anywhere (NFR-5)."""
    hint = "Gmail authentication belongs to the connector; remove it from the file"
    if isinstance(value, Mapping):
        for key, inner in value.items():
            inner_path = f"{path}.{key}" if path else str(key)
            if check_keys and str(key).casefold() in _CREDENTIAL_KEYS:
                raise InvalidValueError(source, inner_path, "looks like a credential", hint)
            # Below the top level only the [gmail] section is checked for credential keys.
            nested_keys = check_keys if path else str(key) == "gmail"
            _reject_credentials(inner, inner_path, source, check_keys=nested_keys)
    elif _is_credential_value(value):
        raise InvalidValueError(source, path or "(value)", "value looks like a credential", hint)


def _valid_email(email: str) -> bool:
    """Plausible shape only: one ``@``, a local part, and a dot inside the domain (NFR-4)."""
    if email.count("@") != 1 or any(char.isspace() for char in email):
        return False
    local, domain = email.split("@")
    return bool(local) and "." in domain and not domain.startswith(".") and not domain.endswith(".")


def _expect_table(raw: object, key: str, source: str) -> Mapping[str, object]:
    if not isinstance(raw, Mapping):
        raise InvalidValueError(source, key, "must be a table", f"write it as [{key}]")
    return raw


def _parse_roster(raw: object, source: str) -> dict[str, str | None]:
    table = _expect_table(raw, "roster", source)
    roster: dict[str, str | None] = {}
    seen: dict[str, str] = {}
    for name, email in table.items():
        if not isinstance(email, str):
            raise InvalidValueError(
                source, name, "email must be a string", 'use "" for a person without an email'
            )
        if fold(name) in seen:
            raise DuplicateNameError(
                source, name, f"duplicate of {seen[fold(name)]!r} after case-folding",
                "remove one entry",
            )
        if email and not _valid_email(email):
            raise InvalidValueError(
                source, name, f"{email!r} is not a plausible email address",
                "write it as name@example.com",
            )
        seen[fold(name)] = name
        roster[name] = email or None
    return roster


def _parse_aliases(raw: object, roster: Mapping[str, str | None], source: str) -> dict[str, str]:
    table = _expect_table(raw, "aliases", source)
    known = {fold(name) for name in roster}
    aliases: dict[str, str] = {}
    for phrase, target in table.items():
        if not isinstance(target, str):
            raise InvalidValueError(
                source, phrase, "alias target must be a string", "use a full name"
            )
        if fold(target) not in known:
            raise InvalidValueError(
                source, phrase, f"alias target {target!r} is not in the roster",
                "add the person to [roster] or fix the name",
            )
        aliases[phrase] = target
    return aliases


def _parse_gmail(raw: object, source: str) -> Mapping[str, str]:
    table = _expect_table(raw, "gmail", source)
    section: dict[str, str] = {}
    for key, value in table.items():
        if not isinstance(value, str):
            raise InvalidValueError(source, f"gmail.{key}", "must be a string", "quote the value")
        section[key] = value
    return MappingProxyType(section)


def parse_config(raw: Mapping[str, object], source: str) -> Settings:
    """Validate parsed TOML and return immutable settings (A3, Q3, NFR-4, NFR-5).

    Validation is complete before anything is returned: no partial loading.
    """
    _reject_credentials(raw, "", source, check_keys=True)
    for key in raw:
        if key not in _ALLOWED_KEYS:
            raise InvalidValueError(
                source, key, "unknown key", f"allowed keys: {', '.join(_ALLOWED_KEYS)}"
            )
    store_path = DEFAULT_STORE_PATH
    if "store_path" in raw:
        value = raw["store_path"]
        if not isinstance(value, str):
            raise InvalidValueError(source, "store_path", "must be a string", "write a file path")
        store_path = Path(value)
    roster = _parse_roster(raw["roster"], source) if "roster" in raw else {}
    aliases = _parse_aliases(raw["aliases"], roster, source) if "aliases" in raw else {}
    gmail = _parse_gmail(raw["gmail"], source) if "gmail" in raw else None
    return Settings(
        store_path=store_path,
        roster=MappingProxyType(roster),
        aliases=MappingProxyType(aliases),
        gmail=gmail,
        source=source,
    )


__all__ = ["ConfigError", "Settings", "default_settings", "fold", "parse_config"]
