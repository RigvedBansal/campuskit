import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore import mail_evals

SAMPLE = {
    "course": "CHEM F213",
    "eval_type": "Compre",
    "start": "2026-12-12T09:30:00+05:30",
    "end": "2026-12-12T12:30:00+05:30",
    "room": "1227",
    "source": "CHEM F213 Comprehensive Exam guidelines",
}


class TestMailEvals(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "pending.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_propose_and_dedupe(self):
        added = mail_evals.propose(self.path, [SAMPLE])
        self.assertEqual(len(added), 1)
        again = mail_evals.propose(self.path, [SAMPLE])
        self.assertEqual(again, [])
        self.assertEqual(len(mail_evals.load_pending(self.path)), 1)

    def test_validation(self):
        with self.assertRaises(ValueError):
            mail_evals.propose(self.path, [{"course": "X"}])
        with self.assertRaises(ValueError):
            mail_evals.propose(self.path, [{"course": "X", "eval_type": "Quiz", "start": "not-a-date"}])

    def test_approve_moves_out(self):
        mail_evals.propose(self.path, [SAMPLE])
        events = mail_evals.approve(self.path)
        self.assertEqual(len(events), 1)
        ev = events[0]
        self.assertEqual(ev.summary, "CHEM F213 Compre")
        self.assertEqual(ev.location, "1227")
        self.assertIn("from mail", ev.description)
        self.assertEqual(mail_evals.load_pending(self.path), [])

    def test_reject(self):
        mail_evals.propose(self.path, [SAMPLE])
        uid = mail_evals.load_pending(self.path)[0]["uid"]
        self.assertEqual(mail_evals.reject(self.path, [uid]), 1)
        self.assertEqual(mail_evals.load_pending(self.path), [])


if __name__ == "__main__":
    unittest.main()
