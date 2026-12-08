---
name: setup
description: First-time setup for bits-core. Run this once right after installing. It asks simple questions one at a time and gets your deadlines syncing. Run it again any time to add a source you skipped.
---

Set up bits-core for a student who may know nothing technical. Be warm, go one small step at a time, and never dump jargon. Everything stays on this machine. NEVER ask for their BITS or Nalanda password - campuskit never needs it.

How to run this conversation:

1. Say what this is in one line: "I'll get your deadlines syncing. Three short things, about 3 minutes. Nothing leaves your laptop."
2. Check Python without bothering them: run `python3 --version`. If it is missing or older than 3.9, tell them plainly: "Install Python from python.org first, then run /bits-core:setup again." Stop there.
3. STEP 1 of 3 - Nalanda deadlines (the main one). Ask exactly this, then wait:
   "Open nalanda.bits-pilani.ac.in and sign in like normal. Click Calendar (left side) -> 'Export calendar' at the bottom -> pick 'All events' and 'Recent and next 60 days' -> click 'Get calendar URL'. Copy the link it shows and paste it here."
   - If they get lost, offer the easier fallback: "Or click 'Export' instead of 'Get calendar URL' - it downloads a file ending in .ics. Tell me where it saved (usually Downloads) and I'll use that."
   - The URL contains their personal calendar key. Reassure once: "this link only ever sits in a private file on your laptop."
4. STEP 2 of 3 - timetable/seating ID. Ask: "What's your BITS ID? (like 2025A7PS0001P - used only to find your rows in the public timetable and seating PDFs)". Accept it in any case/spacing; normalize it yourself. If they'd rather not say, skip happily - those commands take the ID each time instead.
5. STEP 3 of 3 - optional extras. Ask once, as a yes/no list: "Want any of these? answer like '1 and 3' or 'no': (1) StudyDeck evals sync, (2) BITS mail evals - needs your Gmail connected to Claude, (3) skip everything else."
   - StudyDeck (only if they picked it): this one is fiddly; say so and offer to skip. If they want it: "Open studydeck.bits-sutechteam.org signed in, press F12, go to Application -> IndexedDB -> firebaseLocalStorageDb -> firebaseLocalStorage, open the record and copy the long value at stsTokenManager.refreshToken. Paste it here. If any of that made no sense, say 'skip' and I'll do it with you another time." Also capture the Firebase apiKey from a securetoken.googleapis.com call in the Network tab if visible; if they can't find it, use the site's public web key from the page's firebase config script.
   - Mail evals: no config needed beyond a Gmail connector; just note it for /bits-core:mail-check.
6. Write the config (only what they gave): run a Python snippet using bitscore.config.save_config so permissions are 600, at ~/.config/campuskit/config.json, timezone Asia/Kolkata unless they say otherwise.
7. Run the first sync: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/sync.py`. Show the result in human terms: "23 deadlines found. Next one: CHEM F213 Compre, Sat 12 Dec, room 1227."
8. Finish with what they can now say, in their words: "Try: 'what do I have tomorrow', 'when is my next compre', 'get me PYQs for thermo'. Your deadlines are also in a calendar file at ~/.local/share/campuskit/deadlines.ics - in Google Calendar: Settings -> Import -> choose that file."

Error handling rules:
- Any script error: read it, fix the cause yourself when possible, and explain in one plain sentence. Never show a raw traceback to the user without a plain sentence on top.
- If Nalanda is down or the URL doesn't work, say the site seems down or the link looks wrong, and offer the .ics-file fallback from step 3.
- Never retry a fetch in a tight loop; twice, then stop and tell them.
