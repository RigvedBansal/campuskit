#!/usr/bin/env python3
"""Merge slide/PYQ PDFs and extract their text for study-guide work.

Usage:
    python3 pdf_tools.py merge out.pdf in1.pdf in2.pdf ...
    python3 pdf_tools.py extract in.pdf [out.txt]

Requires pypdf (pip install -r requirements.txt). Scanned PDFs yield no text;
run OCR on them first (e.g. ocrmypdf) and point this at the OCR'd copy.
"""
from __future__ import annotations

import sys
from pathlib import Path


def _require_pypdf():
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        sys.exit("pypdf is not installed. Run: pip install -r requirements.txt")
    return PdfReader, PdfWriter


def merge_pdfs(inputs: list[Path], output: Path) -> int:
    """Merge input PDFs into output. Returns the page count."""
    PdfReader, PdfWriter = _require_pypdf()
    writer = PdfWriter()
    for path in inputs:
        reader = PdfReader(str(path))
        for page in reader.pages:
            writer.add_page(page)
    output.parent.mkdir(parents=True, exist_ok=True)
    with open(output, "wb") as fh:
        writer.write(fh)
    return len(writer.pages)


def extract_text(path: Path) -> str:
    """Extract the text of every page, separated by form feeds."""
    PdfReader, _ = _require_pypdf()
    reader = PdfReader(str(path))
    pages = [(page.extract_text() or "") for page in reader.pages]
    return "\f".join(pages)


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    command = argv[1]
    if command == "merge":
        output = Path(argv[2])
        inputs = [Path(a) for a in argv[3:]]
        if not inputs:
            print("merge needs at least one input PDF")
            return 2
        for path in inputs:
            if not path.exists():
                sys.exit(f"not found: {path}")
        pages = merge_pdfs(inputs, output)
        print(f"merged {len(inputs)} PDFs ({pages} pages) into {output}")
        return 0
    if command == "extract":
        text = extract_text(Path(argv[2]))
        if len(argv) > 3:
            Path(argv[3]).write_text(text, encoding="utf-8")
            print(f"wrote {len(text)} chars to {argv[3]}")
        else:
            print(text)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
