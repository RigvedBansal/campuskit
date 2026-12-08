import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore.icalparse import parse_ics
from bitscore.icswrite import write_ics

FIXTURE = Path(__file__).parent / "fixtures" / "nalanda_sample.ics"


class TestIcsWrite(unittest.TestCase):
    def test_roundtrip(self):
        events = parse_ics(FIXTURE.read_text(encoding="utf-8"))
        written = write_ics(events)
        reparsed = parse_ics(written)
        self.assertEqual(len(reparsed), len(events))
        for original, again in zip(events, reparsed):
            self.assertEqual(original.summary, again.summary)
            self.assertEqual(original.start_utc, again.start_utc)
            self.assertEqual(original.all_day, again.all_day)

    def test_escapes_commas_and_semicolons(self):
        events = parse_ics(FIXTURE.read_text(encoding="utf-8"))
        written = write_ics(events)
        self.assertIn("Closed book 20 marks + open book 60 marks.\\nRoom 1231.", written)


if __name__ == "__main__":
    unittest.main()
