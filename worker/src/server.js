// campuskit MCP server factory: read-only tools over a friend's Nalanda
// calendar feed plus the timetable files published on the campuskit site.
import { McpServer } from "@modelcontextprotocol/server";
import { z } from "zod";
import { parseIcs, courseCodesInText } from "./ics.js";
import { payloadToFeedUrl } from "./token.js";

export const VERSION = "0.1.0";
export const PAGES_BASE = "https://rigvedbansal.github.io/campuskit";
const SITE_GUIDE = PAGES_BASE + "/#claude-connector";
const NALANDA_UA = "campuskit-connector/0.1 (student tool; read-only)";

const FETCH_TIMEOUT_MS = 8000;
const MAX_CHARS = 2900;

function text(s) {
  return { content: [{ type: "text", text: s }] };
}
function errText(s) {
  return { content: [{ type: "text", text: s }], isError: true };
}

async function fetchFeed(feedUrl) {
  let resp;
  try {
    resp = await fetch(feedUrl, {
      headers: { "User-Agent": NALANDA_UA, Accept: "text/calendar,*/*" },
      signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
      redirect: "follow",
    });
  } catch (e) {
    throw new Error(
      "could not reach Nalanda (" + (e.name === "TimeoutError" ? "timed out" : "network error") +
      "). Nalanda is often slow or down around exams. Report this to the user as a failed fetch - never invent dates."
    );
  }
  if (!resp.ok) {
    throw new Error(
      "Nalanda answered HTTP " + resp.status + " for the calendar feed. The feed link may have expired - " +
      "the user can make a fresh one with the Nalanda bookmark at " + SITE_GUIDE + " and re-enroll. Report this; never invent dates."
    );
  }
  const body = await resp.text();
  if (!body.includes("BEGIN:VCALENDAR")) {
    throw new Error(
      "Nalanda answered but did not return a calendar. The feed link may have expired - " +
      "the user can make a fresh one at " + SITE_GUIDE + " and re-enroll. Report this; never invent dates."
    );
  }
  return body;
}

const istFmt = new Intl.DateTimeFormat("en-IN", {
  timeZone: "Asia/Kolkata",
  weekday: "short",
  day: "numeric",
  month: "short",
  hour: "numeric",
  minute: "2-digit",
  hour12: true,
});

function formatWhen(ev, nowMs) {
  const days = Math.floor((ev.start - nowMs) / 86400e3);
  const when = istFmt.format(new Date(ev.start)) + " IST";
  let rel;
  if (ev.allDay) rel = days <= 0 ? "today" : days === 1 ? "tomorrow" : "in " + days + " days";
  else if (ev.start < nowMs) rel = "earlier today";
  else if (days <= 0) rel = "today";
  else if (days === 1) rel = "tomorrow";
  else rel = "in " + days + " days";
  return when + " (" + rel + ")";
}

function deadlinesText(events, nowMs, daysAhead, capped) {
  const lines = events.map((ev) => {
    const cats = ev.categories.length ? " [" + ev.categories.join(", ") + "]" : "";
    return "- " + formatWhen(ev, nowMs) + ": " + ev.summary + cats;
  });
  let out = "Nalanda deadlines, next " + daysAhead + " days, fetched live just now (all times IST):\n";
  if (!lines.length) {
    out += "(nothing due in this window)\n";
  } else {
    let used = out.length;
    let shown = 0;
    for (const line of lines) {
      if (used + line.length + 1 > MAX_CHARS) break;
      out += line + "\n";
      used += line.length + 1;
      shown++;
    }
    if (shown < lines.length) {
      out += "... showing " + shown + " of " + lines.length + " - ask again with a course filter or a shorter window for the rest.\n";
    }
  }
  out += "Source: the user's own Nalanda calendar feed (read-only)." +
    (capped ? "" : "");
  return out;
}

async function loadManifest() {
  const resp = await fetch(PAGES_BASE + "/data/tt/manifest.json", {
    signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
  });
  if (!resp.ok) throw new Error("timetable manifest not available (HTTP " + resp.status + ")");
  return resp.json();
}

function normCourse(c) {
  const m = String(c).toUpperCase().replace(/\s+/g, " ").trim()
    .match(/^([A-Z]{2,5})\s*F\s*(\d{3})$/);
  return m ? m[1] + " F" + m[2] : null;
}

function gcalDates(startMs, endMs) {
  const f = (ms) => {
    // floating wall time in Asia/Kolkata
    const ist = new Date(ms + 5.5 * 3600e3);
    const p = (n) => String(n).padStart(2, "0");
    return ist.getUTCFullYear() + p(ist.getUTCMonth() + 1) + p(ist.getUTCDate()) +
      "T" + p(ist.getUTCHours()) + p(ist.getUTCMinutes()) + p(ist.getUTCSeconds());
  };
  return f(startMs) + "/" + f(endMs);
}

function parseUserWhen(s) {
  // Accept "2026-12-12 09:30", "2026-12-12T09:30", with optional seconds.
  const m = String(s || "").trim().match(/^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?/);
  if (!m) throw new Error("could not parse the date/time - use 'YYYY-MM-DD HH:MM' (IST)");
  return Date.UTC(+m[1], +m[2] - 1, +m[3], +m[4], +m[5], +(m[6] || 0)) - 5.5 * 3600e3;
}

