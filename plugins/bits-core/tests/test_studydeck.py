import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore import studydeck

FIXTURES = Path(__file__).parent / "fixtures"


class TestStudyDeck(unittest.TestCase):
    def test_parse_evals_single_object(self):
        payload = json.loads((FIXTURES / "studydeck_eval_single.json").read_text())
        events = studydeck.parse_evals(payload)
        self.assertEqual(len(events), 1)
        ev = events[0]
        self.assertEqual(ev.summary, "CHEM F214 Compre")
        self.assertEqual(ev.start.strftime("%Y-%m-%d %H:%M %z"), "2026-12-08 09:30 +0530")
        self.assertEqual(ev.end.strftime("%H:%M"), "12:30")
        self.assertEqual(ev.location, "1231")
        self.assertIn("Inorganic Chemistry I", ev.description)
        self.assertEqual(ev.uid, "studydeck-a9c1079f-c24e-4de8-83e6-077a16374d24")

    def test_parse_evals_list_and_empty(self):
        self.assertEqual(studydeck.parse_evals([]), [])
        two = json.loads((FIXTURES / "studydeck_evals_list.json").read_text())
        events = studydeck.parse_evals(two)
        self.assertEqual(len(events), 2)
        self.assertEqual(events[1].summary, "MATH F211 Midsem")

    def test_parse_timetables(self):
        payload = [
            {"static_id": "t1", "name": "New Timetable 1", "default": False},
            {"static_id": "t2", "name": "Default", "default": True},
        ]
        tts = studydeck.parse_timetables(payload)
        self.assertEqual(len(tts), 2)
        self.assertTrue(tts[1]["default"])

    def test_parse_course_details(self):
        payload = json.loads((FIXTURES / "studydeck_course_details.json").read_text())
        events = studydeck.parse_course_details(payload)
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0].summary, "CHEM F214 Midsem")
        self.assertEqual(events[1].summary, "CHEM F214 Compre")


if __name__ == "__main__":
    unittest.main()
