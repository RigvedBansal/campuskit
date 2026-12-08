#!/usr/bin/env python3
"""List and download previous-year question papers from the BITS Library repo.

Usage:
    python3 pyq.py list <saved-course-page.html>
    python3 pyq.py download <saved-course-page.html> [--out pyqs/] [--exam midsem|compre] [--since 2022]

Get <saved-course-page.html> by opening the course page on
library.bits-pilani.ac.in (signed in) and saving it as HTML. The paper PDFs
themselves are public - no sign-in needed for the downloads.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bitscore import library


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("list", "download"):
        p = sub.add_parser(name)
        p.add_argument("html", help="saved course-listing page (HTML)")
        if name == "download":
            p.add_argument("--out", default="pyqs")
            p.add_argument("--exam", choices=["midsem", "compre", "other"])
            p.add_argument("--since", type=int, default=0)
    args = parser.parse_args()

    html_path = Path(args.html).expanduser()
    if not html_path.exists():
        print(f"no such file: {html_path}", file=sys.stderr)
        print("Open the course page on library.bits-pilani.ac.in while signed in, "
              "save it (Ctrl+S, 'Webpage, HTML only'), and pass that file here.", file=sys.stderr)
        return 1
    html = html_path.read_text(encoding="utf-8", errors="replace")
    papers = library.parse_paper_links(html)
    if not papers:
        print("no paper links found - is this a saved course page from library.bits-pilani.ac.in?")
        return 1

    if args.command == "list":
        for p in papers:
            print(f"{p['year']} {p['semester']:<7} {p['exam_type']:<7} {p['filename']}")
        print(f"\n{len(papers)} papers")
        return 0

    selected = papers
    if args.exam:
        selected = [p for p in selected if p["exam_type"].lower() == args.exam]
    if args.since:
        selected = [p for p in selected if p["year"] >= args.since]
    out_dir = Path(args.out).expanduser()
    for p in selected:
        target = library.download(p["url"], out_dir)
        print(f"saved {target}")
    print(f"\n{len(selected)} papers in {out_dir.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
