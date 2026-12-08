# ERP and AUGSD exports (manual)

campuskit does not automate ERP or AUGSD. Portal automation against these
systems is riskier (sessions, 2FA, institute rules), so v0 keeps it manual.
These steps worked in late 2026; the portals change, so treat them as a
starting point and fix the doc with a PR when they move.

- **Timetable**: ERP -> your registered courses / timetable view -> download
  or screenshot. Add recurring classes to your own calendar once per semester;
  they rarely change.
- **AUGSD**: exam schedule is published as a PDF/notice each semester. Save it
  next to your slides so `/bits-study:study-guide` can read the dates.
- **Grades/marks**: check ERP directly. campuskit deliberately does not touch
  grade data.

If you want automation here later, open an issue and describe exactly which
page and which export button you use - that keeps it maintainable.
