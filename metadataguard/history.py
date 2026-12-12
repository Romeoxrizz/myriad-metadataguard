import sqlite3
from pathlib import Path
from datetime import datetime, timezone

class HistoryStore:
    def __init__(self, database: str | Path):
        self.path = Path(database).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS operations (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, source_name TEXT NOT NULL, operation TEXT NOT NULL, risk TEXT, success INTEGER NOT NULL, output_name TEXT)")

    def _connect(self):
        db = sqlite3.connect(self.path)
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def add(self, source: str, operation: str, risk: str | None, success: bool, output: str | None = None):
        # Store basenames only; never persist full paths or extracted metadata values.
        with self._connect() as db:
            db.execute("INSERT INTO operations(created_at,source_name,operation,risk,success,output_name) VALUES(?,?,?,?,?,?)",
                (datetime.now(timezone.utc).isoformat(), Path(source).name, operation, risk, int(success), Path(output).name if output else None))

    def recent(self, limit: int = 200):
        with self._connect() as db:
            return db.execute("SELECT created_at,source_name,operation,risk,success,output_name FROM operations ORDER BY id DESC LIMIT ?", (max(1, min(limit, 1000)),)).fetchall()

    def clear(self):
        with self._connect() as db:
            db.execute("DELETE FROM operations")
