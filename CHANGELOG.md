# Changelog

## Unreleased

- One-time BITS login on the web page: encrypted device-only vault
  (AES-GCM, non-extractable key in IndexedDB), a "fill BITS login"
  bookmarklet that completes Google sign-in for Nalanda / ERP / StudyDeck,
  and a "send this page" bookmarklet that captures any signed-in
  Nalanda/ERP/StudyDeck page (text + PDF/resource links) into local
  storage, where the Claude prompt builder can include it. No server ever
  sees the password or the captures.

- campuskit connector (`worker/`): a stateless MCP server on Cloudflare
  Workers free tier. Friends add it as a custom connector in their own
  Claude (free plan, web + phone) and ask for deadlines, timetable/exam
  dates and PYQ links. Enrollment from the campuskit web page
  ("Connect your Claude" card); personal links are AES-GCM-encrypted and
  the server stores nothing. Includes a plain-text `/brief.txt` fallback
  that needs no Claude at all.
- `scripts/export_timetable_web.py`: exports the live AUGSD timetable PDF
  to per-course files under `docs/data/tt/` for the web page and the
  connector's timetable tool.

## 0.1.0 (2026-12-10)

First public beta.

- `bits-core`: setup, sync, today, mail-check skills; local SQLite store;
  `.ics` export; experimental Moodle web-service support (off by default).
- `bits-study`: study-guide and slides skills; PDF merge/extract helpers.
- Unit tests on fake data for parsing, store, export and Moodle parsing.
