---
name: seating
description: Look up exam seating (room, seat) by student ID from the AUGSD seating arrangement PDF.
---

Find the user's exam seating.

1. Ask for the seating arrangement PDF if the user has it (URL or downloaded file). During exam season AUGSD/Nalanda publish it; if the user does not have it, check the AUGSD documents page and Nalanda announcements for the link.
2. Check the config first: if setup already saved their ID, run the lookup without asking: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/augsd.py seating <pdf-or-url>`. Only if that reports no saved ID, ask for their student ID (format like 2025A7PS0000P) and pass it after the PDF. Never hardcode an ID.
3. Present the matching rows plainly: room, seat, date/session as shown. If the output looks garbled (PDF table extraction), open the PDF text around the match and reconstruct the row; say when you are unsure.
4. Offer to add the exam with its room to their rundown (via /bits-core:sync sources or the evals flow).

Never fetch seating with anyone else's ID, and never store IDs in the repo or logs.
