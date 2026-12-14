from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any


class ItemRepository:
    def __init__(self, database_path: str | None = None) -> None:
        self.database_path = database_path or os.getenv("DATABASE_PATH", "data/items.db")
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    price REAL NOT NULL CHECK(price >= 0)
                )"""
            )

    def create(self, data: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO items (name, description, price) VALUES (?, ?, ?)",
                (data["name"], data.get("description", ""), data["price"]),
            )
            row = connection.execute("SELECT * FROM items WHERE id = ?", (cursor.lastrowid,)).fetchone()
            return dict(row)

    def get(self, item_id: int) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
            return dict(row) if row else None

    def list(self, limit: int, offset: int) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM items ORDER BY id LIMIT ? OFFSET ?", (limit, offset)
            ).fetchall()
            return [dict(row) for row in rows]

    def search(self, query: str) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM items WHERE name LIKE ? ORDER BY id", (f"%{query}%",)
            ).fetchall()
            return [dict(row) for row in rows]

    def update(self, item_id: int, data: dict[str, Any]) -> dict[str, Any] | None:
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE items SET name = ?, description = ?, price = ? WHERE id = ?",
                (data["name"], data.get("description", ""), data["price"], item_id),
            )
            if cursor.rowcount == 0:
                return None
            row = connection.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
            return dict(row)

    def delete(self, item_id: int) -> bool:
        with self._connect() as connection:
            cursor = connection.execute("DELETE FROM items WHERE id = ?", (item_id,))
            return cursor.rowcount > 0
