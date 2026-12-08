#!/usr/bin/env python3
"""Manage evals proposed from mail (or by hand) before they hit the calendar.

Usage:
    python3 evals.py propose '<json-array>'      propose evals (or '-' to read JSON from stdin)
    python3 evals.py list                        show pending proposals
    python3 evals.py approve [uid ...]           approve (all if no uids) into the store + regenerate .ics
    python3 evals.py reject <uid ...>            drop proposals

Proposal fields: course (e.g. "CHEM F213"), eval_type (Compre/Midsem/Quiz/...),
start (ISO 8601 with offset), optional end, room, note, source (mail subject).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bitscore import config as cfg_mod
from bitscore import mail_evals
from bitscore.db import Store
from bitscore.icswrite import write_ics


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    pr = sub.add_parser("propose")
    pr.add_argument("json_items", help="JSON array of proposals, or '-' for stdin")
    sub.add_parser("list")
    ap = sub.add_parser("approve")
    ap.add_argument("uids", nargs="*")
    rj = sub.add_parser("reject")
    rj.add_argument("uids", nargs="+")
    args = parser.parse_args()

    pending_path = cfg_mod.DATA_DIR / "pending-evals.json"
    cfg_mod.ensure_data_dir()

    if args.command == "propose":
        raw = sys.stdin.read() if args.json_items == "-" else args.json_items
        try:
            items = json.loads(raw)
        except json.JSONDecodeError as exc:
            print(f"could not parse JSON: {exc}", file=sys.stderr)
            return 2
        if isinstance(items, dict):
            items = [items]
        if not isinstance(items, list):
            print("expected a JSON array of proposals (or a single object)", file=sys.stderr)
            return 2
        try:
            added = mail_evals.propose(pending_path, items)
        except (ValueError, KeyError) as exc:
            print(f"invalid proposal: {exc}", file=sys.stderr)
            return 2
        print(f"{len(added)} proposal(s) added (pending approval):")
        for item in added:
            print(f"  {item['uid']}  {item['start']}  {item['course']} {item['eval_type']}  room {item.get('room','-')}")
        if not added:
            print("(all were duplicates of pending proposals)")
        return 0

    if args.command == "list":
        pending = mail_evals.load_pending(pending_path)
        if not pending:
            print("no pending proposals")
            return 0
        for item in pending:
            print(f"{item['uid']}  {item['start']}  {item['course']} {item['eval_type']}  room {item.get('room','-')}  {item.get('source','')}")
        return 0

    if args.command == "approve":
        events = mail_evals.approve(pending_path, args.uids or None)
        if not events:
            print("nothing approved (no matching proposals)")
            return 1
        store = Store(cfg_mod.DB_PATH)
        store.upsert_events(events, source="mail")
        cfg_mod.ICS_OUT_PATH.write_text(write_ics(store.all_events()), encoding="utf-8")
        print(f"{len(events)} eval(s) added to the calendar store:")
        for ev in events:
            print(f"  {ev.start.isoformat()}  {ev.summary}  room {ev.location or '-'}")
        store.close()
        return 0

    if args.command == "reject":
        n = mail_evals.reject(pending_path, args.uids)
        print(f"{n} proposal(s) dropped")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
