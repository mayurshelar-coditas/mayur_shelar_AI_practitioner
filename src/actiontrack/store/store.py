"""The single local SQLite file (NFR-2). The only module that talks to SQLite (A-5).

Plain ``sqlite3``, parameterised SQL only (S-2), foreign keys on, one transaction per public
write. Dates are ISO text; the caller passes dates in, nothing here reads the clock (NFR-1).
"""

from __future__ import annotations

import json
import shutil
import sqlite3
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from types import TracebackType

from actiontrack.store.schema import (
    DEFAULT_MIGRATIONS,
    SCHEMA_VERSION,
    Migration,
    backup_path,
    create_schema_v1,
)
from actiontrack.store.types import (
    AlreadyDone,
    DraftRecord,
    Item,
    ItemInput,
    ItemNotFound,
    MarkedDone,
    OwnerValue,
    ReadOnlyError,
    SaveResult,
    SourceValue,
    StoreError,
)

def _iso(value: date | None) -> str | None:
    return value.isoformat() if value else None


def _date(text: str | None) -> date | None:
    return date.fromisoformat(text) if text else None


def _key_text(key: tuple[str, ...]) -> str:
    return json.dumps(list(key), ensure_ascii=False)


def _candidates_text(candidates: tuple[str, ...]) -> str:
    return json.dumps(sorted(candidates), ensure_ascii=False)


def _source_order(source: SourceValue) -> tuple[bool, date, str, int]:
    return (source.meeting_date is None, source.meeting_date or date.min, source.file, source.line)


def _sorted_sources(sources: Iterable[SourceValue]) -> tuple[SourceValue, ...]:
    return tuple(sorted(sources, key=_source_order))


def _reconcile(existing: Item, new: ItemInput) -> Item:
    """Compute the stored state after a save (ING-4, STAT-3, D-STORE-1, D-STORE-3).

    A stored ``done`` is never cleared. A manual done keeps its date and flag. Sources of a
    file present in the input replace that file's stored sources; sources of files absent
    from the run stay.
    """
    if existing.done:
        done, done_at, manual = True, existing.done_at, existing.done_manual
    elif new.done:
        done, done_at, manual = True, new.done_at, False
    else:
        done, done_at, manual = False, None, False
    new_files = {source.file for source in new.sources}
    kept = [source for source in existing.sources if source.file not in new_files]
    return Item(
        id=existing.id, key=existing.key, owner=new.owner, group_ref=new.group_ref,
        task=new.task, due=new.due, raw_due=new.raw_due, due_history=new.due_history,
        done=done, done_at=done_at, done_manual=manual,
        sources=_sorted_sources([*kept, *new.sources]), collaborators=new.collaborators,
    )


