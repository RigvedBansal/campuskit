"""BITS Library question-paper repository (library.bits-pilani.ac.in).

Facts learned live on 2026-12-08:
  - The paper PDFs themselves are public: /back/backend-media/papers/<COURSE>/<YEAR>/<Semester>/<file>.pdf
  - The course listing page (/me/pyq/<Campus>/<COURSE>) needs the student's BITS sign-in.

So the flow is: the student opens the course page in their own browser (signed
in), saves it (Ctrl+S, "Webpage, HTML Only") or copies the page source, and the
connector parses the paper links out of that HTML and downloads the PDFs.
Nothing is stored anywhere but the local disk.
"""
from __future__ import annotations

import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE_URL = "https://library.bits-pilani.ac.in"
USER_AGENT = "campuskit/0.1 (student tool; read-only)"
MEDIA_RE = re.compile(r"/back/backend-media/papers/([^/]+)/(\d{4})/([^/]+)/([^/?]+\.pdf)", re.I)


class _AnchorParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.papers: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        for key, value in attrs:
            if key == "href" and value and MEDIA_RE.search(value):
                self.papers.append(value)


def parse_paper_links(html: str, base: str = BASE_URL) -> list[dict]:
    """Extract paper entries from a saved course-listing page."""
    parser = _AnchorParser()
    parser.feed(html)
    seen, out = set(), []
    for href in parser.papers:
        m = MEDIA_RE.search(href)
        course = urllib.parse.unquote(m.group(1))
        year, semester, filename = m.group(2), m.group(3), urllib.parse.unquote(m.group(4))
        if "mid_semester" in filename.lower():
            exam_type = "Midsem"
        elif "comprehensive" in filename.lower():
            exam_type = "Compre"
        else:
            exam_type = "Other"
        url = urllib.parse.urljoin(base, href)
        if url in seen:
            continue
        seen.add(url)
        out.append(
            {
                "course": course,
                "year": int(year),
                "semester": semester,
                "exam_type": exam_type,
                "filename": filename,
                "url": url,
            }
        )
    out.sort(key=lambda p: (p["year"], p["exam_type"]), reverse=True)
    return out


def download(url: str, out_dir: Path, timeout: int = 60) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
    target = out_dir / name
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        target.write_bytes(resp.read())
    return target
