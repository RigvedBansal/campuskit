# campuskit

Claude Code plugins for BITS Pilani students. Sync Nalanda deadlines, export
them to your calendar, get a daily rundown, and build study guides from your
own slides and PYQs.

**Unofficial, student-made project. Not affiliated with, endorsed by, or
approved by BITS Pilani, its administration, or any department.** Use at your
own risk and follow institute rules. See [PRIVACY.md](PRIVACY.md) and
[SECURITY.md](SECURITY.md).

## Plugins

| Plugin | What it does |
| --- | --- |
| `bits-core` | Nalanda deadline sync (iCal), `.ics` calendar export, daily rundown, professor-mail check |
| `bits-study` | Study guides and slide decks from your own slides/notes/PYQs |

## Install

```text
/plugin marketplace add <owner>/campuskit
/plugin install bits-core@campuskit
/plugin install bits-study@campuskit
```

Then run `/bits-core:setup` once. Needs Python 3.9+ (scripts are standard
library only). `bits-study` needs `pypdf` for PDF work:
`pip install -r plugins/bits-study/scripts/requirements.txt`.

## Skills

- `/bits-core:setup` - first-time setup, writes `~/.config/campuskit/config.json`
- `/bits-core:sync` - sync deadlines, regenerate `deadlines.ics`
- `/bits-core:today` - what is due today / this week
- `/bits-core:mail-check` - summarize professor/course mail (needs Gmail connected to Claude; read-only)
- `/bits-study:study-guide` - study guide from a folder of your PDFs
- `/bits-study:slides` - deck outline/markdown slides from your notes

Docs: [docs/setup-nalanda.md](docs/setup-nalanda.md),
[docs/setup-augsd-erp.md](docs/setup-augsd-erp.md),
[docs/mess-reminders.md](docs/mess-reminders.md),
[docs/data-flow.md](docs/data-flow.md), [docs/roadmap.md](docs/roadmap.md).

## What is tested and what is not (v0.1.0)

Tested, with unit tests on fake data (`python3 -m unittest discover -s tests`
in each plugin):

- iCal parsing (timezones, UTC, all-day events, folded lines, escaped text)
- `.ics` export round-trip
- SQLite store (upserts, date-range queries)
- Moodle response parsing (upcoming events, course file lists)
- PDF merge/extract (skipped if `pypdf` is missing)

Not tested yet - plain truth:

- Live calls against the real Nalanda server (the Moodle web-service path is
  marked experimental and off by default)
- ERP/AUGSD: docs only, no automation, and the portal may have changed
- Windows machines (developed and tested on Linux; paths use `~`)
- `mail-check` end-to-end (needs your own Gmail connector in Claude)

## Contributing

Issues and PRs welcome. Run the tests and the structural check before
submitting: `python3 scripts/validate.py` and the unittest commands above.
Never commit real student data, tokens, or credentials - tests use fixtures.

## License

MIT. See [LICENSE](LICENSE).
