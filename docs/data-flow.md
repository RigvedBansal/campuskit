# Data flow

Where everything goes, in one picture:

```
Nalanda calendar export URL  --(HTTPS GET, read-only)-->  sync.py
                                                              |
                                        +---------------------+---------------------+
                                        |                                           |
                        ~/.local/share/campuskit/bits.db      ~/.local/share/campuskit/deadlines.ics
                                        |                                           |
                                  today.py (rundown)                     your calendar app
```

- Config (calendar URL, optional Moodle token, timezone):
  `~/.config/campuskit/config.json`, permissions 600.
- Nothing is sent anywhere except the Nalanda URLs you configured.
- Claude (the model) sees only what a skill prints into the chat, same as any
  other Claude Code session.
- `bits-study` reads only the local folders you point it at.
