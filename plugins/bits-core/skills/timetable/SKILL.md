---
name: timetable
description: Get the current AUGSD class timetable PDF and pull out the user's courses. No sign-in needed.
---

Fetch the class timetable from AUGSD (academic.bits-pilani.ac.in, public).

1. Run: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/augsd.py timetable --out ~/augsd-timetable.pdf`
   (needs `pip install pypdf` for text extraction; the download itself works without it)
2. Ask the user for their course codes if not known (e.g. CHEM F214).
3. For each course: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/augsd.py timetable --out ~/augsd-timetable.pdf --course "CHEM F214"` and read the matching lines.
4. The timetable PDF is a big grid; grep output gives raw lines. Read the PDF text around those lines to work out day, hour and room, and present a clean weekly table to the user. If a line is ambiguous, say so instead of guessing.
5. Offer to add the classes as recurring events to the user's calendar app (or to deadlines.ics via sync). Never write to any BITS system.

If the download fails, the AUGSD page layout may have changed - check https://academic.bits-pilani.ac.in/Institute_Important_Documents.aspx manually and report it.
