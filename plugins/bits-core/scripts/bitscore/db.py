"""SQLite store for parsed deadlines and (optional) course file listings."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .icalparse import CalEvent

_SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    uid TEXT PRIMARY KEY,
    summary TEXT NOT NULL,
    start_utc TEXT NOT NULL,
    end_utc TEXT,
    all_day INTEGER NOT NULL DEFAULT 0,
    description TEXT NOT NULL DEFAULT '',
    categories TEXT NOT NULL DEFAULT '[]',
    location TEXT NOT NULL DEFAULT '',
    url TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS course_files (
    course TEXT NOT NULL,
    filename TEXT NOT NULL,
    url TEXT NOT NULL,
    mimetype TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (course, filename)
);
"""


def _to_utc_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


def _from_utc_iso(text: str) -> datetime:
    return datetime.fromisoformat(text).astimezone(timezone.utc)


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(path))
        self.conn.executescript(_SCHEMA)

    def close(self) -> None:
        self.conn.close()

    def upsert_events(self, events: list[CalEvent], source: str = "") -> int:
        rows = [
            (
                ev.uid or f"{_to_utc_iso(ev.start)}|{ev.summary}",
                ev.summary,
                _to_utc_iso(ev.start),
                _to_utc_iso(ev.end) if ev.end else None,
                1 if ev.all_day else 0,
                ev.description,
                json.dumps(ev.categories),
                ev.location,
                ev.url,
                source,
            )
            for ev in events
        ]
        self.conn.executemany(
            "INSERT OR REPLACE INTO events"
            " (uid, summary, start_utc, end_utc, all_day, description, categories, location, url, source)"
            " VALUES (?,?,?,?,?,?,?,?,?,?)",
            rows,
        )
        self.conn.commit()
        return len(rows)

    def upsert_files(self, files: list[dict]) -> int:
        rows = [(f["course"], f["filename"], f["url"], f.get("mimetype", "")) for f in files]
        self.conn.executemany(
            "INSERT OR REPLACE INTO course_files (course, filename, url, mimetype) VALUES (?,?,?,?)",
            rows,
        )
        self.conn.commit()
        return len(rows)

    def events_between(self, start: datetime, end: datetime) -> list[CalEvent]:
        cur = self.conn.execute(
            "SELECT uid, summary, start_utc, end_utc, all_day, description, categories, location, url"
            " FROM events WHERE start_utc >= ? AND start_utc < ? ORDER BY start_utc",
            (_to_utc_iso(start), _to_utc_iso(end)),
        )
        return [
            CalEvent(
                uid=row[0],
                summary=row[1],
                start=_from_utc_iso(row[2]),
                end=_from_utc_iso(row[3]) if row[3] else None,
                all_day=bool(row[4]),
                description=row[5],
                categories=json.loads(row[6]),
                location=row[7],
                url=row[8],
            )
            for row in cur.fetchall()
        ]

    def all_events(self) -> list[CalEvent]:
        cur = self.conn.execute(
            "SELECT uid, summary, start_utc, end_utc, all_day, description, categories, location, url"
            " FROM events ORDER BY start_utc"
        )
        return [
            CalEvent(
                uid=row[0],
                summary=row[1],
                start=_from_utc_iso(row[2]),
                end=_from_utc_iso(row[3]) if row[3] else None,
                all_day=bool(row[4]),
                description=row[5],
                categories=json.loads(row[6]),
                location=row[7],
                url=row[8],
            )
            for row in cur.fetchall()
        ]

    def count(self, table: str = "events") -> int:
        return self.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
