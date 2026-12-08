---
name: setup
description: First-time setup for bits-core - connect Nalanda calendar exports and write the local config. Run this once before sync or today.
---

Set up bits-core on this machine. Everything stays local; never ask the user for their BITS password.

Steps:

1. Check Python: `python3 --version` (3.9+ needed; the scripts are stdlib-only).
2. Explain the config location: `~/.config/campuskit/config.json` (created with permissions 600).
3. Walk the user through getting their Nalanda calendar export URL:
   - Nalanda -> Calendar -> Export calendar -> choose "all events" and a long period -> "Get calendar URL".
   - Ask the user to paste that URL. It contains their own calendar key; it is stored only in the local config file.
   - Alternatively they can download the .ics file and give a local path instead.
4. Ask for their timezone (default Asia/Kolkata).
5. Optional, StudyDeck evals sync: the user captures their own StudyDeck refresh token once:
   - Open studydeck.bits-sutechteam.org and sign in, then open DevTools (F12)
   - Application tab -> IndexedDB -> firebaseLocalStorageDb -> firebaseLocalStorage
   - open the record, copy the value at stsTokenManager.refreshToken
   - also copy the Firebase apiKey visible in any securetoken.googleapis.com request in the Network tab (public site key, not a secret)
   Paste both into the config's "studydeck" section. Tokens never leave the machine.
6. Optional, advanced: a read-only Moodle mobile web-service token enables the experimental live file list. Point to docs/setup-nalanda.md and skip this if the user is unsure.
7. Write the config by running a small Python snippet that uses bitscore.config.save_config, or create the JSON by hand and chmod 600.
8. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/sync.py` to do the first sync and confirm the event count.
9. Tell the user what got stored where (SQLite db and deadlines.ics under ~/.local/share/campuskit/) and that they can add deadlines.ics to Google Calendar as an imported calendar.

Rules:
- Never ask for or store the user's BITS/Nalanda password.
- All access is read-only. If any step would write to Nalanda, stop and tell the user.
