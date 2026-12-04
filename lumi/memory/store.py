from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from lumi.config import get_data_dir


class MemoryStore:
    """SQLite conversation history and explicit user-approved memory notes."""

    def __init__(self, database_path: Path | None = None) -> None:
        self.database_path = Path(database_path) if database_path else get_data_dir() / "memory.sqlite3"
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA busy_timeout=5000")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connect() as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL
                )"""
            )

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def add_message(self, role: str, content: str) -> None:
        if role not in {"user", "assistant"}:
            raise ValueError("Role must be user or assistant.")
        with self._connect() as db:
            db.execute(
                "INSERT INTO messages(role, content, created_at) VALUES (?, ?, ?)",
                (role, content, self._now()),
            )

    def recent_messages(self, limit: int = 16) -> list[dict[str, str]]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?",
                (max(1, min(int(limit), 10000)),),
            ).fetchall()
        return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]

    def recent_transcript(self, limit: int = 40) -> list[dict[str, str]]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?",
                (max(1, min(int(limit), 200)),),
            ).fetchall()
        return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]

    def remember(self, content: str) -> None:
        clean = content.strip()
        if not clean:
            return
        with self._connect() as db:
            db.execute(
                "INSERT OR IGNORE INTO memories(content, created_at) VALUES (?, ?)",
                (clean, self._now()),
            )

    def memories(self, limit: int = 30) -> list[str]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT content FROM memories ORDER BY id DESC LIMIT ?",
                (max(1, min(int(limit), 100)),),
            ).fetchall()
        return [row["content"] for row in reversed(rows)]

    def forget(self, content: str) -> bool:
        with self._connect() as db:
            cursor = db.execute("DELETE FROM memories WHERE content = ?", (content.strip(),))
            return cursor.rowcount > 0

    def clear_messages(self) -> None:
        with self._connect() as db:
            db.execute("DELETE FROM messages")


    def forget_many(self, contents: list[str]) -> int:
        clean = list(dict.fromkeys(item.strip() for item in contents if item.strip()))
        if not clean:
            return 0
        with self._connect() as db:
            cursor = db.executemany(
                "DELETE FROM memories WHERE content = ?",
                [(item,) for item in clean],
            )
            return cursor.rowcount

    def clear_memories(self) -> int:
        with self._connect() as db:
            cursor = db.execute("DELETE FROM memories")
            return cursor.rowcount
