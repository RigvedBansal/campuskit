"""Tests for the onboarding helpers (pure functions only - no browser)."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from bitscore import config as cfg_mod
from bitscore import onboard as ob


class ExtractTests(unittest.TestCase):
    def test_export_url_in_href_with_entities(self):
        html = '<div class="calendarurl"><input value="https://nalanda.bits-pilani.ac.in/calendar/export_execute.php?preset_what=all&amp;preset_time=recentupcoming&amp;userid=42&amp;authtoken=deadbeef"></div>'
        url = ob.extract_export_url(html)
        self.assertTrue(url.startswith("https://nalanda.bits-pilani.ac.in/calendar/export_execute.php"))
        self.assertIn("&preset_time=recentupcoming", url)
        self.assertIn("authtoken=deadbeef", url)

    def test_export_url_absent(self):
        self.assertIsNone(ob.extract_export_url("<html><body>nothing here</body></html>"))

    def test_api_key_from_firebase_config(self):
        js = 'firebase.initializeApp({apiKey: "AIzaSyA1B2C3D4E5F6G7H8I9J0K1L", authDomain: "x.firebaseapp.com"});'
        self.assertEqual(ob.extract_api_key(js), "AIzaSyA1B2C3D4E5F6G7H8I9J0K1L")

    def test_api_key_single_quotes_no_space(self):
        self.assertEqual(ob.extract_api_key("apiKey:'AIzaSyA1B2C3D4E5F6G7H8I9J0K1L'"), "AIzaSyA1B2C3D4E5F6G7H8I9J0K1L")

    def test_api_key_absent(self):
        self.assertIsNone(ob.extract_api_key("var config = {};"))


class StudentIdTests(unittest.TestCase):
    def test_normalizes_case_and_spaces(self):
        self.assertEqual(ob.normalize_student_id("  2025b2ad1253p\n"), "2025B2AD1253P")

    def test_rejects_garbage(self):
        for bad in ("", "hello", "2025", "12345678901"):
            with self.assertRaises(ValueError):
                ob.normalize_student_id(bad)


class UpdateConfigTests(unittest.TestCase):
    def test_replaces_nalanda_keeps_others(self):
        cfg = {"ical_sources": [{"name": "nalanda", "url": "old"}, {"name": "extra", "path": "/tmp/x.ics"}]}
        out = ob.update_config(cfg, nalanda_url="https://new")
        self.assertEqual(out["ical_sources"][0], {"name": "nalanda", "url": "https://new"})
        self.assertEqual(out["ical_sources"][1]["name"], "extra")

    def test_ics_path_entry(self):
        out = ob.update_config({}, nalanda_ics="/home/x/nalanda.ics")
        self.assertEqual(out["ical_sources"], [{"name": "nalanda", "path": "/home/x/nalanda.ics"}])

    def test_studydeck_skips_empty_values(self):
        cfg = {"studydeck": {"api_key": "keep", "refresh_token": "old"}}
        out = ob.update_config(cfg, studydeck={"refresh_token": "new", "api_key": ""})
        self.assertEqual(out["studydeck"], {"api_key": "keep", "refresh_token": "new"})

    def test_student_id_stored(self):
        out = ob.update_config({}, student_id="2025B2AD1253P")
        self.assertEqual(out["student_id"], "2025B2AD1253P")


class ManualCliTests(unittest.TestCase):
    """The manual/set-id subcommands write config without a browser."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["CAMPUSKIT_CONFIG"] = str(Path(self.tmp.name) / "cfg")
        os.environ["CAMPUSKIT_HOME"] = str(Path(self.tmp.name) / "data")
        import importlib

        importlib.reload(cfg_mod)

    def tearDown(self):
        os.environ.pop("CAMPUSKIT_CONFIG", None)
        os.environ.pop("CAMPUSKIT_HOME", None)
        import importlib

        importlib.reload(cfg_mod)
        self.tmp.cleanup()

    def test_manual_writes_config_0600(self):
        import subprocess

        script = Path(__file__).resolve().parents[1] / "scripts" / "onboard.py"
        rc = subprocess.run(
            [sys.executable, str(script), "manual", "--nalanda-url", "https://example/ics"],
            capture_output=True, text=True,
        )
        self.assertEqual(rc.returncode, 0, rc.stderr + rc.stdout)
        saved = json.loads((Path(os.environ["CAMPUSKIT_CONFIG"]) / "config.json").read_text())
        self.assertEqual(saved["ical_sources"][0]["url"], "https://example/ics")
        mode = (Path(os.environ["CAMPUSKIT_CONFIG"]) / "config.json").stat().st_mode & 0o777
        self.assertEqual(mode, 0o600)

    def test_set_id_validates(self):
        import subprocess

        script = Path(__file__).resolve().parents[1] / "scripts" / "onboard.py"
        bad = subprocess.run([sys.executable, str(script), "set-id", "nope"], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 1)
        self.assertIn("does not look like", bad.stdout)
        good = subprocess.run([sys.executable, str(script), "set-id", "2025b2ad1253p"], capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        saved = json.loads((Path(os.environ["CAMPUSKIT_CONFIG"]) / "config.json").read_text())
        self.assertEqual(saved["student_id"], "2025B2AD1253P")

    def test_manual_requires_something(self):
        import subprocess

        script = Path(__file__).resolve().parents[1] / "scripts" / "onboard.py"
        rc = subprocess.run([sys.executable, str(script), "manual"], capture_output=True, text=True)
        self.assertEqual(rc.returncode, 1)
        self.assertIn("nothing given", rc.stdout)


if __name__ == "__main__":
    unittest.main()
