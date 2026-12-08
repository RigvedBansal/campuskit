"""Edge cases: empty payloads, bad IDs, expired-token errors, timezones."""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore import augsd, icalparse, library, mail_evals, studydeck
from bitscore.db import Store
from bitscore.icswrite import write_ics

FIXTURES = Path(__file__).parent / "fixtures"


class TestEmptyPayloads(unittest.TestCase):
    def test_studydeck_empty_and_garbage(self):
        self.assertEqual(studydeck.parse_evals([]), [])
        self.assertEqual(studydeck.parse_evals({}), [])
        # tolerant of garbage: a bare string / None yields no events, not a crash
        self.assertEqual(studydeck.parse_evals("not a dict or list"), [])
        self.assertEqual(studydeck.parse_evals(None), [])
        # list entries missing a start time are skipped
        self.assertEqual(studydeck.parse_evals([{"course": {"course_id": "X F101"}}]), [])

    def test_library_empty_page(self):
        papers = library.parse_paper_links("<html><body>nothing here</body></html>", "CHEM F213")
        self.assertEqual(papers, [])

    def test_moodle_empty(self):
        from bitscore import moodle
        self.assertEqual(moodle.parse_upcoming({"events": []}), [])


class TestBadInputs(unittest.TestCase):
    def test_seating_id_no_match(self):
        rows = ["2025A7PS0001P  CHEM F213  1227  A-14",
                "2025B1AA1001P  MATH F211  6201  B-02"]
        self.assertEqual(augsd.seating_lookup("\n".join(rows), "2025A7PS0001P"), ["2025A7PS0001P CHEM F213 1227 A-14"])  # rows whitespace-normalized
        # a well-formed but absent ID matches nothing
        self.assertEqual(augsd.seating_lookup("\n".join(rows), "2025A7PS9999P"), [])
        self.assertEqual(augsd.seating_lookup("", "2025A7PS0001P"), [])
        # malformed IDs are rejected with a clear error, not a silent empty result
        for bad in ("2025ZZZZ9999X", "garbage", ""):
            with self.assertRaises(ValueError):
                augsd.seating_lookup("\n".join(rows), bad)


class TestTimezones(unittest.TestCase):
    def test_utc_to_ist_roundtrip(self):
        ics = "\r\n".join([
            "BEGIN:VCALENDAR", "BEGIN:VEVENT",
            "UID:t1", "DTSTART:20261212T040000Z", "DTEND:20261212T070000Z",
            "SUMMARY:Test", "END:VEVENT", "END:VCALENDAR",
        ])
        ev = icalparse.parse_ics(ics)[0]
        self.assertEqual(ev.start, datetime(2026, 12, 12, 4, 0, tzinfo=timezone.utc))
        ist = ev.start.astimezone(timezone(timedelta(hours=5, minutes=30)))
        self.assertEqual(ist.strftime("%H:%M"), "09:30")

    def test_ics_roundtrip_midnight_boundary(self):
        ev = icalparse.CalEvent(
            uid="b1", summary="Late event",
            start=datetime(2026, 12, 12, 23, 30, tzinfo=timezone(timedelta(hours=5, minutes=30))),
            end=None, all_day=False, description="", location="")
        out = icalparse.parse_ics(write_ics([ev]))[0]
        self.assertEqual(out.start, ev.start)


class TestStoreDedupe(unittest.TestCase):
    def test_double_approve_no_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "p.json"
            item = {"course": "X F101", "eval_type": "Quiz", "start": "2026-12-15T10:00:00+05:30"}
            mail_evals.propose(path, [item])
            ev1 = mail_evals.approve(path)
            self.assertEqual(mail_evals.approve(path), [])  # nothing left
            store = Store(Path(tmp) / "t.db")
            store.upsert_events(ev1, source="mail")
            store.upsert_events(ev1, source="mail")  # re-import same uid
            all_ev = store.all_events()
            self.assertEqual(len([e for e in all_ev if e.uid == ev1[0].uid]), 1)
            store.close()


if __name__ == "__main__":
    unittest.main()
