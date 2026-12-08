# Privacy

campuskit is local-first: the plugins and the web page have **no server** and
send nothing anywhere you did not choose. The one exception is the optional
Claude connector, which uses a small stateless server - see its section
below.

- All data (config, deadlines database, `.ics` export) lives on your machine:
  `~/.config/campuskit/` and `~/.local/share/campuskit/`.
- The scripts make network requests only to the URLs you configure
  (your Nalanda calendar export URL, and optionally Nalanda's web service).
- Your Nalanda calendar URL, StudyDeck session token and any Moodle token
  are stored only in the local config file (permissions 600). campuskit
  never asks for your BITS password.
- The setup browser (`onboard.py`) keeps its sign-in session in a normal
  browser profile on your machine (`~/.local/share/campuskit/browser-profile/`),
  like any browser does. Sign-in happens only on Google/Nalanda's own pages;
  campuskit never reads what you type there. Delete that folder to sign out
  everywhere.
- Anything you ask Claude to read or summarize (deadlines, mail, slide text)
  is processed by Anthropic under your own Claude plan's terms, like anything
  else you do in Claude Code. campuskit itself sends nothing anywhere else.
- No analytics, no tracking, no phone-home.

To remove everything: uninstall the plugins, then delete
`~/.config/campuskit/` and `~/.local/share/campuskit/`.

## campuskit web (the browser version)

The web version at https://rigvedbansal.github.io/campuskit/ also has no
server. Everything runs in your browser.

- Your Nalanda feed URL and BITS ID live only in your browser's local
  storage on your device.
- The bookmarklets read only the page you click them on (Nalanda or
  StudyDeck, while you are signed in) and hand the result to the
  campuskit tab. They send nothing anywhere else.
- If you press "Add to Google Calendar", Google fetches your Nalanda
  feed on its own schedule to keep the calendar synced. That is the one
  place your feed URL goes, and only because you chose it.
- AUGSD PDFs you drop on the page are read on your machine and never
  uploaded.
- To remove everything: clear the site's data in your browser and delete
  the two bookmarks.

## campuskit connector (the optional Claude connector)

The "Connect your Claude" card is the one campuskit feature with a server:
a small Cloudflare Worker (`worker/` in this repo) that lets your own Claude
(free plan, web or phone) read your Nalanda deadlines when you ask.

- **It stores nothing.** No database, no logs with your data (request logging
  is disabled). Your Nalanda feed credentials travel AES-GCM-encrypted inside
  your personal connector URL; the Worker decrypts them in memory, fetches
  your feed, and forgets.
- **Your connector URL is the credential.** Anyone holding it can read your
  Nalanda calendar (nothing else - the feed is read-only). Do not share it.
  If it leaks, remove the connector in Claude and make a fresh link; the
  maintainer can also rotate the server key, which invalidates every link at
  once.
- **Who sees your Nalanda link:** the campuskit Worker (transiently) and
  Anthropic (Claude calls the Worker through Anthropic's cloud). Same as
  before, Google sees it if you use the calendar subscribe button.
- **What the tools can do:** read your feed, read the public AUGSD timetable
  extract, and hand back links (PYQ library, Google Calendar add-event). They
  cannot write anywhere, send mail, or act on their own - Claude only calls
  them when you ask, and asks your permission per tool unless you choose
  "always allow".
- **BITS ID (optional):** if you enroll with it, it travels inside the same
  encrypted URL and is used only for exam-seating lookups.
- To remove everything: remove the connector in Claude and clear the site's
  data in your browser. Nothing remains on the server, because nothing is
  stored.

## BITS login vault and sign-in helper (web)

- **Optional.** The web page works without it; it only exists so you do not
  have to retype your BITS password on Google's sign-in screens.
- **Where it lives:** only in your browser. The password is encrypted with
  AES-GCM; the key is generated on your device and stored in IndexedDB as
  non-extractable, so it cannot be exported even by the page itself. The
  encrypted blob sits in localStorage. Nothing is transmitted: the sign-in
  helper bookmark hands the password directly from a campuskit window on
  your machine into the Google sign-in form you are looking at, over
  `postMessage`, targeted only at `accounts.google.com`.
- **What it cannot protect against:** anyone with access to your unlocked
  device and browser profile. "Forget login" on the page deletes it.
- **Page captures ("send this page"):** snapshots you grab from Nalanda,
  ERP or StudyDeck stay in localStorage on your device and are only ever
  read into a Claude prompt when you press copy/send yourself. The
  connector server never sees them; it cannot read behind-login data at
  all.
