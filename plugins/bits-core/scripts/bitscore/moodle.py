"""Read-only Moodle mobile web-service helpers (Nalanda).

Only GET-style read functions are used. The token stays in the local config
file on the student's machine and is never sent anywhere except Nalanda itself.

NOTE: the parsing functions are unit-tested against fixture responses; the live
calls have not been run against the real Nalanda server yet (see README).
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone


def ws_url(base_url: str, token: str, function: str, **params) -> str:
    query = {
        "wstoken": token,
        "wsfunction": function,
        "moodlewsrestformat": "json",
    }
    query.update(params)
    return f"{base_url.rstrip('/')}/webservice/rest/server.php?{urllib.parse.urlencode(query)}"


def call(base_url: str, token: str, function: str, timeout: int = 30, **params) -> dict | list:
    url = ws_url(base_url, token, function, **params)
    req = urllib.request.Request(url, headers={"User-Agent": "campuskit/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if isinstance(payload, dict) and "exception" in payload:
        raise RuntimeError(f"Moodle error: {payload.get('errorcode')} {payload.get('message')}")
    return payload


def parse_upcoming(payload: dict) -> list[dict]:
    """Normalize core_calendar_get_calendar_upcoming_view output."""
    out = []
    for ev in payload.get("events", []):
        course = ev.get("course") or {}
        out.append(
            {
                "name": ev.get("name", "(no title)"),
                "start_utc": datetime.fromtimestamp(
                    int(ev.get("timestart", 0)), tz=timezone.utc
                ).isoformat(),
                "course": course.get("fullname", ""),
                "module": ev.get("modulename", ""),
                "url": ev.get("url", ""),
            }
        )
    return out


def parse_course_contents(payload: list) -> list[dict]:
    """Normalize core_course_get_contents output into a flat file list."""
    out = []
    for section in payload if isinstance(payload, list) else []:
        for module in section.get("modules", []):
            for content in module.get("contents", []) or []:
                if content.get("type") != "file":
                    continue
                out.append(
                    {
                        "course": "",  # filled in by the caller, which knows the course
                        "filename": content.get("filename", ""),
                        "url": content.get("fileurl", ""),
                        "mimetype": content.get("mimetype", ""),
                    }
                )
    return out
