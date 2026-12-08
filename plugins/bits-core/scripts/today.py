#!/usr/bin/env python3
"""Print the daily rundown from the local bits-core store.

Usage:
    python3 today.py [--days 7]
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bitscore import config as cfg_mod
from bitscore.db import Store
from bitscore.rundown import render_rundown


def main() -> int:
    parser = argparse.ArgumentParser(description="Print today's rundown.")
    parser.add_argument("--days", type=int, default=7, help="how many days ahead to show (default 7)")
    args = parser.parse_args()

    cfg = cfg_mod.load_config()
    if not cfg_mod.DB_PATH.exists():
        print("No local data yet. Run the /bits-core:setup skill first (see README).")
        return 0

    store = Store(cfg_mod.DB_PATH)
    now = datetime.now(timezone.utc)
    events = store.events_between(now - timedelta(days=1), now + timedelta(days=args.days + 1))
    print(render_rundown(events, now, tz_name=cfg["timezone"], days=args.days))
    store.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
