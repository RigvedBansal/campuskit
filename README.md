# campuskit

Claude Code plugins for BITS Pilani students. Sync Nalanda and StudyDeck
deadlines, pull evals out of your BITS mail, fetch the AUGSD timetable and
exam seating, download past-year papers from the library archive, export
everything to your calendar, and build study guides from your own slides and
PYQs.

**Unofficial, student-made project. Not affiliated with, endorsed by, or
approved by BITS Pilani, its administration, or any department.** Use at your
own risk and follow institute rules. See [PRIVACY.md](PRIVACY.md) and
[SECURITY.md](SECURITY.md).

## Get started in 2 minutes

You need [Claude Code](https://code.claude.com/docs/en/setup) and Python 3.9+
(check with `python3 --version` - anything 3.9 or newer works).

Open Claude Code and paste these three lines, one at a time:

```text
/plugin marketplace add RigvedBansal/campuskit
/plugin install bits-core@campuskit
/plugin install bits-study@campuskit
```

Then type `/bits-core:setup` and answer its questions. It asks one thing at a
time, takes about 3 minutes, and never asks for your BITS password.

After that just ask things: "what do I have tomorrow", "when is my next
compre", "get me PYQs for thermo", "check my BITS mail for evals".

Something not working? Paste the error into Claude and it will fix it with
you, or open an
[issue](https://github.com/RigvedBansal/campuskit/issues).

## Plugins

| Plugin | What it does |
| --- | --- |
| `bits-core` | Deadline sync (Nalanda iCal, StudyDeck API), mail evals -> calendar, AUGSD timetable + seating, library PYQs, daily rundown |
| `bits-study` | Study guides and slide decks from your own slides/notes/PYQs |

## Install (details)

The quick-start above covers it. `bits-study` also needs `pypdf` for PDF
work: `pip install -r plugins/bits-study/scripts/requirements.txt`.

## Skills

- `/bits-core:setup` - first-time setup, writes `~/.config/campuskit/config.json`
- `/bits-core:sync` - sync deadlines, regenerate `deadlines.ics`
- `/bits-core:today` - what is due today / this week
- `/bits-core:mail-check` - summarize professor/course mail, spot evals (compre/midsem/quiz) and propose them for your calendar - nothing is added without your yes (needs Gmail connected to Claude; read-only on mail)
- `/bits-core:timetable` - fetch the official AUGSD timetable PDF and answer "when and where is CHEM F214 L1?"
- `/bits-core:seating` - find your exam room and seat from the exam-seating PDF, given your BITS ID
- `/bits-core:pyq` - download past-year papers from the BITS library archive (listing page needs your own sign-in; the PDFs themselves are open)
- `/bits-study:study-guide` - study guide from a folder of your PDFs
- `/bits-study:slides` - deck outline/markdown slides from your notes

Docs: [docs/setup-nalanda.md](docs/setup-nalanda.md),
[docs/setup-augsd-erp.md](docs/setup-augsd-erp.md),
[docs/erp.md](docs/erp.md),
[docs/mess-reminders.md](docs/mess-reminders.md),
[docs/data-flow.md](docs/data-flow.md), [docs/roadmap.md](docs/roadmap.md).

## Connector status (v0.2.0)

| Connector | Status |
| --- | --- |
| AUGSD timetable PDF | Live-tested: real PDF downloaded and parsed (December 2026) |
| AUGSD exam seating | Connector ready (PDF + your BITS ID in, room/seat out); seating PDFs are only published in exam season, so tested on fixtures |
| StudyDeck API | Live-tested: token refresh + read endpoints against the real site |
| BITS library PYQ archive | Live-tested: real paper PDFs downloaded (they are public); the listing page is parsed from a page you save while signed in |
| Nalanda calendar iCal | Export page verified live; parser tested on real-format samples. You export the feed yourself (one paste) |
| Nalanda Moodle WS API | Experimental: works only if your campus enables `mobile_app` |
| BITS mail | Uses your Gmail connector in Claude; propose-and-approve flow, never writes to your mailbox |
| ERP | Docs + manual import only (APEX session dance is not automatable politely). See [docs/erp.md](docs/erp.md) |

Unit tests (34) run on fake data: `python3 -m unittest discover -s tests` in
each plugin. Windows is untested (developed on Linux; paths use `~`).

## Contributing

Issues and PRs welcome. Run the tests and the structural check before
submitting: `python3 scripts/validate.py` and the unittest commands above.
Never commit real student data, tokens, or credentials - tests use fixtures.

## License

MIT. See [LICENSE](LICENSE).
