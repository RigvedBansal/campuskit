import sys
import unittest
from datetime import timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore.icalparse import parse_ics

FIXTURE = Path(__file__).parent / "fixtures" / "nalanda_sample.ics"


class TestIcalParse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = parse_ics(FIXTURE.read_text(encoding="utf-8"))

    def test_parses_all_events(self):
        self.assertEqual(len(self.events), 4)

    def test_tzid_event_keeps_local_time(self):
        ev = next(e for e in self.events if e.uid == "101@nalanda.example")
        self.assertEqual(ev.start.strftime("%Y-%m-%d %H:%M %Z"), "2026-12-08 09:30 IST")
        self.assertEqual(ev.start.utcoffset().total_seconds(), 19800)
        self.assertEqual(ev.end.strftime("%H:%M"), "12:30")
        self.assertEqual(ev.location, "Room 1231")
        self.assertEqual(ev.categories, ["exam, midsem", "compre", "urgent"])
        self.assertIn("open book 60 marks.", ev.description)

    def test_utc_event_converts_to_ist(self):
        ev = next(e for e in self.events if e.uid == "102@nalanda.example")
        self.assertEqual(ev.start.tzinfo, timezone.utc)
        self.assertEqual(ev.start.astimezone(ev.start.tzinfo).hour, 4)

    def test_all_day_event(self):
        ev = next(e for e in self.events if e.uid == "103@nalanda.example")
        self.assertTrue(ev.all_day)
        self.assertTrue(ev.summary.endswith("in the file)"))  # folded line joined

    def test_utc_roundtrip(self):
        ev = next(e for e in self.events if e.uid == "101@nalanda.example")
        self.assertEqual(ev.start_utc.strftime("%H:%M"), "04:00")


if __name__ == "__main__":
    unittest.main()
