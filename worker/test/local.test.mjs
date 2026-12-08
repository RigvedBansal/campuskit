// Local smoke tests (node --test): token round-trip, feed URL validation, ICS parsing.
import { test } from "node:test";
import assert from "node:assert/strict";
import { b32encode, b32decode, encryptToken, decryptToken, feedUrlToPayload, payloadToFeedUrl } from "../src/token.js";
import { parseIcs, courseCodesInText } from "../src/ics.js";

const key = crypto.getRandomValues(new Uint8Array(32));

test("base32 round-trips arbitrary lengths", () => {
  for (const n of [1, 4, 5, 12, 64, 118, 200]) {
    const buf = crypto.getRandomValues(new Uint8Array(n));
    assert.deepEqual(b32decode(b32encode(buf)), buf, "length " + n);
  }
  assert.match(b32encode(crypto.getRandomValues(new Uint8Array(50))), /^[a-z2-7]+$/);
});

test("token encrypt/decrypt round-trip", async () => {
  const payload = { u: "12345", a: "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6", pw: "all", pt: "recentupcoming", b: "2025A7PS0001P" };
  const token = await encryptToken(key, payload);
  assert.match(token, /^k1[a-z2-7]+$/);
  assert.deepEqual(await decryptToken(key, token), payload);
  // wrong key fails
  const key2 = crypto.getRandomValues(new Uint8Array(32));
  await assert.rejects(() => decryptToken(key2, token));
  // case-insensitive (URLs lowercased by a middlebox still work)
  assert.deepEqual(await decryptToken(key, token.toUpperCase()), payload);
});

test("feedUrlToPayload validates strictly", () => {
  const good = "https://nalanda.bits-pilani.ac.in/calendar/export_execute.php?userid=123&authtoken=a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6&preset_what=all&preset_time=recentupcoming";
  const p = feedUrlToPayload(good, "2025A7PS0001P");
  assert.equal(p.u, "123");
  assert.equal(p.b, "2025A7PS0001P");
  assert.throws(() => feedUrlToPayload("https://evil.example.com/calendar/export_execute.php?userid=1&authtoken=a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6"));
  assert.throws(() => feedUrlToPayload("http://nalanda.bits-pilani.ac.in/calendar/export_execute.php?userid=1&authtoken=a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6"));
  assert.throws(() => feedUrlToPayload("https://nalanda.bits-pilani.ac.in/calendar/export_execute.php?userid=abc&authtoken=a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6"));
  assert.throws(() => feedUrlToPayload("https://nalanda.bits-pilani.ac.in/calendar/export_execute.php?userid=1&authtoken=xyz"));
  assert.throws(() => feedUrlToPayload(good, "not-an-id"));
  // unknown presets fall back to safe defaults
  const weird = feedUrlToPayload("https://nalanda.bits-pilani.ac.in/calendar/export_execute.php?userid=1&authtoken=a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6&preset_what=everything&preset_time=forever");
  assert.equal(weird.pw, "all");
  assert.equal(weird.pt, "recentupcoming");
});

test("payloadToFeedUrl rebuilds a working export URL", () => {
  const url = payloadToFeedUrl({ u: "123", a: "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6", pw: "all", pt: "recentupcoming" });
  const u = new URL(url);
  assert.equal(u.hostname, "nalanda.bits-pilani.ac.in");
  assert.equal(u.searchParams.get("userid"), "123");
  assert.equal(u.searchParams.get("preset_what"), "all");
});

const SAMPLE_ICS = [
  "BEGIN:VCALENDAR",
  "VERSION:2.0",
  "BEGIN:VEVENT",
  "UID:1@nalanda",
  "SUMMARY:Assignment 3 closes",
  "DTSTART:20261211T173000Z",
  "DTEND:20261211T183000Z",
  "CATEGORIES:CHEM F214",
  "DESCRIPTION:Upload on Nalanda\\, see forum",
  "END:VEVENT",
  "BEGIN:VEVENT",
  "UID:2@nalanda",
  "SUMMARY:Comprehensive exam MATH F211",
  "DTSTART;VALUE=DATE:20261214",
  "END:VEVENT",
  "BEGIN:VEVENT",
  "UID:3@nalanda",
  "SUMMARY:Folded summary line that con",
  " tinues here",
  "DTSTART:20261220T040000Z",
  "END:VEVENT",
  "END:VCALENDAR",
].join("\r\n");

test("parseIcs reads events, times and folding", () => {
  const evs = parseIcs(SAMPLE_ICS);
  assert.equal(evs.length, 3);
  assert.equal(evs[0].summary, "Assignment 3 closes");
  assert.equal(evs[0].start, Date.UTC(2026, 11, 11, 17, 30));
  assert.deepEqual(evs[0].categories, ["CHEM F214"]);
  assert.equal(evs[0].description, "Upload on Nalanda, see forum");
  assert.equal(evs[1].allDay, true);
  assert.equal(evs[2].summary, "Folded summary line that continues here");
});

test("courseCodesInText finds codes", () => {
  assert.deepEqual(courseCodesInText("due: chem f214 and MATH F211, not F21X"), ["CHEM F214", "MATH F211"]);
});
