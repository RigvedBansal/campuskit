"""First-run onboarding helpers: one BITS Google sign-in, then automatic.

The browser-driving half lives in scripts/onboard.py (it needs Playwright).
This module holds the pure, testable pieces: HTML/JS extraction, ID
validation and config merging.
"""
from __future__ import annotations

import html as html_mod
import re

from .augsd import ID_RE

NALANDA_BASE = "https://nalanda.bits-pilani.ac.in"
STUDYDECK_BASE = "https://studydeck.bits-sutechteam.org"

# Matches a Moodle calendar export URL inside page HTML (attributes, inputs,
# or plain text). &amp; is unescaped before use.
EXPORT_URL_RE = re.compile(
    r"https://[^\s\"'<>\\]+/calendar/export_execute\.php[^\s\"'<>\\]*"
)

# Firebase web config in a site's JS: apiKey: "AIza..." (the public web key,
# visible to any visitor; not a secret).
API_KEY_RE = re.compile(r"""apiKey["']?\s*[:=]\s*["']([A-Za-z0-9_\-]{20,})["']""")


def extract_export_url(page_html: str) -> str | None:
    """Find a Moodle calendar export URL in rendered page HTML."""
    match = EXPORT_URL_RE.search(page_html)
    if not match:
        return None
    return html_mod.unescape(match.group(0))


def extract_api_key(page_html_or_js: str) -> str | None:
    """Find a Firebase web apiKey in page source or a script body."""
    match = API_KEY_RE.search(page_html_or_js)
    return match.group(1) if match else None


def normalize_student_id(raw: str) -> str:
    """Normalize and validate a BITS ID ('2025b2ad1253p ' -> '2025B2AD1253P')."""
    sid = re.sub(r"\s+", "", raw).upper()
    if not ID_RE.match(sid):
        raise ValueError(f"'{raw}' does not look like a BITS student ID (e.g. 2025A7PS0001P)")
    return sid


def update_config(
    cfg: dict,
    *,
    nalanda_url: str | None = None,
    nalanda_ics: str | None = None,
    studydeck: dict | None = None,
    student_id: str | None = None,
) -> dict:
    """Merge onboarding results into a loaded config dict (does not save)."""
    if nalanda_url or nalanda_ics:
        entry = {"name": "nalanda"}
        if nalanda_url:
            entry["url"] = nalanda_url
        else:
            entry["path"] = nalanda_ics
        sources = [s for s in cfg.get("ical_sources", []) if s.get("name") != "nalanda"]
        sources.insert(0, entry)
        cfg["ical_sources"] = sources
    if studydeck:
        cfg.setdefault("studydeck", {})
        cfg["studydeck"].update({k: v for k, v in studydeck.items() if v})
    if student_id:
        cfg["student_id"] = student_id
    return cfg


# JavaScript run inside the StudyDeck tab to read Firebase's own stored
# session from IndexedDB - exactly where the site's JS keeps it.
FIREBASE_TOKEN_JS = """
async () => {
  const openDb = (name) => new Promise((res, rej) => {
    const req = indexedDB.open(name);
    req.onsuccess = () => res(req.result);
    req.onerror = () => rej(req.error);
    req.onblocked = () => rej(new Error('blocked'));
  });
  let db;
  try { db = await openDb('firebaseLocalStorageDb'); } catch (e) { return null; }
  if (![...db.objectStoreNames].includes('firebaseLocalStorage')) return null;
  const tx = db.transaction('firebaseLocalStorage', 'readonly');
  const store = tx.objectStore('firebaseLocalStorage');
  const rows = await new Promise((res, rej) => {
    const g = store.getAll();
    g.onsuccess = () => res(g.result);
    g.onerror = () => rej(g.error);
  });
  for (const row of rows || []) {
    const v = row && (row.value !== undefined ? row.value : row);
    if (v && v.stsTokenManager && v.stsTokenManager.refreshToken) {
      return { refresh_token: v.stsTokenManager.refreshToken, api_key: v.apiKey || '' };
    }
  }
  return null;
}
"""
