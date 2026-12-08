import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore import augsd

DOCS_HTML = """
<html><body>
<a href="https://academic.bits-pilani.ac.in/Downloads/Bulletin_2025-26.pdf">Click here</a>
<a href="https://academic.bits-pilani.ac.in/Downloads/Time-Table/Timetable_26_Nov_2026_9ae328ea.pdf">Click here</a>
<a href="/Downloads/Time-Table/Timetable_older.pdf">older</a>
</body></html>
"""

SEATING_TEXT = """Comprehensive Examination Seating Arrangement
SNo ID Number Name Room Seat
1 2025A7PS0001P STUDENT ONE 1231 A-12
2 2025B2AD9999P STUDENT TWO 1231
A-13
3 2025C7PS0003P STUDENT THREE 2204 B-01
"""

TIMETABLE_TEXT = """Day/Hour 8:00 9:00 10:00
Monday CHEM F214 L1.1 5102 PHYSICS LAB
Tuesday MATH F211 T1 6105
Wednesday CHEM F214 P1 LAB
"""


class TestFindTimetable(unittest.TestCase):
    def test_picks_first_timetable_link(self):
        url = augsd.find_timetable_pdf(DOCS_HTML)
        self.assertEqual(url, "https://academic.bits-pilani.ac.in/Downloads/Time-Table/Timetable_26_Nov_2026_9ae328ea.pdf")

    def test_relative_link(self):
        url = augsd.find_timetable_pdf('<a href="/Downloads/Time-Table/tt.pdf">x</a>')
        self.assertEqual(url, "https://academic.bits-pilani.ac.in/Downloads/Time-Table/tt.pdf")

    def test_none(self):
        self.assertIsNone(augsd.find_timetable_pdf("<html><a href='x.pdf'>x</a></html>"))


class TestSeating(unittest.TestCase):
    def test_finds_row_and_continuation(self):
        rows = augsd.seating_lookup(SEATING_TEXT, "2025B2AD9999P")
        self.assertEqual(rows[0], "2 2025B2AD9999P STUDENT TWO 1231")
        self.assertEqual(rows[1], "A-13")

    def test_no_match(self):
        self.assertEqual(augsd.seating_lookup(SEATING_TEXT, "2025A7PS9999P"), [])

    def test_bad_id_rejected(self):
        with self.assertRaises(ValueError):
            augsd.seating_lookup(SEATING_TEXT, "not-an-id")


class TestCourseGrep(unittest.TestCase):
    def test_grep(self):
        hits = augsd.grep_course(TIMETABLE_TEXT, "chem f214")
        self.assertEqual(len(hits), 2)
        self.assertTrue(any("5102" in h for h in hits))


if __name__ == "__main__":
    unittest.main()
