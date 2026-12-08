---
name: setup
description: First-time setup for bits-core. Run this once right after installing. One BITS Google sign-in in a browser window, then everything else is automatic. Run it again any time to redo a source.
---

Set up bits-core for a student who may know nothing technical. Be warm, go one small step at a time, and never dump jargon. Everything stays on this machine. NEVER ask for their BITS, Nalanda or Google password - sign-in happens only in the browser window that opens, and campuskit never sees it.

How to run this conversation:

1. Say what happens, in two lines: "I'll set everything up. A browser window will open - sign in there once with your BITS Google account, and I'll do the rest myself. I never see your password. Takes about 3 minutes."
2. Check Python without bothering them: run `python3 --version`. If it is missing or older than 3.9, tell them plainly: "Install Python from python.org first, then run /bits-core:setup again." Stop there.
3. Run the automatic setup with a long timeout (it waits for their sign-in): `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/onboard.py` (timeout 600000 ms).
   - If it exits with NEEDS_PLAYWRIGHT (code 3): run `python3 -m pip install --user playwright` and retry. If pip is missing, tell them to install Python from python.org and stop.
   - If it exits with NEEDS_BROWSER (code 4): run `python3 -m playwright install chromium` and retry.
   - While it runs, it prints what it is waiting for - relay those lines as they come ("it is waiting for you to finish signing in").
   - When it finishes it prints a CAMPUSKIT_RESULT line. If Nalanda failed twice or they say the window method is not working, switch to the manual fallback in step 6.
4. Ask the one remaining question: "Last thing - what's your BITS ID? (like 2025A7PS0001P - only used to find your row in the public timetable and seating PDFs)". Then run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/onboard.py set-id <ID>`. If they'd rather not say, skip happily.
5. Run the first sync: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/sync.py`. Show the result in human terms: "23 deadlines found. Next one: CHEM F213 Compre, Sat 12 Dec." Then offer the calendar import once: "Want these inside Google Calendar too? Say yes and I'll put them there." On a yes, run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/onboard.py import-calendar` (timeout 300000 ms); if it cannot finish, give them the manual way: Google Calendar -> Settings -> Import & export -> Import -> choose ~/.local/share/campuskit/deadlines.ics.
6. Manual fallback (only if step 3 failed): ask them to paste the Nalanda calendar URL: "Open nalanda.bits-pilani.ac.in signed in -> Calendar (left side) -> 'Export calendar' at the bottom -> 'All events' and 'Recent and next 60 days' -> 'Get calendar URL' -> copy the link here." Then run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/onboard.py manual --nalanda-url "<paste>"`. If they get lost, offer: "Or click 'Export' instead - it downloads a file ending in .ics. Tell me where it saved and I'll use that" (then `manual --nalanda-ics <path>`). StudyDeck manual capture (optional, fiddly - offer to skip): signed in on studydeck.bits-sutechteam.org, F12 -> Application -> IndexedDB -> firebaseLocalStorageDb -> firebaseLocalStorage -> copy the long stsTokenManager.refreshToken value, then `manual --sd-refresh "<token>" --sd-apikey "<key>"` (the key is in the site's firebase config script).
7. Finish with what they can now say, in plain words: "Try: 'what do I have tomorrow', 'when is my next compre', 'get me PYQs for thermo', 'check my BITS mail for evals'."

Error handling rules:
- Any script error: read it, fix the cause yourself when possible, and explain in one plain sentence. Never show a raw traceback without a plain sentence on top.
- If Nalanda is down, say the site seems down and suggest trying again later, or use the manual fallback.
- Never retry a fetch in a tight loop; twice, then stop and tell them.
