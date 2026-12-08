---
name: sync
description: Sync Nalanda deadlines into the local store and regenerate the deadlines.ics calendar export.
---

Sync the user's deadline sources.

1. Run: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/sync.py`
2. Report what changed: how many events per source, where the .ics export was written.
3. If a source fails (network, expired calendar URL, moved file), show the error and tell the user how to refresh it (docs/setup-nalanda.md). Do not retry more than twice.
4. If the user has a Moodle token configured and asks for the live upcoming-events check, run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/sync.py --with-moodle` and report the count. Mention this path is experimental.

Remind the user they can re-import deadlines.ics into their calendar app, or subscribe to the Nalanda calendar URL directly for live updates.
