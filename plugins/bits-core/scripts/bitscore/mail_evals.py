"""Pending-evaluations store: evals spotted in mail, approved by the student.

The mail-check skill reads the BITS inbox (through the student's own Gmail
connector in Claude), extracts candidate evaluations, and proposes them here.
Nothing reaches the calendar until the student approves. Approved evals go
into the same SQLite store as Nalanda/StudyDeck events, so they show up in
/today and the deadlines.ics export.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

from .icalparse import CalEvent

REQUIRED_KEYS = ("course", "eval_type", "start")


def _uid(item: dict) -> str:
    raw = f"{item.get('course','')}|{item.get('eval_type','')}|{item.get('start','')}"
    return "mail-" + hashlib.sha1(raw.encode()).hexdigest()[:16]


def load_pending(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_pending(path: Path, items: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(items, indent=2) + "\n", encoding="utf-8")


def propose(path: Path, items: list[dict]) -> list[dict]:
    """Add proposals (dicts with course, eval_type, start ISO, optional
    end/room/note/source). Returns the proposals actually added."""
    pending = load_pending(path)
    known = {_uid(i) for i in pending}
    added = []
    for item in items:
        missing = [k for k in REQUIRED_KEYS if not item.get(k)]
        if missing:
            raise ValueError(f"proposal missing {missing}: {item!r}")
        datetime.fromisoformat(item["start"])  # raises if malformed
        if _uid(item) in known:
            continue
        item = dict(item)
        item["uid"] = _uid(item)
        pending.append(item)
        known.add(item["uid"])
        added.append(item)
    save_pending(path, pending)
    return added


def to_event(item: dict) -> CalEvent:
    summary = f"{item['course']} {item['eval_type']}".strip()
    return CalEvent(
        uid=item.get("uid") or _uid(item),
        summary=summary,
        start=datetime.fromisoformat(item["start"]),
        end=datetime.fromisoformat(item["end"]) if item.get("end") else None,
        all_day=False,
        description=" | ".join(x for x in (item.get("note", ""), f"from mail: {item['source']}" if item.get("source") else "") if x),
        location=item.get("room", "") or "",
    )


def approve(path: Path, uids: list[str] | None = None) -> list[CalEvent]:
    """Pop approved proposals (by uid, or all) and return them as CalEvents."""
    pending = load_pending(path)
    if uids:
        keep = [i for i in pending if i["uid"] not in uids]
        chosen = [i for i in pending if i["uid"] in uids]
    else:
        keep, chosen = [], pending
    save_pending(path, keep)
    return [to_event(i) for i in chosen]


def reject(path: Path, uids: list[str]) -> int:
    pending = load_pending(path)
    keep = [i for i in pending if i["uid"] not in uids]
    save_pending(path, keep)
    return len(pending) - len(keep)
