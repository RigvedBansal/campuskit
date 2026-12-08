"""AUGSD (academic.bits-pilani.ac.in) helpers: class timetable PDF + exam seating lookup.

The AUGSD site is public - no sign-in. The class timetable is published as a
PDF linked from the "Important Documents" page. Exam seating arrangements are
published as PDFs during exam season; the lookup filters one by student ID.

PDF text extraction needs pypdf (optional): pip install pypdf
"""
from __future__ import annotations

import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE_URL = "https://academic.bits-pilani.ac.in"
DOCUMENTS_PAGE = f"{BASE_URL}/Institute_Important_Documents.aspx"
USER_AGENT = "campuskit/0.1 (student tool; read-only)"

ID_RE = re.compile(r"\b20\d{2}[A-Z0-9]{2,4}(?:PS|AD|AA|A[0-9]|B[0-9])\d{3,4}[A-Z]\b|\b20\d{2}[A-Z][A-Z0-9]{5,7}\d{4}[A-Z]\b")


class _LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            for key, value in attrs:
                if key == "href" and value:
                    self.links.append(value)


def fetch(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def find_timetable_pdf(html: str, page_url: str = DOCUMENTS_PAGE) -> str | None:
    """Return the absolute URL of the newest class-timetable PDF on the documents page."""
    parser = _LinkParser()
    parser.feed(html)
    candidates = [h for h in parser.links if "Downloads/Time-Table/" in h and h.lower().endswith(".pdf")]
    if not candidates:
        return None
    # page lists the current one first; hrefs can be relative ("../Downloads/...")
    return urllib.parse.urljoin(page_url, candidates[0])


def pdf_text(pdf_path: Path) -> str:
    """Extract text from a PDF. Needs pypdf; pages separated by form feeds."""
    try:
        from pypdf import PdfReader
    except ImportError:
        raise SystemExit("pypdf is not installed. Run: pip install pypdf")
    reader = PdfReader(str(pdf_path))
    return "\f".join((page.extract_text() or "") for page in reader.pages)


def grep_course(pdf_text: str, course_code: str) -> list[str]:
    """Lines from a timetable PDF that mention a course code (e.g. 'CHEM F214')."""
    code = course_code.strip().upper()
    hits = []
    for line in pdf_text.replace("\f", "\n").split("\n"):
        norm = re.sub(r"\s+", " ", line).strip().upper()
        if code in norm:
            hits.append(norm)
    return hits


def seating_lookup(pdf_text: str, student_id: str) -> list[str]:
    """Rows of a seating-arrangement PDF that belong to one student ID.

    Format-tolerant: returns every line containing the ID, plus any wrapped
    continuation around it. Works across the table layouts BITS has used.
    """
    sid = student_id.strip().upper()
    if not ID_RE.match(sid):
        raise ValueError(f"'{student_id}' does not look like a BITS student ID")
    lines = [re.sub(r"\s+", " ", l).strip() for l in pdf_text.replace("\f", "\n").split("\n")]
    out = []
    for i, line in enumerate(lines):
        if sid in line.upper():
            out.append(line)
            # wrapped continuation: next line that has content but no ID
            if i + 1 < len(lines) and lines[i + 1] and not ID_RE.search(lines[i + 1].upper()):
                out.append(lines[i + 1])
    return out
