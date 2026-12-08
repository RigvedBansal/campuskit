# ERP (academic registration portal) — manual import

The BITS ERP runs on Oracle APEX with server-side session state, which makes
reliable unattended automation fragile: every page interaction depends on
session tokens, sessions expire mid-flow, and heavy automated traffic against
a live institutional system is a bad idea. So campuskit v0 does not scrape
ERP. This page is the honest workaround.

## What ERP has that campuskit can use

- Registered courses for the semester (course registration page).
- Midsem/compre marks when released.
- Official timetable cross-check (AUGSD already covers this better).

## Workflow: ask, confirm, import

When you see exam details on ERP yourself, tell Claude:

> Add an eval manually: CHEM F213 Compre on 12 Dec 9:30-12:30, room 1227

Claude stages it as a proposal, the same way mail evals work:

```
python3 plugins/bits-core/scripts/evals.py propose '[{"course":"CHEM F213","eval_type":"Compre","start":"2026-12-12T09:30:00+05:30","end":"2026-12-12T12:30:00+05:30","room":"1227","note":"from ERP"}]'
python3 plugins/bits-core/scripts/evals.py approve
```

## When ERP automation might return

If APEX exposes a stable JSON endpoint on your campus (check the Network tab
while browsing ERP: calls to `wwv_flow.ajax` are the tell), a read-only fetch
of course registration could be added. File an issue if you find one that
responds without the session dance.

**Never** let any script submit forms on ERP. Registration, withdrawal and
grading actions are irreversible and belong to you, in your own browser.
