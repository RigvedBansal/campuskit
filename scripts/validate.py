#!/usr/bin/env python3
"""Structural check for the campuskit repo.

This is NOT `claude plugin validate` (run that too if you have the Claude
CLI). It checks the manifest files and skill frontmatter for the fields this
repo relies on.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]*$")

errors: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        errors.append(msg)


def check_manifest(path: Path, required: list[str]) -> dict:
    check(path.exists(), f"missing {path.relative_to(ROOT)}")
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")
        return {}
    for key in required:
        check(key in data, f"{path.relative_to(ROOT)}: missing field '{key}'")
    if "name" in data:
        check(bool(NAME_RE.match(str(data["name"]))), f"{path.relative_to(ROOT)}: bad name {data['name']!r}")
    return data


def check_skill(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    check(text.startswith("---"), f"{path.relative_to(ROOT)}: no frontmatter")
    if not text.startswith("---"):
        return
    end = text.find("\n---", 3)
    check(end != -1, f"{path.relative_to(ROOT)}: unclosed frontmatter")
    if end == -1:
        return
    fm = text[3:end]
    for key in ("name:", "description:"):
        check(key in fm, f"{path.relative_to(ROOT)}: frontmatter missing {key}")


def main() -> int:
    marketplace = check_manifest(ROOT / ".claude-plugin" / "marketplace.json", ["name", "owner", "plugins"])
    for entry in marketplace.get("plugins", []):
        name = entry.get("name", "?")
        source = entry.get("source", "")
        plugin_root = (ROOT / marketplace.get("metadata", {}).get("pluginRoot", ".")) if isinstance(source, str) else ROOT
        plugin_dir = plugin_root / source if isinstance(source, str) and not source.startswith("./") else ROOT / source
        manifest = check_manifest(plugin_dir / ".claude-plugin" / "plugin.json", ["name", "description"])
        if manifest and manifest.get("name") != name:
            errors.append(f"marketplace entry {name!r} != plugin.json name {manifest.get('name')!r}")
        skills = sorted(plugin_dir.glob("skills/*/SKILL.md"))
        check(len(skills) > 0, f"{name}: no skills found")
        for skill in skills:
            check_skill(skill)
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1
    print("structural validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
