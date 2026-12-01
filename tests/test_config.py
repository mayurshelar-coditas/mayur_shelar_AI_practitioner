"""config module: A3, FUP-4, OWN-2 (roster), Q3, NFR-2, NFR-4, NFR-5.

Cases come from src/actiontrack/config/test_cases.md. TC-CFG-22 and TC-CFG-23 stay blocked
(D-CFG-5: the Gmail keys are defined by the gmail module).
"""

from __future__ import annotations

import dataclasses
import tomllib
from collections.abc import Mapping
from pathlib import Path

import pytest

from actiontrack.config import ConfigError, Settings, load_config, parse_config
from conftest import REPO_ROOT

R_FAKE: dict[str, object] = {
    "roster": {
        "Priya Nair": "priya.nair@example.com",
        "Priya Shah": "priya.shah@example.com",
        "Sam Okafor": "sam.okafor@example.com",
    }
}


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


def write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "actiontrack.toml"
    path.write_text(text, encoding="utf-8")
    return path


def settings(raw: Mapping[str, object]) -> Settings:
    return parse_config(raw, "test.toml")


# --- A. loading and lookups ---------------------------------------------------------------

def test_A3_roster_loads_from_a_toml_file(tmp_path: Path) -> None:  # TC-CFG-01
    path = write(tmp_path, '[roster]\n"Priya Nair" = "priya.nair@example.com"\n')
    assert load_config(path).email_for("Priya Nair") == "priya.nair@example.com"


def test_A3_roster_loads_is_case_insensitive() -> None:  # TC-CFG-02
    found = settings(R_FAKE)
    assert found.email_for("priya nair") == found.email_for("PRIYA NAIR") == "priya.nair@example.com"


def test_A3_roster_names_are_sorted_and_stable() -> None:  # TC-CFG-05
    found = settings({"roster": {"Sam Okafor": "", "Priya Shah": "", "Priya Nair": ""}})
    assert found.names() == ["Priya Nair", "Priya Shah", "Sam Okafor"]
    assert found.names() == found.names()


def test_A3_roster_loads_person_without_email() -> None:  # TC-CFG-07
    found = settings({"roster": {"Zed Config": ""}})
    assert "Zed Config" in found.names()
    assert found.email_for("Zed Config") is None


@pytest.mark.parametrize("address", ["a.b@example.com", "a+tag@example.org"],
                         ids=["TC-CFG-17:dots", "TC-CFG-17:plus"])
def test_A3_roster_loads_plausible_addresses(address: str) -> None:
    assert settings({"roster": {"Ann Lee": address}}).email_for("Ann Lee") == address


def test_A3_settings_are_immutable() -> None:  # TC-CFG-24
    found = settings(R_FAKE)
    with pytest.raises(dataclasses.FrozenInstanceError):
        found.store_path = Path("x")  # type: ignore[misc]
    with pytest.raises(TypeError):
        found.roster["New Person"] = "x@example.com"  # type: ignore[index]


@pytest.mark.parametrize(
    "name",
    [case("TC-CFG-03", "Karan Joshi"), case("TC-CFG-04", "Priya"), case("TC-CFG-06", ""),
     case("TC-CFG-06", "   ")],
)
def test_FUP_4_missing_email_returns_not_found(name: str) -> None:
    assert settings(R_FAKE).email_for(name) is None


# --- B. defaults and the store path -------------------------------------------------------

def test_config_missing_file_ok_for_non_followup_commands(tmp_path: Path) -> None:
    for missing in (None, tmp_path / "nope.toml"):
        found = load_config(missing)  # TC-CFG-08
        assert found.store_path == Path("actiontrack.db")
        with pytest.raises(ConfigError) as roster_error:  # TC-CFG-10
            found.require_roster()
        assert "roster" in str(roster_error.value)
        assert "actiontrack.toml" in str(roster_error.value)
        with pytest.raises(ConfigError) as gmail_error:
            found.require_gmail_settings()
        assert "gmail" in str(gmail_error.value)


def test_NFR_2_store_path_default_and_override(tmp_path: Path) -> None:  # TC-CFG-09
    custom = tmp_path / "custom.db"
    path = write(tmp_path, f'store_path = "{custom}"\n')
    assert load_config(path).store_path == custom
    assert load_config(write(tmp_path, "")).store_path == Path("actiontrack.db")


# --- C. validation -------------------------------------------------------------------------

