from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class Defect:
    test_name: str
    error_message: str
    screenshot_path: str | None
    created_at: str


class DefectLogger:
    """Persists failed test details to SQLite."""

    def __init__(self, db_path: str = "db/defects.sqlite3") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS defects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_name TEXT NOT NULL,
                    error_message TEXT NOT NULL,
                    screenshot_path TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )

    def log_failure(
        self,
        test_name: str,
        error_message: str,
        screenshot_path: str | None = None,
    ) -> None:
        defect = Defect(
            test_name=test_name,
            error_message=error_message,
            screenshot_path=screenshot_path,
            created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO defects (test_name, error_message, screenshot_path, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    defect.test_name,
                    defect.error_message,
                    defect.screenshot_path,
                    defect.created_at,
                ),
            )
