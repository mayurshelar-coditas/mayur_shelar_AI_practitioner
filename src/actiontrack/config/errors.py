"""Typed configuration errors. Every error names the file, the key and a fix (NFR-4)."""

from __future__ import annotations


class ConfigError(Exception):
    """A problem in the configuration file or a missing setting (NFR-4).

    ``cli`` maps it to exit code 1. The text always has the form
    ``<file>: <key>: <problem>. <hint>``.
    """

    def __init__(self, file: str, key: str, message: str, hint: str) -> None:
        super().__init__(f"{file}: {key}: {message}. {hint}")
        self.file = file
        self.key = key
        self.message = message
        self.hint = hint


class MissingSettingError(ConfigError):
    """A setting that the command needs is absent (FUP-4, NFR-2)."""


class InvalidValueError(ConfigError):
    """A value has the wrong type or shape (NFR-4, NFR-5)."""


class DuplicateNameError(ConfigError):
    """Two roster names are the same after case-folding (NFR-4)."""


class ConfigSyntaxError(ConfigError):
    """The file is not valid TOML (NFR-4)."""
