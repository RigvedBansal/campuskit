import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore import moodle

FIXTURES = Path(__file__).parent / "fixtures"


class TestMoodle(unittest.TestCase):
    def test_ws_url(self):
        url = moodle.ws_url("https://nalanda.example/", "tok123", "core_x", courseid=5)
        self.assertTrue(url.startswith("https://nalanda.example/webservice/rest/server.php?"))
        self.assertIn("wstoken=tok123", url)
        self.assertIn("wsfunction=core_x", url)
        self.assertIn("moodlewsrestformat=json", url)
        self.assertIn("courseid=5", url)

    def test_parse_upcoming(self):
        payload = json.loads((FIXTURES / "moodle_upcoming.json").read_text(encoding="utf-8"))
        events = moodle.parse_upcoming(payload)
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]["name"], "Quiz 3 closes")
        self.assertEqual(events[0]["course"], "CHEM F213 Physical Chemistry II")
        self.assertEqual(events[0]["module"], "quiz")
        self.assertTrue(events[0]["start_utc"].startswith("2026-12-13"))

    def test_parse_course_contents(self):
        payload = json.loads((FIXTURES / "moodle_contents.json").read_text(encoding="utf-8"))
        files = moodle.parse_course_contents(payload)
        self.assertEqual(len(files), 2)
        self.assertEqual(files[0]["filename"], "lecture1.pdf")
        self.assertEqual(files[0]["mimetype"], "application/pdf")


if __name__ == "__main__":
    unittest.main()
