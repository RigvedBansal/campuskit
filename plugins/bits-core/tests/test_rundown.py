import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore.icalparse import parse_ics
from bitscore.rundown import render_rundown

FIXTURE = Path(__file__).parent / "fixtures" / "nalanda_sample.ics"


class TestRundown(unittest.TestCase):
    def test_groups_by_day(self):
        events = parse_ics(FIXTURE.read_text(encoding="utf-8"))
        now = datetime(2026, 12, 8, 3, 0, tzinfo=timezone.utc)  # 08:30 IST
        text = render_rundown(events, now)
        self.assertIn("Rundown for Tuesday, 08 December 2026", text)
        self.assertIn("Today (Tue 08 Dec)", text)
        self.assertIn("09:30  CHEM F214 Comprehensive Exam  (Room 1231)", text)
        self.assertIn("Tomorrow (Wed 09 Dec)", text)
        self.assertIn("23:59  Assignment 4 submission", text)
        self.assertIn("HSS F223 Comprehensive Exam", text)
        self.assertIn("nothing due", text)

    def test_empty(self):
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        text = render_rundown([], now)
        self.assertIn("nothing due", text)


if __name__ == "__main__":
    unittest.main()
