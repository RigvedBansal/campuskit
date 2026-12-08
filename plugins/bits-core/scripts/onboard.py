#!/usr/bin/env python3
"""Guided first-run onboarding for bits-core.

Opens a real browser window. The student signs in once with their BITS
Google account; the script then captures the Nalanda calendar export,
connects StudyDeck, and writes the local config - no copy-pasting tokens.

Usage:
    python3 onboard.py                 # full automatic setup (browser opens)
    python3 onboard.py import-calendar # best-effort import of deadlines.ics into Google Calendar
    python3 onboard.py set-id <BITS ID>
    python3 onboard.py manual [--nalanda-url U | --nalanda-ics P] [--sd-refresh T --sd-apikey K]

Exit codes: 0 ok, 1 plain failure, 3 playwright missing, 4 browser missing.
Passwords are never read, stored, or printed - sign-in happens in the
student's own browser window only.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bitscore import config as cfg_mod
from bitscore import onboard as ob

SIGNIN_WAIT_S = 8 * 60
STUDYDECK_WAIT_S = 5 * 60


def _fail(msg: str, code: int = 1) -> int:
    print(msg)
    return code


def _load_playwright():
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
        return sync_playwright
    except ImportError:
        return None


def _launch(pw):
    """Persistent, visible browser. Prefers installed Chrome (no download,
    and Google sign-in trusts it more); falls back to bundled Chromium."""
    profile = cfg_mod.ensure_data_dir() / "browser-profile"
    errors = []
    for kwargs in ({"channel": "chrome"}, {}):
        try:
            return pw.chromium.launch_persistent_context(
                str(profile), headless=False, viewport={"width": 1100, "height": 800}, **kwargs
            )
        except Exception as exc:  # missing channel/browser, display issues
            errors.append(str(exc))
    if any("Executable doesn't exist" in e or "playwright install" in e for e in errors):
        raise SystemExit(4)
    print(errors[-1])
    raise SystemExit(1)


def _wait_for(predicate_js: str, page, timeout_s: int, note: str, every_s: int = 20) -> bool:
    """Poll a JS predicate in the page, surviving navigations, with a nudge."""
    deadline = time.time() + timeout_s
    last_note = 0.0
    while time.time() < deadline:
        try:
            if page.evaluate(predicate_js):
                return True
        except Exception:
            pass  # navigation tore the context; retry
        if time.time() - last_note > every_s:
            print(note, flush=True)
            last_note = time.time()
        time.sleep(2)
    return False


def _nalanda(page) -> dict:
    """Sign-in wait, then capture the calendar export URL (or .ics download)."""
    page.goto(f"{ob.NALANDA_BASE}/login/index.php")
    print("A browser window opened on Nalanda.", flush=True)
    print("Sign in there with your BITS Google account (the @pilani.bits-pilani.ac.in one).", flush=True)
    print("campuskit never sees your password - it waits for the page to show you are in.", flush=True)
    ok = _wait_for(
        "!!document.body && /log ?out/i.test(document.body.innerText)",
        page,
        SIGNIN_WAIT_S,
        "still waiting for the Nalanda sign-in...",
    )
    if not ok:
        raise RuntimeError("no Nalanda sign-in happened in time")

    print("Signed in. Grabbing your Nalanda calendar feed...", flush=True)
    page.goto(f"{ob.NALANDA_BASE}/calendar/export.php")
    page.wait_for_load_state("domcontentloaded")
    time.sleep(2)
    # Pick "all events" and "recent and next 60 days" (both radio groups on
    # Nalanda's Moodle; a select on some older Moodles), then generate the URL.
    page.evaluate(
        """() => {
          const r = document.querySelector('input[name="events[exportevents]"][value="all"]');
          if (r) r.checked = true;
          const pr = document.querySelector('input[name="period[timeperiod]"][value="recentupcoming"]');
          if (pr) { pr.checked = true; return; }
          const sel = document.querySelector('select[name="period[timeperiod]"]');
          if (sel) {
            const opts = [...sel.options];
            const pref = opts.find(o => o.value === 'recentupcoming') || opts[opts.length - 1];
            if (pref) sel.value = pref.value;
          }
        }"""
    )
    clicked = page.evaluate(
        """() => {
          const btns = [...document.querySelectorAll('input[type=submit], button')];
          const b = btns.find(x => /calendar url/i.test(x.value || x.textContent || ''))
                 || btns.find(x => x.name === 'generateurl');
          if (b) { b.click(); return true; }
          return false;
        }"""
    )
    if clicked:
        deadline = time.time() + 30
        while time.time() < deadline:
            try:
                url = ob.extract_export_url(page.content())
            except Exception:
                url = None
            if url:
                return {"nalanda_url": url}
            time.sleep(1)

    # Fallback: download the .ics file the same page offers.
    try:
        with page.expect_download(timeout=20000) as info:
            page.evaluate(
                """() => {
                  const btns = [...document.querySelectorAll('input[type=submit], button')];
                  const b = btns.find(x => (x.value || x.textContent || '').trim() === 'Export')
                         || btns.find(x => x.name === 'export');
                  if (b) b.click();
                }"""
            )
        target = cfg_mod.ensure_data_dir() / "nalanda.ics"
        info.value.save_as(str(target))
        return {"nalanda_ics": str(target)}
    except Exception as exc:
        raise RuntimeError(f"could not capture the Nalanda calendar ({exc})")


def _studydeck(page) -> dict:
    """Capture StudyDeck's own Firebase session for unattended sync."""
    print("Opening StudyDeck...", flush=True)
    page.goto(ob.STUDYDECK_BASE)
    page.wait_for_load_state("domcontentloaded")

    def read_token():
        try:
            return page.evaluate(ob.FIREBASE_TOKEN_JS)
        except Exception:
            return None

    token = read_token()
    if not token:
        print("On the StudyDeck tab: click the Google sign-in button (one click, same account).", flush=True)
        deadline = time.time() + STUDYDECK_WAIT_S
        nudged = 0.0
        while time.time() < deadline and not token:
            token = read_token()
            if time.time() - nudged > 30:
                print("still waiting for the StudyDeck sign-in...", flush=True)
                nudged = time.time()
            time.sleep(3)
    if not token:
        print("StudyDeck sign-in skipped or timed out - you can redo it later by running setup again.", flush=True)
        return {}
    api_key = token.get("api_key") or ob.extract_api_key(page.content()) or ""
    if not api_key:
        try:
            for script in page.eval_on_selector_all("script", "els => els.map(e => e.src || e.textContent || '')"):
                api_key = ob.extract_api_key(script) or ""
                if api_key:
                    break
        except Exception:
            pass
    if not api_key:
        print("StudyDeck connected but its public app key was not found; StudyDeck sync stays off for now.", flush=True)
        return {}
    return {"studydeck": {"refresh_token": token["refresh_token"], "api_key": api_key}}


