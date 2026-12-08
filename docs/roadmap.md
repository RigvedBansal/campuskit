# Roadmap

Rough order, no promises:

1. Beta feedback from the first students (install friction, wrong times,
   missed deadlines).
2. Verify the Moodle web-service path against live Nalanda, or delete it.
3. Timetable import from an ERP-exported file (manual export, parsed import).
4. Optional local MCP server so other AI apps can read the same store.
5. Connector v1.1: a merged calendar feed (Nalanda + exam dates) at
   `/u/<token>/cal.ics`, and exam-season seating lookups from Cloudflare KV
   (never in the public repo).
6. Connector hardening: accept MCP calls only from Anthropic's published IP
   range once logs confirm it, and OAuth (workers-oauth-provider) before any
   feature that touches a full account.
7. Google Calendar two-way sync - only if it can be done without storing
   anyone's tokens on a server.

Not planned: central storage of student data (the connector stays stateless),
scraping ERP with passwords.
