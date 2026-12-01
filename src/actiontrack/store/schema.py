"""Schema v1, numbered migrations and backup naming (NFR-2). SQL is literal strings only (S-2).

Migrations are forward-only functions run after a backup. ``overdue`` has no column anywhere
(STAT-1): it is derived on read.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Callable, Mapping
from pathlib import Path

SCHEMA_VERSION = 1

Migration = Callable[[sqlite3.Connection], None]


def create_schema_v1(connection: sqlite3.Connection) -> None:
    """Create every table of schema v1 in a fresh database and record the version."""
    connection.execute("CREATE TABLE schema_version (version INTEGER NOT NULL)")
    connection.execute("INSERT INTO schema_version (version) VALUES (1)")
    connection.execute(
        "CREATE TABLE items ("
        " id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " key TEXT,"
        " owner_kind TEXT NOT NULL CHECK"
        " (owner_kind IN ('person','group','ambiguous','unassigned')),"
        " owner TEXT,"
        " candidates TEXT NOT NULL DEFAULT '[]',"
        " group_ref TEXT,"
        " task TEXT NOT NULL,"
        " due TEXT,"
        " raw_due TEXT,"
        " done INTEGER NOT NULL DEFAULT 0,"
        " done_at TEXT,"
        " done_manual INTEGER NOT NULL DEFAULT 0)"
    )
    connection.execute("CREATE UNIQUE INDEX items_key ON items (key)")
    _create_child_tables(connection)


def _create_child_tables(connection: sqlite3.Connection) -> None:
    connection.execute(
        "CREATE TABLE sources ("
        " item_id INTEGER NOT NULL REFERENCES items (id) ON DELETE CASCADE,"
        " file TEXT NOT NULL,"
        " line INTEGER NOT NULL,"
        " meeting_date TEXT,"
        " meeting_title TEXT,"
        " checked INTEGER NOT NULL DEFAULT 0,"
        " PRIMARY KEY (item_id, file, line))"
    )
    connection.execute(
        "CREATE TABLE due_history ("
        " item_id INTEGER NOT NULL REFERENCES items (id) ON DELETE CASCADE,"
        " position INTEGER NOT NULL,"
        " due TEXT NOT NULL,"
        " PRIMARY KEY (item_id, position))"
    )
    connection.execute(
        "CREATE TABLE collaborators ("
        " item_id INTEGER NOT NULL REFERENCES items (id) ON DELETE CASCADE,"
        " position INTEGER NOT NULL,"
        " kind TEXT NOT NULL,"
        " name TEXT,"
        " candidates TEXT NOT NULL DEFAULT '[]',"
        " PRIMARY KEY (item_id, position))"
    )
    connection.execute(
        "CREATE TABLE drafts ("
        " id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " owner TEXT NOT NULL,"
        " item_hash TEXT NOT NULL,"
        " draft_id TEXT NOT NULL,"
        " created TEXT NOT NULL)"
    )


def migrate_0_to_1(connection: sqlite3.Connection) -> None:
    """Bring a version-0 store (items had only owner, task, due, done) to schema v1.

    Version 0 never shipped; the step exists so the migration path and the backup rule are
    real and tested (NFR-2). Old rows get a key that no new ingest can match, so they are
    kept, not merged.
    """
    connection.execute("ALTER TABLE items ADD COLUMN key TEXT")
    connection.execute("ALTER TABLE items ADD COLUMN owner_kind TEXT NOT NULL DEFAULT 'unassigned'")
    connection.execute("ALTER TABLE items ADD COLUMN candidates TEXT NOT NULL DEFAULT '[]'")
    connection.execute("ALTER TABLE items ADD COLUMN group_ref TEXT")
    connection.execute("ALTER TABLE items ADD COLUMN raw_due TEXT")
    connection.execute("ALTER TABLE items ADD COLUMN done_at TEXT")
    connection.execute("ALTER TABLE items ADD COLUMN done_manual INTEGER NOT NULL DEFAULT 0")
    connection.execute(
        "UPDATE items SET owner_kind = CASE WHEN owner IS NULL THEN 'unassigned' ELSE 'person' END,"
        " key = '[\"legacy\",\"' || id || '\"]'"
    )
    connection.execute("CREATE UNIQUE INDEX items_key ON items (key)")
    _create_child_tables(connection)


DEFAULT_MIGRATIONS: Mapping[int, Migration] = {1: migrate_0_to_1}


def backup_path(store_path: Path, old_version: int) -> Path:
    """Return the backup name ``<store>.bak-v<version>``, plus ``.1``, ``.2`` if taken (D-STORE-2).

    No clock is involved, so the name is deterministic (NFR-1).
    """
    base = f"{store_path.name}.bak-v{old_version}"
    candidate = store_path.with_name(base)
    number = 0
    while candidate.exists():
        number += 1
        candidate = store_path.with_name(f"{base}.{number}")
    return candidate
