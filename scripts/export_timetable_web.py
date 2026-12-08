#!/usr/bin/env python3
"""Export the AUGSD class timetable into per-course text files for campuskit web
and the campuskit connector worker.

Fetches the current timetable PDF from the public AUGSD documents page, extracts
its text, groups lines by course code and writes:

    docs/data/tt/manifest.json      {"generated_at", "source_pdf", "courses": {"CHEM F214": "CHEM_F214.txt", ...}}
    docs/data/tt/<COURSE>.txt       the PDF lines mentioning that course, as printed

Run once per semester (and again if AUGSD republishes the timetable):

    python3 scripts/export_timetable_web.py

Needs pypdf (pip install pypdf). AUGSD is public; no sign-in.
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugins" / "bits-core" / "scripts"))

from bitscore import augsd  # noqa: E402

OUT_DIR = ROOT / "docs" / "data" / "tt"
COURSE_RE = re.compile(r"\b([A-Z]{2,5})\s*F\s*(\d{3})\b")


def main() -> int:
    print("fetching the AUGSD documents page...")
    html = augsd.fetch(augsd.DOCUMENTS_PAGE).decode("utf-8", "replace")
    url = augsd.find_timetable_pdf(html)
    if not url:
        print("no timetable PDF found on the AUGSD documents page", file=sys.stderr)
        return 1
    print(f"timetable PDF: {url}")
    data = augsd.fetch(url)

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(data)
        tmp_path = Path(tmp.name)
    text = augsd.pdf_text(tmp_path)
    tmp_path.unlink()

    lines: dict[str, list[str]] = {}
    for raw in text.replace("\f", "\n").split("\n"):
        norm = re.sub(r"\s+", " ", raw).strip()
        if not norm:
            continue
        codes = {f"{m.group(1)} F{m.group(2)}" for m in COURSE_RE.finditer(norm.upper())}
        for code in codes:
            if norm not in lines.setdefault(code, []):
                lines[code].append(norm)

    if not lines:
        print("no course lines found in the PDF - has its format changed?", file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.txt"):
        old.unlink()
    courses = {}
    for code, hits in sorted(lines.items()):
        fname = code.replace(" ", "_") + ".txt"
        (OUT_DIR / fname).write_text("\n".join(hits) + "\n", encoding="utf-8")
        courses[code] = fname

    manifest = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "source_pdf": url,
        "courses": courses,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(courses)} course files to {OUT_DIR.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
