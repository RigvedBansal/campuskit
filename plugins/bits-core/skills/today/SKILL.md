---
name: today
description: Daily rundown - what is due today, tomorrow and the next week, from the synced Nalanda deadlines.
---

Give the user their rundown.

1. Run: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/today.py` (optionally `--days N`).
2. Present the output as a short, skimmable summary: today first, then tomorrow, then the rest of the week. Keep event titles and rooms exactly as they appear.
3. If the store is empty, tell the user to run /bits-core:setup or /bits-core:sync first.
4. If the last sync was more than a day ago, suggest running /bits-core:sync. Check file mtimes under ~/.local/share/campuskit/ rather than guessing.

Add nothing that is not in the script output or the user's calendar - do not invent deadlines.
