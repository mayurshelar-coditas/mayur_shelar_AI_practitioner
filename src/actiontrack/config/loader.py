"""Locate and read the TOML config file (A3, NFR-2, D-CFG-1, D-CFG-2)."""

from __future__ import annotations

import tomllib
from pathlib import Path

from actiontrack.config.errors import ConfigError, ConfigSyntaxError
from actiontrack.config.settings import Settings, default_settings, parse_config


def load_config(path: Path | None) -> Settings:
    """Read ``path`` and return validated settings.

    ``None`` or a file that does not exist gives the defaults: a missing file is not an
    error for commands that do not need it (NFR-2, D-CFG-2). ``cli`` chooses the path
    (flag, then ``ACTIONTRACK_CONFIG``, then ``./actiontrack.toml``).
    """
    if path is None or not path.exists():
        return default_settings()
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as error:
        raise ConfigSyntaxError(
            str(path), "(file)", f"not valid TOML ({error})", "fix the syntax at the line shown"
        ) from error
    except (OSError, UnicodeDecodeError) as error:
        raise ConfigError(
            str(path), "(file)", f"cannot be read ({error.__class__.__name__})",
            "check the path and the permissions",
        ) from error
    return parse_config(raw, str(path))