def cmd_auto() -> int:
    sync_playwright = _load_playwright()
    if sync_playwright is None:
        print("NEEDS_PLAYWRIGHT: run: python3 -m pip install --user playwright")
        return 3
    results: dict = {}
    with sync_playwright() as pw:
        try:
            ctx = _launch(pw)
        except SystemExit as exc:
            if exc.code == 4:
                print("NEEDS_BROWSER: run: python3 -m playwright install chromium")
            return int(exc.code or 1)
        try:
            page = ctx.new_page()
            try:
                results.update(_nalanda(page))
            except Exception as exc:
                print(f"Nalanda step failed: {exc}")
                print("Tip: check your internet, then rerun /bits-core:setup. If the site is down, try again later.")
                return 1
            try:
                results.update(_studydeck(page))
            except Exception as exc:
                print(f"StudyDeck step failed ({exc}) - skipping it; everything else still works.")
        finally:
            ctx.close()

    cfg = cfg_mod.load_config()
    cfg = ob.update_config(cfg, **results)
    cfg_mod.save_config(cfg)
    got = []
    if results.get("nalanda_url") or results.get("nalanda_ics"):
        got.append("nalanda")
    if results.get("studydeck"):
        got.append("studydeck")
    print(f"\nSetup saved ({', '.join(got) or 'nothing'}). Config: {cfg_mod.CONFIG_PATH}")
    print("CAMPUSKIT_RESULT " + json.dumps({"ok": bool(got), "sources": got}))
    return 0


