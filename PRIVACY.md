# Privacy

campuskit has **no server**. There is nothing to breach but your own machine.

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