class Store:
    """An open store. Create one with ``Store.open``. Use it as a context manager."""

    def __init__(self, connection: sqlite3.Connection | None, path: Path, read_only: bool) -> None:
        self._connection = connection
        self._path = path
        self._read_only = read_only

    # --- opening -----------------------------------------------------------------------------

    @classmethod
    def open(
        cls,
        path: Path,
        *,
        read_only: bool = False,
        migrations: Mapping[int, Migration] | None = None,
    ) -> Store:
        """Open or create the store at ``path``.

        A new file is created at the current schema without a backup. An older store is
        backed up (``<store>.bak-v<N>``) and then migrated in one transaction. A newer store,
        or a file that is not a store, raises ``StoreError`` and is left untouched (NFR-2).
        ``read_only`` is for dry runs: it never creates or changes a file (ING-7).
        """
        path = Path(path)
        if read_only:
            return cls._open_read_only(path)
        return cls._open_writable(path, DEFAULT_MIGRATIONS if migrations is None else migrations)

    @classmethod
    def _open_read_only(cls, path: Path) -> Store:
        if not path.exists():
            return cls(None, path, True)
        try:
            connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True,
                                         isolation_level=None)
            version = cls._read_version(connection, path)
        except sqlite3.Error as error:
            raise StoreError(f"{path}: cannot open the store read-only ({error})") from error
        if version != SCHEMA_VERSION:
            connection.close()
            if version > SCHEMA_VERSION:
                raise cls._newer_error(path, version)
            raise StoreError(
                f"{path}: the store is at version {version} and needs a migration; "
                "run actiontrack ingest without --dry-run once"
            )
        return cls(connection, path, True)

    @classmethod
    def _open_writable(cls, path: Path, migrations: Mapping[int, Migration]) -> Store:
        fresh = not path.exists() or path.stat().st_size == 0
        if fresh:
            path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path, isolation_level=None)
        try:
            return cls._prepare(connection, path, fresh, migrations)
        except sqlite3.Error as error:
            connection.close()
            raise StoreError(
                f"{path}: cannot open the store ({error}); check the file or choose another path"
            ) from error
        except StoreError:
            connection.close()
            raise

    @classmethod
    def _prepare(
        cls, connection: sqlite3.Connection, path: Path, fresh: bool,
        migrations: Mapping[int, Migration],
    ) -> Store:
        """Create, validate or migrate the file behind ``connection`` (NFR-2)."""
        connection.execute("PRAGMA foreign_keys = ON")
        if fresh:
            cls._run_in_transaction(connection, create_schema_v1)
            return cls(connection, path, False)
        version = cls._read_version(connection, path)
        if version > SCHEMA_VERSION:
            raise cls._newer_error(path, version)
        if version < SCHEMA_VERSION:
            connection.close()
            shutil.copyfile(path, backup_path(path, version))  # before any row is changed
            connection = sqlite3.connect(path, isolation_level=None)
            connection.execute("PRAGMA foreign_keys = ON")
            try:
                cls._migrate(connection, version, migrations)
            except (sqlite3.Error, StoreError):
                connection.close()
                raise
        return cls(connection, path, False)

    @staticmethod
    def _newer_error(path: Path, version: int) -> StoreError:
        return StoreError(
            f"{path}: the store was made by a newer version (schema {version}, this tool "
            f"knows {SCHEMA_VERSION}); upgrade actiontrack"
        )

    @staticmethod
    def _read_version(connection: sqlite3.Connection, path: Path) -> int:
        try:
            rows = connection.execute("SELECT version FROM schema_version").fetchall()
        except sqlite3.DatabaseError as error:
            raise StoreError(
                f"{path}: not an actiontrack store ({error}); choose another path"
            ) from error
        if len(rows) != 1:
            raise StoreError(f"{path}: damaged store (schema_version has {len(rows)} rows)")
        return int(rows[0][0])

    @staticmethod
    def _run_in_transaction(connection: sqlite3.Connection, work: Migration) -> None:
        connection.execute("BEGIN IMMEDIATE")
        committed = False
        try:
            work(connection)
            connection.execute("COMMIT")
            committed = True
        finally:
            if not committed:
                connection.execute("ROLLBACK")

    @classmethod
    def _migrate(
        cls, connection: sqlite3.Connection, current: int, migrations: Mapping[int, Migration]
    ) -> None:
        def run(active: sqlite3.Connection) -> None:
            for version in range(current + 1, SCHEMA_VERSION + 1):
                migrations[version](active)
                active.execute("UPDATE schema_version SET version = ?", (version,))

        cls._run_in_transaction(connection, run)

    # --- lifecycle ---------------------------------------------------------------------------

    def close(self) -> None:
        """Close the connection. Safe to call twice."""
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def __enter__(self) -> Store:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def foreign_keys_enabled(self) -> bool:
        """Return whether ``PRAGMA foreign_keys`` is on for this connection."""
        if self._connection is None:
            return False
        return self._connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1

    def _require_writable(self) -> sqlite3.Connection:
        if self._read_only or self._connection is None:
            raise ReadOnlyError("the store is open read-only for a dry run; nothing can be written")
        return self._connection

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        """One transaction that commits fully or rolls back fully (NFR-2)."""
        connection = self._require_writable()
        connection.execute("BEGIN IMMEDIATE")
        committed = False
        try:
            yield connection
            connection.execute("COMMIT")
            committed = True
        except sqlite3.Error as error:
            raise StoreError(
                f"{self._path}: write failed ({error}); the store is unchanged"
            ) from error
        finally:
            if not committed:
                connection.execute("ROLLBACK")

    # --- reading -----------------------------------------------------------------------------

    def get_all(self) -> list[Item]:
        """Return every item ordered by id, with no cap on the number of rows (LIST-4)."""
        if self._connection is None:
            return []
        rows = self._connection.execute(
            "SELECT id, key, owner_kind, owner, candidates, group_ref, task, due, raw_due, done,"
            " done_at, done_manual FROM items ORDER BY id").fetchall()
        return [self._hydrate(self._connection, row) for row in rows]

    def get(self, item_id: int) -> Item | None:
        """Return the item with this id, or ``None`` (the caller decides the error, DONE-2)."""
        if self._connection is None:
            return None
        row = self._connection.execute(
            "SELECT id, key, owner_kind, owner, candidates, group_ref, task, due, raw_due, done,"
            " done_at, done_manual FROM items WHERE id = ?", (item_id,)).fetchone()
        return self._hydrate(self._connection, row) if row else None

    def by_owner(self, full_name: str) -> list[Item]:
        """Return items whose owner is exactly this person, ordered by id (FUP-1).

        The name must be canonical (from ``owners``). No fuzzy matching, and ambiguous or
        group items are never returned.
        """
        if self._connection is None:
            return []
        rows = self._connection.execute(
            "SELECT id, key, owner_kind, owner, candidates, group_ref, task, due, raw_due, done,"
            " done_at, done_manual FROM items WHERE owner_kind = 'person' AND owner = ?"
            " ORDER BY id",
            (full_name,)).fetchall()
        return [self._hydrate(self._connection, row) for row in rows]

    @staticmethod
    def _hydrate(connection: sqlite3.Connection, row: tuple[object, ...]) -> Item:
        item_id = int(row[0])  # type: ignore[call-overload]
        sources = [
            SourceValue(r[0], r[1], _date(r[2]), r[3], bool(r[4]))
            for r in connection.execute(
                "SELECT file, line, meeting_date, meeting_title, checked FROM sources"
                " WHERE item_id = ?",
                (item_id,))
        ]
        history = tuple(
            date.fromisoformat(r[0])
            for r in connection.execute(
                "SELECT due FROM due_history WHERE item_id = ? ORDER BY position", (item_id,))
        )
        collaborators = tuple(
            OwnerValue(r[0], r[1], tuple(json.loads(r[2])))
            for r in connection.execute(
                "SELECT kind, name, candidates FROM collaborators WHERE item_id = ?"
                " ORDER BY position",
                (item_id,))
        )
        return Item(
            id=item_id, key=tuple(json.loads(str(row[1]))),
            owner=OwnerValue(row[2], row[3],  # type: ignore[arg-type]
                             tuple(json.loads(str(row[4])))),
            group_ref=row[5], task=str(row[6]), due=_date(row[7]),  # type: ignore[arg-type]
            raw_due=row[8], due_history=history, done=bool(row[9]),  # type: ignore[arg-type]
            done_at=_date(row[10]), done_manual=bool(row[11]),  # type: ignore[arg-type]
            sources=_sorted_sources(sources), collaborators=collaborators,
        )

    # --- writing -----------------------------------------------------------------------------

    def plan(self, items: Iterable[ItemInput]) -> SaveResult:
        """Count what ``save`` would do without writing. Works on a read-only handle (ING-7)."""
        return self._apply(items, write=False)

    def save(self, items: Iterable[ItemInput]) -> SaveResult:
        """Insert new items and update existing ones matched by key, in one transaction.

        Ids are kept (DUP-6). Saving the same input twice changes nothing (ING-3). Items
        missing from the input are untouched, a stored ``done`` is never cleared
        (STAT-3, D-STORE-1, D-STORE-3). A failure part-way leaves the store as it was.
        """
        self._require_writable()
        return self._apply(items, write=True)

    def _apply(self, items: Iterable[ItemInput], *, write: bool) -> SaveResult:
        if self._connection is None:  # read-only handle on a store that does not exist
            return SaveResult(sum(1 for _ in items), 0, 0)
        if write:
            with self._transaction() as connection:
                return self._apply_with(connection, items, write=True)
        return self._apply_with(self._connection, items, write=False)

    def _apply_with(
        self, connection: sqlite3.Connection, items: Iterable[ItemInput], *, write: bool
    ) -> SaveResult:
        new = updated = unchanged = 0
        seen: set[str] = set()
        for entry in items:
            key = _key_text(entry.key)
            if key in seen:
                raise StoreError(f"duplicate item key in one save: {key}")
            seen.add(key)
            row = connection.execute(
                "SELECT id, key, owner_kind, owner, candidates, group_ref, task, due, raw_due,"
                " done, done_at, done_manual FROM items WHERE key = ?", (key,)).fetchone()
            if row is None:
                new += 1
                if write:
                    self._insert(connection, key, entry)
                continue
            existing = self._hydrate(connection, row)
            desired = _reconcile(existing, entry)
            if desired == existing:
                unchanged += 1
            else:
                updated += 1
                if write:
                    self._update(connection, desired)
        return SaveResult(new, updated, unchanged)

    @staticmethod
    def _insert(connection: sqlite3.Connection, key: str, entry: ItemInput) -> None:
        cursor = connection.execute(
            "INSERT INTO items (key, owner_kind, owner, candidates, group_ref, task, due, raw_due,"
            " done, done_at, done_manual) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)",
            (key, entry.owner.kind, entry.owner.name, _candidates_text(entry.owner.candidates),
             entry.group_ref, entry.task, _iso(entry.due), entry.raw_due, int(entry.done),
             _iso(entry.done_at) if entry.done else None),
        )
        Store._write_children(
            connection, int(cursor.lastrowid or 0), _sorted_sources(entry.sources),
            entry.due_history, entry.collaborators,
        )

    @staticmethod
    def _update(connection: sqlite3.Connection, item: Item) -> None:
        connection.execute(
            "UPDATE items SET owner_kind = ?, owner = ?, candidates = ?, group_ref = ?, task = ?,"
            " due = ?, raw_due = ?, done = ?, done_at = ?, done_manual = ? WHERE id = ?",
            (item.owner.kind, item.owner.name, _candidates_text(item.owner.candidates),
             item.group_ref, item.task, _iso(item.due), item.raw_due, int(item.done),
             _iso(item.done_at), int(item.done_manual), item.id),
        )
        connection.execute("DELETE FROM sources WHERE item_id = ?", (item.id,))
        connection.execute("DELETE FROM due_history WHERE item_id = ?", (item.id,))
        connection.execute("DELETE FROM collaborators WHERE item_id = ?", (item.id,))
        Store._write_children(
            connection, item.id, item.sources, item.due_history, item.collaborators
        )

    @staticmethod
    def _write_children(
        connection: sqlite3.Connection,
        item_id: int,
        sources: tuple[SourceValue, ...],
        history: tuple[date, ...],
        collaborators: tuple[OwnerValue, ...],
    ) -> None:
        for source in sources:
            connection.execute(
                "INSERT INTO sources (item_id, file, line, meeting_date, meeting_title, checked)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (item_id, source.file, source.line, _iso(source.meeting_date), source.meeting_title,
                 int(source.checked)),
            )
        for position, due in enumerate(history):
            connection.execute(
                "INSERT INTO due_history (item_id, position, due) VALUES (?, ?, ?)",
                (item_id, position, due.isoformat()),
            )
        for position, owner in enumerate(collaborators):
            connection.execute(
                "INSERT INTO collaborators (item_id, position, kind, name, candidates)"
                " VALUES (?, ?, ?, ?, ?)",
                (item_id, position, owner.kind, owner.name, _candidates_text(owner.candidates)),
            )

    def mark_done(self, item_id: int, today: date) -> MarkedDone | AlreadyDone:
        """Mark an item done by hand, recording the date (DONE-1, STAT-3).

        An already-done item is left exactly as it is. An unknown id raises ``ItemNotFound``.
        """
        with self._transaction() as connection:
            row = connection.execute("SELECT done FROM items WHERE id = ?", (item_id,)).fetchone()
            if row is None:
                raise ItemNotFound(item_id)
            if row[0]:
                return AlreadyDone(item_id)
            connection.execute(
                "UPDATE items SET done = 1, done_at = ?, done_manual = 1 WHERE id = ?",
                (today.isoformat(), item_id),
            )
            return MarkedDone(item_id)

    # --- follow-up draft records (FUP-7) ---------------------------------------------------------

    def save_draft(self, owner: str, item_hash: str, draft_id: str, created: date) -> None:
        """Record a created draft for ``owner``; only after the connector succeeded (FUP-10)."""
        with self._transaction() as connection:
            connection.execute(
                "INSERT INTO drafts (owner, item_hash, draft_id, created) VALUES (?, ?, ?, ?)",
                (owner, item_hash, draft_id, created.isoformat()),
            )

    def latest_draft(self, owner: str) -> DraftRecord | None:
        """Return the most recently recorded draft for ``owner``, or ``None`` (FUP-7)."""
        if self._connection is None:
            return None
        row = self._connection.execute(
            "SELECT owner, item_hash, draft_id, created FROM drafts WHERE id ="
            " (SELECT MAX(id) FROM drafts WHERE owner = ?)", (owner,)).fetchone()
        if row is None:
            return None
        return DraftRecord(row[0], row[1], row[2], date.fromisoformat(row[3]))
