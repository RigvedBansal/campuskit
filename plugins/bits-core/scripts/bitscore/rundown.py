"""Render the daily rundown as plain text."""
from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from .icalparse import CalEvent


def _fmt(ev: CalEvent, tz: ZoneInfo) -> str:
    local = ev.start.astimezone(tz)
    when = "all day" if ev.all_day else local.strftime("%H:%M")
    line = f"  - {when}  {ev.summary}"
    if ev.location:
        line += f"  ({ev.location})"
    return line


def render_rundown(events: list[CalEvent], now: datetime, tz_name: str = "Asia/Kolkata", days: int = 7) -> str:
    tz = ZoneInfo(tz_name)
    today = now.astimezone(tz).date()
    buckets: dict[str, list[CalEvent]] = {}
    for offset in range(days + 1):
        day = today + timedelta(days=offset)
        if offset == 0:
            label = f"Today ({day:%a %d %b})"
        elif offset == 1:
            label = f"Tomorrow ({day:%a %d %b})"
        else:
            label = f"{day:%a %d %b}"
        buckets[label] = []
    for ev in events:
        day = ev.start.astimezone(tz).date()
        offset = (day - today).days
        if 0 <= offset <= days:
            label = list(buckets)[offset]
            buckets[label].append(ev)
    lines = [f"Rundown for {today:%A, %d %B %Y} ({tz_name})", ""]
    for label, evs in buckets.items():
        lines.append(label)
        if evs:
            lines.extend(_fmt(ev, tz) for ev in evs)
        else:
            lines.append("  - nothing due")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
