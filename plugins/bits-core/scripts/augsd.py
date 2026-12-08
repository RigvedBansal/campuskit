#!/usr/bin/env python3
"""Fetch the AUGSD class timetable or look up exam seating by student ID.

Usage:
    python3 augsd.py timetable [--out timetable.pdf] [--course "CHEM F214"]
    python3 augsd.py seating <seating.pdf-or-url> <student-id>

No sign-in needed - academic.bits-pilani.ac.in is public.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bitscore import augsd


def _die(msg: str) -> int:
    print(msg, file=sys.stderr)
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    tt = sub.add_parser("timetable", help="download the current class timetable PDF")
    tt.add_argument("--out", default="augsd-timetable.pdf")
    tt.add_argument("--course", help="print only lines mentioning this course code")

    st = sub.add_parser("seating", help="look up a student ID in a seating PDF")
    st.add_argument("source", help="seating arrangement PDF path or URL")
    st.add_argument("student_id", nargs="?", help="BITS ID; falls back to the one saved by setup")

    args = parser.parse_args()

    if args.command == "timetable":
        try:
            html = augsd.fetch(augsd.DOCUMENTS_PAGE).decode("utf-8", "replace")
        except Exception as exc:
            return _die(f"could not reach the AUGSD site ({exc}). Check your internet and try again.")
        url = augsd.find_timetable_pdf(html)
        if not url:
            print("no timetable PDF found on the AUGSD documents page")
            return 1
        out = Path(args.out)
        try:
            out.write_bytes(augsd.fetch(url))
        except Exception as exc:
            return _die(f"found the timetable link but the download failed ({exc}). Try again.")
        print(f"timetable PDF: {url}")
        print(f"saved to {out.resolve()}")
        if args.course:
            hits = augsd.grep_course(augsd.pdf_text(out), args.course)
            print(f"\n{len(hits)} line(s) for {args.course}:")
            for hit in hits:
                print(f"  {hit}")
        return 0

    if args.command == "seating":
        if args.source.startswith("http"):
            try:
                data = augsd.fetch(args.source)
            except Exception as exc:
                return _die(f"could not download the seating PDF ({exc}). Check the link and your internet.")
            tmp = Path("seating-download.pdf")
            tmp.write_bytes(data)
            path = tmp
        else:
            path = Path(args.source).expanduser()
            if not path.exists():
                return _die(f"no such file: {path}. Save the seating PDF first, then pass its path.")
        student_id = args.student_id
        if not student_id:
            try:
                from bitscore import config as cfg_mod
                student_id = cfg_mod.load_config().get("student_id", "")
            except Exception:
                student_id = ""
            if not student_id:
                return _die("no student ID given and none saved - pass it after the PDF, or run /bits-core:setup")
        try:
            rows = augsd.seating_lookup(augsd.pdf_text(path), student_id)
        except ValueError as exc:
            return _die(str(exc))
        if not rows:
            print(f"no rows found for {student_id}")
            return 1
        for row in rows:
            print(row)
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
