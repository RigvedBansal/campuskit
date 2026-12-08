# Nalanda setup

The easy way is automatic: run `/bits-core:setup`. It opens a browser window,
you sign in once with your BITS Google account, and it captures everything
below by itself.

If you prefer to do it by hand (or the window method fails), there are two
ways to get your deadlines. Start with the calendar export; it needs no
password and covers what most people want.

## Option A: calendar export (recommended)

1. Open Nalanda in a browser and go to **Calendar**.
2. Click **Export calendar** (bottom of the page).
3. Choose "All events" and the longest period offered, then **Get calendar URL**.
4. Paste that URL when `/bits-core:setup` asks, or put it in
   `~/.config/campuskit/config.json`:

```json
{
  "ical_sources": [
    {"name": "nalanda", "url": "https://nalanda.../calendar/export_execute.php?...&preset_what=all&preset_time=custom"}
  ]
}
```

You can also download the `.ics` file instead and use a local path:
`{"name": "nalanda", "path": "~/Downloads/nalanda.ics"}` - re-download it when
you want fresh data.

Tip: most calendar apps can subscribe to the same URL directly, so your phone
calendar stays live without campuskit.

## Option B: Moodle mobile web-service token (experimental)

Nalanda is Moodle, and its mobile API can list upcoming events and course
files. This path is **read-only but untested against the live server**; the
institute has not approved it, so prefer Option A.

If you still want it: the token has to be minted by you, on your machine, with
your own login. campuskit never asks for your password. One way is the
`login/token.php` endpoint Moodle ships with; look up the current Nalanda
docs or ask in the repo issues. Put the token in the config:

```json
{
  "moodle": {
    "base_url": "https://nalanda.bits-pilani.ac.in",
    "token": "your-token-here"
  }
}
```

Then `python3 plugins/bits-core/scripts/sync.py --with-moodle`.

Keep the config file private; the calendar URL and token both identify you.
