---
name: pyq
description: Download previous-year question papers for a course from the BITS Library repository.
---

Get PYQs from the BITS Library question-paper repo.

1. Ask which course (e.g. CHEM F214) and campus (default Pilani).
2. The listing page needs the user's own BITS sign-in, so have them open
   `https://library.bits-pilani.ac.in/me/pyq/Pilani/<COURSE CODE>` (space-encoded, e.g. CHEM%20F214)
   in their browser, save the page (Ctrl+S -> "Webpage, HTML Only"), and tell you where it is.
3. List what was found: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/pyq.py list <saved.html>`
4. Download: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/pyq.py download <saved.html> --out <folder> --since 2022`
   The PDF downloads are public; if a download fails on a TLS error the library site's certificate
   chain is the usual cause - retry or download that one in the browser.
5. Offer to feed the folder into /bits-study:study-guide.

Never ask for the user's BITS password; the saved-page flow avoids it entirely.
