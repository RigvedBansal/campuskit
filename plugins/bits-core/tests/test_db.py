import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore.db import Store
from bitscore.icalparse import parse_ics

FIXTURE = Path(__file__).parent / "fixtures" / "nalanda_sample.ics"


class TestStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.tmp.name) / "bits.db")
        self.events = parse_ics(FIXTURE.read_text(encoding="utf-8"))

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def test_upsert_and_count(self):
        self.assertEqual(self.store.upsert_events(self.events, source="test"), 4)
        self.assertEqual(self.store.count(), 4)
        self.store.upsert_events(self.events, source="test")  # idempotent
        self.assertEqual(self.store.count(), 4)

    def test_events_between(self):
        start = datetime(2026, 12, 8, tzinfo=timezone.utc)
        end = start + timedelta(days=1)
        found = self.store.events_between(start, end)
        self.assertEqual(len(found), 0)  # nothing stored yet
        self.store.upsert_events(self.events, source="test")
        found = self.store.events_between(start, end)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].summary, "CHEM F214 Comprehensive Exam")

    def test_upsert_files(self):
        files = [{"course": "CHEM F213", "filename": "lecture1.pdf", "url": "https://x/1.pdf"}]
        self.assertEqual(self.store.upsert_files(files), 1)
        self.assertEqual(self.store.count("course_files"), 1)


if __name__ == "__main__":
    unittest.main()
