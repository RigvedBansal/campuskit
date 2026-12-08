#!/usr/bin/env python3
"""Sync deadlines into the local bits-core database and export deadlines.ics.

Usage:
    python3 sync.py [--days-ahead 365]

Reads ~/.config/campuskit/config.json (see bitscore/config.py). Never sends
data anywhere except the URLs the student configured (Nalanda only).
"""
from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bitscore import config as cfg_mod
from bitscore.db import Store
from bitscore.icalparse import parse_ics
from bitscore.icswrite import write_ics
from bitscore import moodle


def read_source(source: dict) -> str:
    if "path" in source:
        return Path(source["path"]).expanduser().read_text(encoding="utf-8")
    req = urllib.request.Request(source["url"], headers={"User-Agent": "campuskit/0.1"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync BITS deadline sources into the local store.")
    parser.add_argument("--with-moodle", action="store_true", help="also query the Moodle web service (needs a token in config)")
    args = parser.parse_args()

    cfg = cfg_mod.load_config()
    cfg_mod.ensure_data_dir()
    store = Store(cfg_mod.DB_PATH)

    total = 0
    if not cfg["ical_sources"]:
        print("No iCal sources configured. Run the /bits-core:setup skill first (see README).")
    for source in cfg["ical_sources"]:
        name = source.get("name", "unnamed")
        try:
            text = read_source(source)
        except Exception as exc:
            print(f"[{name}] failed: {exc}")
            continue
        events = parse_ics(text, tz_name=cfg["timezone"])
        total += store.upsert_events(events, source=name)
        print(f"[{name}] {len(events)} events")

    if args.with_moodle:
        token = cfg["moodle"].get("token", "")
        base = cfg["moodle"].get("base_url", "")
        if not token:
            print("Moodle token empty; skipping web-service sync (see docs/setup-nalanda.md).")
        else:
            try:
                upcoming = moodle.parse_upcoming(moodle.call(base, token, "core_calendar_get_calendar_upcoming_view"))
                print(f"[moodle] {len(upcoming)} upcoming events")
            except Exception as exc:
                print(f"[moodle] failed: {exc}")

    ics_path = cfg_mod.ICS_OUT_PATH
    ics_path.write_text(write_ics(store.all_events()), encoding="utf-8")
    print(f"\n{store.count()} events stored in {cfg_mod.DB_PATH}")
    print(f"Calendar export written to {ics_path}")
    store.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
