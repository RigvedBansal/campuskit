"""Write a simple VCALENDAR of VEVENTs (stdlib only)."""
from __future__ import annotations

from datetime import datetime, timezone

from .icalparse import CalEvent


def escape(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace("\n", "\\n")
        .replace(";", "\\;")
        .replace(",", "\\,")
    )


def fold(line: str) -> str:
    """Fold a content line at ~74 chars (RFC 5545 folding, char-based)."""
    if len(line) <= 74:
        return line
    parts = [line[:74]]
    rest = line[74:]
    while rest:
        parts.append(" " + rest[:73])
        rest = rest[73:]
    return "\r\n".join(parts)


def _fmt_utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def write_ics(events: list[CalEvent], product: str = "-//campuskit//bits-core//EN") -> str:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        f"PRODID:{product}",
        "CALSCALE:GREGORIAN",
    ]
    for ev in events:
        uid = ev.uid or f"{_fmt_utc(ev.start)}-{abs(hash(ev.summary))}@campuskit"
        lines.append("BEGIN:VEVENT")
        lines.append(f"UID:{uid}")
        lines.append(f"DTSTAMP:{_fmt_utc(datetime.now(timezone.utc))}")
        if ev.all_day:
            lines.append(f"DTSTART;VALUE=DATE:{ev.start.strftime('%Y%m%d')}")
        else:
            lines.append(f"DTSTART:{_fmt_utc(ev.start)}")
        if ev.end and not ev.all_day:
            lines.append(f"DTEND:{_fmt_utc(ev.end)}")
        lines.append(fold(f"SUMMARY:{escape(ev.summary)}"))
        if ev.description:
            lines.append(fold(f"DESCRIPTION:{escape(ev.description)}"))
        if ev.location:
            lines.append(fold(f"LOCATION:{escape(ev.location)}"))
        if ev.url:
            lines.append(f"URL:{ev.url}")
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
