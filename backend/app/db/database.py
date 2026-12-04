"""Optional SQLite history and analytics storage using parameterized queries."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.core.config import DB_PATH


class HistoryDatabase:
    """Stores anonymized screening logs locally with zero PII."""

    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = db_path
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS screening_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    crop TEXT,
                    condition_name TEXT,
                    condition_type TEXT,
                    is_healthy INTEGER,
                    confidence REAL
                )
                """
            )
            conn.commit()

    def record_scan(
        self,
        status: str,
        crop: str | None = None,
        condition_name: str | None = None,
        condition_type: str | None = None,
        is_healthy: bool | None = None,
        confidence: float | None = None,
    ) -> None:
        """Insert a scan outcome without storing personal or device metadata."""
        ts = datetime.now(timezone.utc).isoformat()
        healthy_int = None if is_healthy is None else int(is_healthy)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO screening_history
                    (created_at, status, crop, condition_name, condition_type, is_healthy, confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (ts, status, crop, condition_name, condition_type, healthy_int, confidence),
            )
            conn.commit()

    def get_recent(self, limit: int = 50) -> list[dict[str, Any]]:
        """Return up to `limit` most recent screening records."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, created_at, status, crop, condition_name, condition_type, is_healthy, confidence
                FROM screening_history
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            {
                "id": row["id"],
                "created_at": row["created_at"],
                "status": row["status"],
                "crop": row["crop"],
                "condition_name": row["condition_name"],
                "condition_type": row["condition_type"],
                "is_healthy": None if row["is_healthy"] is None else bool(row["is_healthy"]),
                "confidence": row["confidence"],
            }
            for row in rows
        ]

    def get_analytics(self) -> dict[str, Any]:
        """Compute aggregate counts from local screening history."""
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM screening_history").fetchone()[0]
            healthy = conn.execute(
                "SELECT COUNT(*) FROM screening_history WHERE status = 'success' AND is_healthy = 1"
            ).fetchone()[0]
            affected = conn.execute(
                "SELECT COUNT(*) FROM screening_history WHERE status = 'success' AND is_healthy = 0"
            ).fetchone()[0]
            rejected = conn.execute(
                "SELECT COUNT(*) FROM screening_history WHERE status IN ('rejected_quality', 'low_confidence')"
            ).fetchone()[0]
            top_rows = conn.execute(
                """
                SELECT crop || ' - ' || condition_name AS label, COUNT(*) AS count
                FROM screening_history
                WHERE status = 'success' AND condition_name IS NOT NULL
                GROUP BY label
                ORDER BY count DESC
                LIMIT 5
                """
            ).fetchall()
        return {
            "total_scans": int(total),
            "healthy_count": int(healthy),
            "affected_count": int(affected),
            "rejected_or_uncertain_count": int(rejected),
            "top_conditions": [{"label": r["label"], "count": int(r["count"])} for r in top_rows],
        }
