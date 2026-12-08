"""StudyDeck (studydeck.bits-sutechteam.org) connector: evals, timetable, courses.

Auth is Firebase: the app signs the student in with their BITS Google account
and calls the API with a Firebase ID token (valid ~1 hour). For unattended
syncs the connector stores the student's own refresh token (captured once from
their browser - see the setup skill) and mints fresh ID tokens from
securetoken.googleapis.com, exactly like the site's own JS does. Everything is
read-only; tokens stay in the local config file.

Endpoints and response shapes learned from the live site on 2026-12-08.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import datetime

from .icalparse import CalEvent

BASE_URL = "https://studydeck.bits-sutechteam.org"
TOKEN_URL = "https://securetoken.googleapis.com/v1/token"
USER_AGENT = "campuskit/0.1 (student tool; read-only)"


def refresh_id_token(api_key: str, refresh_token: str, timeout: int = 30) -> str:
    body = urllib.parse.urlencode({"grant_type": "refresh_token", "refresh_token": refresh_token})
    req = urllib.request.Request(
        f"{TOKEN_URL}?key={api_key}",
        data=body.encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode())
    token = payload.get("id_token")
    if not token:
        raise RuntimeError("token refresh failed - capture a fresh refresh token")
    return token


def api_get(path: str, id_token: str, timeout: int = 30):
    req = urllib.request.Request(
        f"{BASE_URL}{path}",
        headers={"Authorization": f"Bearer {id_token}", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def _as_list(payload) -> list:
    """The API returns a bare object for a single result, a list otherwise."""
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("results", "data", "events"):
            if isinstance(payload.get(key), list):
                return payload[key]
        return [payload] if payload else []
    return []


def parse_evals(payload) -> list[CalEvent]:
    """upcoming_evals / course details evals -> CalEvents."""
    events = []
    for item in _as_list(payload):
        course = item.get("course") or {}
        code = course.get("course_id") or item.get("course_id") or ""
        kind = item.get("eval_type") or "Eval"
        start = item.get("starttime")
        if not start:
            continue
        summary = f"{code} {kind}".strip()
        events.append(
            CalEvent(
                uid=f"studydeck-{item.get('static_id', '')}",
                summary=summary,
                start=datetime.fromisoformat(start),
                end=datetime.fromisoformat(item["endtime"]) if item.get("endtime") else None,
                all_day=bool(item.get("all_day")),
                description=(f"{course.get('name', '')} | IC: {course.get('ic', '')}".strip(" |")),
                location=item.get("room_no") or "",
                url=f"{BASE_URL}/home",
            )
        )
    return events


def parse_timetables(payload) -> list[dict]:
    return [
        {"static_id": t.get("static_id", ""), "name": t.get("name", ""), "default": bool(t.get("default"))}
        for t in _as_list(payload)
    ]


def parse_courses(payload) -> list[dict]:
    return [
        {
            "static_id": c.get("static_id", ""),
            "course_id": c.get("course_id", ""),
            "name": c.get("name", ""),
            "ic": c.get("ic", ""),
            "units": c.get("units"),
        }
        for c in _as_list(payload)
    ]


def parse_course_details(payload: dict) -> list[CalEvent]:
    """Course details payload -> its evals as CalEvents (course info merged in)."""
    if not isinstance(payload, dict):
        return []
    course = {"course_id": payload.get("course_id", ""), "name": payload.get("name", ""), "ic": payload.get("ic", "")}
    evals = payload.get("evals") or []
    for ev in evals:
        ev.setdefault("course", course)
    return parse_evals(evals)
