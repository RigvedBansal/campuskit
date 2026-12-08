"""Minimal, stdlib-only iCalendar (RFC 5545) VEVENT reader.

Nalanda (Moodle) calendar exports are plain .ics feeds; this parses the bits we
need (UID, SUMMARY, DTSTART, DTEND, DESCRIPTION, CATEGORIES, LOCATION, URL)
without pulling in a dependency. It is not a general-purpose iCal library.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo

_LOCAL_ESCAPES = {"\\n": "\n", "\\N": "\n", "\\,": ",", "\\;": ";", "\\\\": "\\"}


@dataclass
class CalEvent:
    uid: str
    summary: str
    start: datetime  # timezone-aware
    end: datetime | None = None
    all_day: bool = False
    description: str = ""
    categories: list[str] = field(default_factory=list)
    location: str = ""
    url: str = ""

    @property
    def start_utc(self) -> datetime:
        return self.start.astimezone(timezone.utc)


def unfold(text: str) -> list[str]:
    """Split content lines, joining folded (continuation) lines."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    for line in lines:
        if line[:1] in (" ", "\t") and out:
            out[-1] += line[1:]
        else:
            out.append(line)
    return out


def parse_prop(line: str) -> tuple[str, dict, str]:
    """Split 'NAME;P=V;P2=V2:value' -> (NAME, {P: V}, value)."""
    head, sep, value = line.partition(":")
    if not sep:
        return line.upper(), {}, ""
    parts = head.split(";")
    params: dict[str, str] = {}
    for part in parts[1:]:
        key, _, val = part.partition("=")
        params[key.upper()] = val
    return parts[0].upper(), params, value


def unescape(value: str) -> str:
    for esc, real in _LOCAL_ESCAPES.items():
        value = value.replace(esc, real)
    return value


def parse_dt(params: dict, value: str, default_tz: ZoneInfo) -> tuple[datetime, bool]:
    """Parse a DTSTART/DTEND value. Returns (aware datetime, is_all_day)."""
    value = value.strip()
    if params.get("VALUE", "").upper() == "DATE" or "T" not in value:
        day: date = datetime.strptime(value[:8], "%Y%m%d").date()
        return datetime.combine(day, time.min, tzinfo=default_tz), True
    if value.endswith("Z"):
        return datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc), False
    tzid = params.get("TZID")
    tzinfo = ZoneInfo(tzid) if tzid else default_tz
    return datetime.strptime(value, "%Y%m%dT%H%M%S").replace(tzinfo=tzinfo), False


def parse_ics(text: str, tz_name: str = "Asia/Kolkata") -> list[CalEvent]:
    """Parse all VEVENTs in an .ics document."""
    default_tz = ZoneInfo(tz_name)
    events: list[CalEvent] = []
    current: dict | None = None
    for line in unfold(text):
        name, params, value = parse_prop(line)
        if name == "BEGIN" and value.upper() == "VEVENT":
            current = {"categories": []}
        elif name == "END" and value.upper() == "VEVENT" and current is not None:
            if current.get("start"):
                events.append(
                    CalEvent(
                        uid=current.get("uid", ""),
                        summary=current.get("summary", "(no title)"),
                        start=current["start"],
                        end=current.get("end"),
                        all_day=current.get("all_day", False),
                        description=current.get("description", ""),
                        categories=current.get("categories", []),
                        location=current.get("location", ""),
                        url=current.get("url", ""),
                    )
                )
            current = None
        elif current is not None:
            if name == "UID":
                current["uid"] = value.strip()
            elif name == "SUMMARY":
                current["summary"] = unescape(value)
            elif name == "DTSTART":
                current["start"], current["all_day"] = parse_dt(params, value, default_tz)
            elif name == "DTEND":
                try:
                    current["end"], _ = parse_dt(params, value, default_tz)
                except ValueError:
                    current["end"] = None
            elif name == "DESCRIPTION":
                current["description"] = unescape(value)
            elif name == "CATEGORIES":
                raw = value.replace("\\,", "\x00")
                current["categories"] = [
                    unescape(c.strip().replace("\x00", ",")) for c in raw.split(",") if c.strip()
                ]
            elif name == "LOCATION":
                current["location"] = unescape(value)
            elif name == "URL":
                current["url"] = value.strip()
    return events