def test_config_duplicate_roster_name_rejected(tmp_path: Path) -> None:  # TC-CFG-12
    path = write(tmp_path, '[roster]\n"Priya Nair" = "a@example.com"\n"priya nair" = "b@example.com"\n')
    with pytest.raises(ConfigError) as info:
        load_config(path)
    text = str(info.value)
    assert str(path) in text and "priya nair" in text and "remove one" in text


def test_Q3_alias_loads_and_validates_target_is_in_roster() -> None:
    good = settings({**R_FAKE, "aliases": {"Priya": "Priya Nair"}})
    assert good.aliases["Priya"] == "Priya Nair"  # TC-CFG-13
    with pytest.raises(ConfigError) as info:  # TC-CFG-14
        settings({"roster": {"Sam Okafor": ""}, "aliases": {"Priya": "Priya Nair"}})
    assert "Priya" in str(info.value) and "Priya Nair" in str(info.value)


@pytest.mark.parametrize(
    ("raw", "needle"),
    [
        case("TC-CFG-15", {"roster": {"Ann Lee": "no-at-sign"}}, "Ann Lee"),
        case("TC-CFG-16", {"roster": {"Ann Lee": "@example.com"}}, "@example.com"),
        case("TC-CFG-16", {"roster": {"Ann Lee": "x@"}}, "x@"),
        case("TC-CFG-16", {"roster": {"Ann Lee": "x@y"}}, "x@y"),
        case("TC-CFG-28", {"store-path": "x.db"}, "store-path"),
        case("TC-CFG-29", {"store_path": 5}, "store_path"),
        case("TC-CFG-29", {"roster": {"Ann Lee": 5}}, "Ann Lee"),
        case("TC-CFG-29", {"roster": ["Ann Lee"]}, "roster"),
    ],
)
def test_config_error_names_file_and_key(raw: Mapping[str, object], needle: str) -> None:
    with pytest.raises(ConfigError) as info:
        settings(raw)
    text = str(info.value)
    assert "test.toml" in text and needle in text  # TC-CFG-20: file, key and a hint
    assert info.value.hint


def test_config_error_for_invalid_toml_has_a_line_number(tmp_path: Path) -> None:  # TC-CFG-21
    path = write(tmp_path, '[roster]\n"Ann Lee" = \n')
    with pytest.raises(ConfigError) as info:
        load_config(path)
    assert str(path) in str(info.value) and "line 2" in str(info.value)
    assert not isinstance(info.value, tomllib.TOMLDecodeError)


@pytest.mark.parametrize("key", ["password", "token", "api_key", "secret", "client_secret"])
def test_NFR_5_credential_looking_key_rejected(key: str) -> None:  # TC-CFG-18
    for raw in ({key: "x"}, {"gmail": {key: "x"}}):
        with pytest.raises(ConfigError) as info:
            settings(raw)
        assert key in str(info.value) and "connector" in str(info.value)


@pytest.mark.parametrize("value", ["sk-abc123", "ghp_abc123"], ids=["TC-CFG-19:sk", "TC-CFG-19:ghp"])
def test_NFR_5_credential_looking_value_rejected(value: str) -> None:
    with pytest.raises(ConfigError):
        settings({"store_path": value})
    with pytest.raises(ConfigError):
        settings({"gmail": {"server": value}})


# --- E. example file -----------------------------------------------------------------------

EXAMPLE = REPO_ROOT / "actiontrack.example.toml"
RESERVED_SUFFIXES = ("@example.com", "@example.org", "@example.net", ".invalid")


def test_NFR_5_example_config_has_only_reserved_addresses() -> None:
    found = load_config(EXAMPLE)  # TC-CFG-25: loads through the normal loader
    addresses = [email for email in found.roster.values() if email]
    assert addresses and all(email.endswith(RESERVED_SUFFIXES) for email in addresses)  # TC-CFG-26
    raw = tomllib.loads(EXAMPLE.read_text(encoding="utf-8"))
    assert "password" not in str(raw).lower() and "token" not in str(raw).lower()
    ignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "actiontrack.toml" in ignore and "actiontrack.db" in ignore  # TC-CFG-27


def test_NFR_5_roster_name_that_looks_like_a_credential_key_is_allowed() -> None:
    # Only top-level and [gmail] keys are checked; a person may be called "Token".
    assert settings({"roster": {"Token": "t@example.com"}}).email_for("Token") == "t@example.com"
