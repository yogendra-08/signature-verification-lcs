"""SQLite-backed verification history."""
from __future__ import annotations
import os, sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class Record:
    id: int
    created_at: str
    ref_path: str
    test_path: str
    similarity: float
    decision: str
    threshold: float

    @property
    def ref_name(self) -> str:
        return os.path.basename(self.ref_path)

    @property
    def test_name(self) -> str:
        return os.path.basename(self.test_path)


class HistoryDB:
    def __init__(self, path: str):
        self.path = path
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with self._conn() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                ref_path TEXT NOT NULL,
                test_path TEXT NOT NULL,
                similarity REAL NOT NULL,
                decision TEXT NOT NULL,
                threshold REAL NOT NULL)""")

    def _conn(self):
        return sqlite3.connect(self.path)

    def add(self, ref_path, test_path, similarity, decision, threshold) -> int:
        with self._conn() as c:
            cur = c.execute(
                "INSERT INTO history (created_at, ref_path, test_path, similarity, decision, threshold)"
                " VALUES (?,?,?,?,?,?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), ref_path, test_path,
                 float(similarity), decision, float(threshold)))
            return cur.lastrowid

    def list(self) -> List[Record]:
        with self._conn() as c:
            rows = c.execute("SELECT id, created_at, ref_path, test_path, similarity, decision, threshold"
                             " FROM history ORDER BY id DESC").fetchall()
        return [Record(*r) for r in rows]

    def get(self, rec_id: int) -> Optional[Record]:
        with self._conn() as c:
            r = c.execute("SELECT id, created_at, ref_path, test_path, similarity, decision, threshold"
                          " FROM history WHERE id=?", (rec_id,)).fetchone()
        return Record(*r) if r else None

    def delete(self, rec_id: int) -> bool:
        with self._conn() as c:
            return c.execute("DELETE FROM history WHERE id=?", (rec_id,)).rowcount > 0

    def clear(self) -> int:
        with self._conn() as c:
            return c.execute("DELETE FROM history").rowcount
