"""Local configuration for bits-core.

Everything lives on the student's own machine, outside the plugin directory:

  config:  ~/.config/campuskit/config.json   (mode 0600, may hold a Moodle token)
  data:    ~/.local/share/campuskit/bits.db  (SQLite, parsed deadlines)
           ~/.local/share/campuskit/deadlines.ics (export for calendar apps)

Override the locations with CAMPUSKIT_CONFIG / CAMPUSKIT_HOME (used by tests).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("CAMPUSKIT_CONFIG", Path.home() / ".config" / "campuskit"))
CONFIG_PATH = CONFIG_DIR / "config.json"
DATA_DIR = Path(os.environ.get("CAMPUSKIT_HOME", Path.home() / ".local" / "share" / "campuskit"))
DB_PATH = DATA_DIR / "bits.db"
ICS_OUT_PATH = DATA_DIR / "deadlines.ics"

DEFAULT_CONFIG = {
    "timezone": "Asia/Kolkata",
    # Each source: {"name": "nalanda", "url": "https://..."} or {"name": "...", "path": "..."}
    # Get the URL from Nalanda: Calendar -> Export calendar. See docs/setup-nalanda.md.
    "ical_sources": [],
    # Optional. Read-only Moodle mobile web-service token the student mints themselves.
    # Leave the token empty to skip every Moodle call. See docs/setup-nalanda.md.
    "moodle": {
        "base_url": "https://nalanda.bits-pilani.ac.in",
        "token": "",
    },
    # StudyDeck signs in with the student's BITS Google account (Firebase).
    # refresh_token is captured once from the browser - see the setup skill.
    # api_key is the site's public Firebase web key (visible to any visitor in
    # the site's own JS; not a secret). Fill both to enable StudyDeck sync.
    "studydeck": {
        "api_key": "",
        "refresh_token": "",
    },
}


def load_config(path: Path = CONFIG_PATH) -> dict:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))  # deep copy
    if path.exists():
        try:
            user = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise SystemExit(f"Could not read {path}: {exc}")
        for key, value in user.items():
            if isinstance(value, dict) and isinstance(cfg.get(key), dict):
                cfg[key].update(value)
            else:
                cfg[key] = value
    return cfg


def save_config(cfg: dict, path: Path = CONFIG_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    os.chmod(path, 0o600)


def ensure_data_dir(path: Path = DATA_DIR) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path
