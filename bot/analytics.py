"""SQLite event store for bot analytics."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


class Analytics:
    def __init__(self, db_path: Path, bot_id: str) -> None:
        self.bot_id = bot_id
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._conn() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bot_id TEXT NOT NULL,
                    user_id INTEGER,
                    event TEXT NOT NULL,
                    meta TEXT,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_events_bot_date
                    ON events(bot_id, created_at);
                CREATE INDEX IF NOT EXISTS idx_events_event
                    ON events(event);
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    first_seen TEXT NOT NULL,
                    last_seen TEXT NOT NULL
                );
                """
            )

    def track(
        self,
        event: str,
        user_id: int | None = None,
        meta: dict[str, Any] | None = None,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO events (bot_id, user_id, event, meta, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    self.bot_id,
                    user_id,
                    event,
                    json.dumps(meta or {}, ensure_ascii=False),
                    now,
                ),
            )
            if user_id is not None:
                row = conn.execute(
                    "SELECT user_id FROM users WHERE user_id = ?", (user_id,)
                ).fetchone()
                if row:
                    conn.execute(
                        "UPDATE users SET last_seen = ? WHERE user_id = ?",
                        (now, user_id),
                    )
                else:
                    conn.execute(
                        "INSERT INTO users (user_id, first_seen, last_seen) VALUES (?, ?, ?)",
                        (user_id, now, now),
                    )

    def daily_stats(self, date: str | None = None) -> dict[str, Any]:
        """Aggregate stats for a UTC date (YYYY-MM-DD)."""
        day = date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        prefix = f"{day}%"
        with self._conn() as conn:
            def count_event(name: str) -> int:
                row = conn.execute(
                    """
                    SELECT COUNT(*) AS c FROM events
                    WHERE bot_id = ? AND event = ? AND created_at LIKE ?
                    """,
                    (self.bot_id, name, prefix),
                ).fetchone()
                return int(row["c"])

            dau_row = conn.execute(
                """
                SELECT COUNT(DISTINCT user_id) AS c FROM events
                WHERE bot_id = ? AND created_at LIKE ? AND user_id IS NOT NULL
                """,
                (self.bot_id, prefix),
            ).fetchone()

            mau_start = day[:8] + "01"
            mau_row = conn.execute(
                """
                SELECT COUNT(DISTINCT user_id) AS c FROM events
                WHERE bot_id = ? AND created_at >= ? AND user_id IS NOT NULL
                """,
                (self.bot_id, mau_start),
            ).fetchone()

            revenue_row = conn.execute(
                """
                SELECT meta FROM events
                WHERE bot_id = ? AND event = 'conversion' AND created_at LIKE ?
                """,
                (self.bot_id, prefix),
            ).fetchall()

            revenue = 0.0
            for row in revenue_row:
                meta = json.loads(row["meta"] or "{}")
                revenue += float(meta.get("amount_rub", 0))

            return {
                "dau": int(dau_row["c"]),
                "mau": int(mau_row["c"]),
                "new_users": count_event("user_start"),
                "feature_uses": count_event("feature_use"),
                "affiliate_impressions": count_event("affiliate_impression"),
                "affiliate_clicks": count_event("affiliate_click"),
                "conversions": count_event("conversion"),
                "affiliate_revenue_rub": revenue,
                "errors": count_event("error"),
                "retention_d7": 0,
            }
