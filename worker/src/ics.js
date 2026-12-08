// Minimal iCalendar (RFC 5545) VEVENT reader, a JS port of the repo's
// plugins/bits-core/scripts/bitscore/icalparse.py. Parses UID, SUMMARY,
// DTSTART, DTEND, DESCRIPTION, CATEGORIES, LOCATION, URL. Not a general
// iCal library.

const ESCAPES = [["\\n", "\n"], ["\\N", "\n"], ["\\,", ","], ["\\;", ";"], ["\\\\", "\\"]];

function unfold(text) {
  const lines = String(text).replace(/\r\n/g, "\n").replace(/\r/g, "\n").split("\n");
  const out = [];
  for (const line of lines) {
    if ((line.startsWith(" ") || line.startsWith("\t")) && out.length) {
      out[out.length - 1] += line.slice(1);
    } else {
      out.push(line);
    }
  }
  return out;
}

function parseProp(line) {
  const idx = line.indexOf(":");
  if (idx === -1) return { name: line.toUpperCase(), params: {}, value: "" };
  const head = line.slice(0, idx);
  const value = line.slice(idx + 1);
  const parts = head.split(";");
  const params = {};
  for (const part of parts.slice(1)) {
    const eq = part.indexOf("=");
    if (eq === -1) continue;
    params[part.slice(0, eq).toUpperCase()] = part.slice(eq + 1);
  }
  return { name: parts[0].toUpperCase(), params, value };
}

function unescape(value) {
  let v = String(value);
  for (const [esc, real] of ESCAPES) v = v.split(esc).join(real);
  return v;
}

// Parse a DTSTART/DTEND value to { ms, allDay }. Timed values with no Z and no
// TZID are treated as IST (Nalanda serves BITS students). Non-IST TZIDs are
// also treated as IST: Moodle exports we target use floating or UTC times.
function parseDt(params, value) {
  const v = String(value).trim();
  if ((params.VALUE || "").toUpperCase() === "DATE" || !v.includes("T")) {
    const y = +v.slice(0, 4), m = +v.slice(4, 6), d = +v.slice(6, 8);
    // all-day: use IST midnight, approximated as UTC midnight - 5:30
    return { ms: Date.UTC(y, m - 1, d) - 5.5 * 3600e3, allDay: true };
  }
  const y = +v.slice(0, 4), mo = +v.slice(4, 6), da = +v.slice(6, 8);
  const h = +v.slice(9, 11), mi = +v.slice(11, 13), s = +v.slice(13, 15);
  if (v.endsWith("Z")) {
    return { ms: Date.UTC(y, mo - 1, da, h, mi, s), allDay: false };
  }
  // floating or TZID: interpret as Asia/Kolkata wall time
  return { ms: Date.UTC(y, mo - 1, da, h, mi, s) - 5.5 * 3600e3, allDay: false };
}

export function parseIcs(text) {
  const events = [];
  let cur = null;
  for (const line of unfold(text)) {
    const { name, params, value } = parseProp(line);
    if (name === "BEGIN" && value.toUpperCase() === "VEVENT") {
      cur = { categories: [] };
    } else if (name === "END" && value.toUpperCase() === "VEVENT" && cur) {
      if (cur.start !== undefined) {
        events.push({
          uid: cur.uid || "",
          summary: cur.summary || "(no title)",
          start: cur.start,
          end: cur.end,
          allDay: cur.allDay || false,
          description: cur.description || "",
          categories: cur.categories,
          location: cur.location || "",
          url: cur.url || "",
        });
      }
      cur = null;
    } else if (cur) {
      if (name === "UID") cur.uid = value.trim();
      else if (name === "SUMMARY") cur.summary = unescape(value);
      else if (name === "DTSTART") {
        const { ms, allDay } = parseDt(params, value);
        cur.start = ms;
        cur.allDay = allDay;
      } else if (name === "DTEND") {
        try { cur.end = parseDt(params, value).ms; } catch { cur.end = undefined; }
      } else if (name === "DESCRIPTION") cur.description = unescape(value);
      else if (name === "CATEGORIES") {
        const raw = value.replace(/\\,/g, "\x00");
        cur.categories = raw.split(",").map((c) => unescape(c.trim().replace(/\x00/g, ","))).filter(Boolean);
      } else if (name === "LOCATION") cur.location = unescape(value);
      else if (name === "URL") cur.url = value.trim();
    }
  }
  return events;
}

const COURSE_RE = /\b([A-Z]{2,5})\s*F\s*(\d{3})\b/g;

export function courseCodesInText(text) {
  const out = new Set();
  let m;
  const re = new RegExp(COURSE_RE.source, "g");
  while ((m = re.exec(String(text).toUpperCase())) !== null) {
    out.add(m[1] + " F" + m[2]);
  }
  return [...out];
}