export function buildServer(user, workerOrigin) {
  const server = new McpServer({
    name: "campuskit",
    version: VERSION,
    title: "campuskit (BITS Pilani deadlines)",
  });

  const feedUrl = payloadToFeedUrl(user);

  server.registerTool(
    "get_deadlines",
    {
      title: "Nalanda deadlines",
      description:
        "Fetch the user's live Nalanda (BITS Moodle) calendar and list what is due in the next N days. " +
        "Use this whenever the user asks what is due, what they have this week, when something closes, or asks you to plan around deadlines. " +
        "All times are IST and 'in N days' is computed on the server - quote them as given, never recompute dates yourself. " +
        "If the fetch fails, say so plainly and never invent deadlines.",
      inputSchema: z.object({
        days_ahead: z.number().int().min(1).max(90).default(14)
          .describe("how many days ahead to look (1-90, default 14)"),
        course: z.string().optional()
          .describe("optional filter, e.g. 'CHEM F214' or any word in the event title"),
      }),
    },
    async ({ days_ahead, course }) => {
      let events;
      try {
        events = parseIcs(await fetchFeed(feedUrl));
      } catch (e) {
        return errText("campuskit: " + e.message);
      }
      const now = Date.now();
      const until = now + days_ahead * 86400e3;
      const needle = course ? course.toUpperCase() : null;
      const sel = events
        .filter((ev) => ev.end ? ev.end >= now : ev.start >= now - 86400e3)
        .filter((ev) => ev.start <= until)
        .filter((ev) => !needle ||
          (ev.summary + " " + ev.description + " " + ev.categories.join(" ")).toUpperCase().includes(needle))
        .sort((a, b) => a.start - b.start);
      return text(deadlinesText(sel, now, days_ahead));
    }
  );

  server.registerTool(
    "timetable_lookup",
    {
      title: "AUGSD timetable and exam dates",
      description:
        "Look up courses in the official AUGSD class timetable extract (course lines as printed in the PDF, including midsem/compre dates and sessions when listed). " +
        "Use when the user asks when or where a class or exam is, e.g. 'when is my CHEM F213 compre'. " +
        "If no courses are passed, the tool derives course codes from the user's Nalanda feed. " +
        "The extract is regenerated each semester; say the extract date when you quote it.",
      inputSchema: z.object({
        courses: z.array(z.string()).max(12).optional()
          .describe("course codes like ['CHEM F214', 'MATH F211']; omit to use the ones found in the Nalanda feed"),
      }),
    },
    async ({ courses }) => {
      let wanted = (courses || []).map(normCourse).filter(Boolean);
      if (!wanted.length) {
        try {
          const feedText = await fetchFeed(feedUrl);
          const events = parseIcs(feedText);
          const blob = events.map((ev) => ev.summary + " " + ev.categories.join(" ") + " " + ev.description).join(" ");
          wanted = courseCodesInText(blob);
        } catch (e) {
          return errText("campuskit: could not derive courses from the Nalanda feed: " + e.message);
        }
        if (!wanted.length) {
          return text("No course codes found in the Nalanda feed. Ask the user which course codes (like CHEM F214) to look up.");
        }
      }
      let manifest;
      try {
        manifest = await loadManifest();
      } catch (e) {
        return errText("campuskit: " + e.message + ". The timetable extract lives on the campuskit site; try later.");
      }
      const found = [];
      const missing = [];
      for (const code of wanted.slice(0, 12)) {
        const file = manifest.courses && manifest.courses[code];
        if (!file) { missing.push(code); continue; }
        try {
          const r = await fetch(PAGES_BASE + "/data/tt/" + file, { signal: AbortSignal.timeout(FETCH_TIMEOUT_MS) });
          if (!r.ok) { missing.push(code); continue; }
          found.push("## " + code + "\n" + (await r.text()).trim());
        } catch { missing.push(code); }
      }
      let out = "AUGSD timetable extract dated " + (manifest.generated_at || "unknown") +
        " (source: " + (manifest.source_pdf || "AUGSD timetable PDF") + "). Times are IST.\n\n";
      out += found.length ? found.join("\n\n") : "(no matching course lines)";
      if (missing.length) out += "\n\nNo lines found for: " + missing.join(", ") + " - the code may not be in this semester's timetable; check the exact code.";
      if (out.length > MAX_CHARS) out = out.slice(0, MAX_CHARS - 40) + "\n... (truncated; ask for one course at a time)";
      return text(out);
    }
  );

  server.registerTool(
    "pyq_link",
    {
      title: "PYQ library link",
      description:
        "Return the BITS library past-year-papers page for a course. Use when the user asks for PYQs / previous year papers. " +
        "The user must open the link while signed in to the library site and can download the PDFs there; you cannot fetch the papers yourself.",
      inputSchema: z.object({
        course: z.string().describe("course code, e.g. 'CHEM F214'"),
        campus: z.string().default("Pilani").describe("campus name as used on the library site (default Pilani)"),
      }),
    },
    async ({ course, campus }) => {
      const code = normCourse(course);
      if (!code) return errText("campuskit: '" + course + "' does not look like a course code (expected something like CHEM F214).");
      const url = "https://library.bits-pilani.ac.in/me/pyq/" +
        encodeURIComponent(campus || "Pilani") + "/" + encodeURIComponent(code);
      return text(
        "PYQ library page for " + code + ":\n" + url + "\n\n" +
        "The user must open this while signed in to the BITS library site; the listing needs their sign-in, " +
        "then the paper PDFs download freely. Offer the link - do not claim to have downloaded anything."
      );
    }
  );

  server.registerTool(
    "calendar_link",
    {
      title: "Google Calendar add-event link",
      description:
        "Build a Google Calendar 'add event' link for something the user wants on their calendar (e.g. an eval spotted in mail). " +
        "Use after the user confirms they want the event. The link only pre-fills Google's page; the user presses Save. " +
        "Times are IST.",
      inputSchema: z.object({
        title: z.string().describe("event title"),
        start: z.string().describe("start, 'YYYY-MM-DD HH:MM' IST"),
        end: z.string().optional().describe("end, 'YYYY-MM-DD HH:MM' IST; defaults to one hour after start"),
        location: z.string().optional(),
        details: z.string().optional(),
      }),
    },
    async ({ title, start, end, location, details }) => {
      try {
        const s = parseUserWhen(start);
        const e = end ? parseUserWhen(end) : s + 3600e3;
        const q = new URLSearchParams({ action: "TEMPLATE", text: title, dates: gcalDates(s, e), ctz: "Asia/Kolkata" });
        if (location) q.set("location", location);
        if (details) q.set("details", details);
        return text(
          "Google Calendar add-event link (opens a prefilled event; the user still presses Save):\n" +
          "https://calendar.google.com/calendar/render?" + q.toString()
        );
      } catch (err) {
        return errText("campuskit: " + err.message);
      }
    }
  );

  server.registerTool(
    "campuskit_status",
    {
      title: "campuskit status and privacy",
      description:
        "Check whether the campuskit connector can reach Nalanda right now, whether a BITS ID is set, how old the timetable extract is, and get a one-line privacy summary. " +
        "Use when something seems stale or broken, or when the user asks how their data is handled.",
      inputSchema: z.object({}),
    },
    async () => {
      const t0 = Date.now();
      let feedLine;
      try {
        await fetchFeed(feedUrl);
        feedLine = "Nalanda feed: reachable, answered in " + (Date.now() - t0) + " ms.";
      } catch (e) {
        feedLine = "Nalanda feed: FAILED - " + e.message;
      }
      let ttLine;
      try {
        const manifest = await loadManifest();
        ttLine = "Timetable extract: dated " + (manifest.generated_at || "unknown") +
          ", " + Object.keys(manifest.courses || {}).length + " courses.";
      } catch {
        ttLine = "Timetable extract: not reachable right now.";
      }
      return text([
        "campuskit connector v" + VERSION,
        feedLine,
        ttLine,
        "BITS ID on file: " + (user.b ? user.b : "none (exam seating lookup needs one; re-enroll with it at " + SITE_GUIDE + ")"),
        "Privacy: this server stores nothing. Your Nalanda feed credentials travel encrypted inside your personal connector link and are used only to read your calendar when you ask. The link is read-only and only unlocks calendar data - do not share it.",
        "Fallback without Claude: " + workerOrigin + " (this same link) also serves a plain-text brief at /brief.txt instead of /mcp.",
      ].join("\n"));
    }
  );

  server.registerPrompt(
    "weekly_brief",
    {
      title: "Weekly deadline brief",
      description: "What is due in the next 7 days, with exam dates for those courses.",
    },
    () => ({
      messages: [{
        role: "user",
        content: {
          type: "text",
          text:
            "Use the campuskit tools to give me my week: first call get_deadlines for the next 7 days, " +
            "then call timetable_lookup for the courses that show up. Summarize what is due and when (keep the server's IST times and 'in N days' as given), " +
            "flag anything in the next 48 hours, and list upcoming exam dates you found. If any tool reports a failed fetch, say so instead of guessing.",
        },
      }],
    })
  );

  server.registerPrompt(
    "exam_mode",
    {
      title: "Exam countdown for one course",
      description: "Deadlines, exam date and PYQ link for one course.",
      argsSchema: z.object({
        course: z.string().describe("course code, e.g. CHEM F214"),
      }),
    },
    ({ course }) => ({
      messages: [{
        role: "user",
        content: {
          type: "text",
          text:
            "Help me get into exam mode for " + course + ". Use the campuskit tools: call get_deadlines filtered to " + course +
            " for the next 30 days, call timetable_lookup for " + course + " to find the compre/exam date and session, " +
            "and call pyq_link for " + course + ". Then give me a short countdown: exam date (if found), everything due before it, and the PYQ link. " +
            "Keep the server's IST times exactly as given. If a tool reports a failed fetch, say so instead of guessing.",
        },
      }],
    })
  );

  return server;
}
