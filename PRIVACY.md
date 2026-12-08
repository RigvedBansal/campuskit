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