def cmd_import_calendar() -> int:
    ics = cfg_mod.ICS_OUT_PATH
    if not ics.exists():
        return _fail(f"No {ics} yet - run /bits-core:sync first.")
    sync_playwright = _load_playwright()
    if sync_playwright is None:
        return 3
    with sync_playwright() as pw:
        try:
            ctx = _launch(pw)
        except SystemExit as exc:
            return int(exc.code or 1)
        try:
            page = ctx.new_page()
            page.goto("https://calendar.google.com/calendar/u/0/r/settings/import")
            print("Google Calendar opened in the browser window. If it asks, sign in with the account whose calendar you use.", flush=True)
            try:
                file_input = page.wait_for_selector('input[type="file"]', timeout=180000, state="attached")
            except Exception:
                return _fail("Could not find the import box. Manual way, 4 clicks: Google Calendar -> Settings -> Import & export -> Import -> choose " + str(ics))
            file_input.set_input_files(str(ics))
            time.sleep(1)
            clicked = page.evaluate(
                """() => {
                  const b = [...document.querySelectorAll('button')].find(x => /^\s*import\s*$/i.test(x.textContent || ''));
                  if (b) { b.click(); return true; }
                  return false;
                }"""
            )
            if not clicked:
                return _fail("File chosen; click the Import button in the window to finish.")
            time.sleep(4)
            print("Import submitted. Check Google Calendar - the events should appear within a minute.")
            print("(If nothing shows up, do it by hand: Settings -> Import & export -> Import -> " + str(ics) + ")")
            return 0
        finally:
            ctx.close()


def cmd_set_id(raw: str) -> int:
    try:
        sid = ob.normalize_student_id(raw)
    except ValueError as exc:
        return _fail(str(exc))
    cfg = cfg_mod.load_config()
    cfg_mod.save_config(ob.update_config(cfg, student_id=sid))
    print(f"Saved your ID ({sid}). Seating and timetable lookups will use it automatically.")
    return 0


def cmd_manual(args) -> int:
    if not (args.nalanda_url or args.nalanda_ics or args.sd_refresh):
        return _fail("nothing given. Use --nalanda-url, --nalanda-ics, or --sd-refresh/--sd-apikey.")
    sd = None
    if args.sd_refresh:
        sd = {"refresh_token": args.sd_refresh, "api_key": args.sd_apikey or ""}
    cfg = cfg_mod.load_config()
    cfg = ob.update_config(cfg, nalanda_url=args.nalanda_url, nalanda_ics=args.nalanda_ics, studydeck=sd)
    cfg_mod.save_config(cfg)
    print(f"Saved. Config: {cfg_mod.CONFIG_PATH}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("import-calendar", help="import deadlines.ics into Google Calendar (best effort)")
    sid = sub.add_parser("set-id", help="save your BITS student ID")
    sid.add_argument("student_id")
    man = sub.add_parser("manual", help="write config from pasted values (fallback path)")
    man.add_argument("--nalanda-url")
    man.add_argument("--nalanda-ics")
    man.add_argument("--sd-refresh")
    man.add_argument("--sd-apikey")
    args = parser.parse_args()

    if args.command == "import-calendar":
        return cmd_import_calendar()
    if args.command == "set-id":
        return cmd_set_id(args.student_id)
    if args.command == "manual":
        return cmd_manual(args)
    return cmd_auto()


if __name__ == "__main__":
    raise SystemExit(main())
