// campuskit connector worker: routes
//   POST /enroll              -> make a personal connector link from a Nalanda feed URL
//   ANY  /u/<token>/mcp       -> MCP endpoint (add this URL as a custom connector in Claude)
//   GET  /u/<token>/brief.txt -> plain-text fallback brief (no Claude needed)
//   GET  /healthz             -> liveness
import { createMcpHandler } from "@modelcontextprotocol/server";
import { decodeKey, encryptToken, decryptToken, feedUrlToPayload, payloadToFeedUrl } from "./token.js";
import { buildServer, PAGES_BASE, VERSION } from "./server.js";
import { parseIcs } from "./ics.js";

const ALLOWED_ORIGINS = new Set([
  "https://rigvedbansal.github.io",
  "http://localhost",
  "http://127.0.0.1",
]);

function corsOrigin(request) {
  const o = request.headers.get("Origin");
  if (!o) return null;
  try {
    const u = new URL(o);
    if (ALLOWED_ORIGINS.has(u.origin)) return u.origin;
    if ((u.hostname === "localhost" || u.hostname === "127.0.0.1") && u.protocol === "http:") return u.origin;
  } catch { /* fall through */ }
  return null;
}

function corsHeaders(request) {
  const o = corsOrigin(request);
  const h = { "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Vary": "Origin" };
  if (o) h["Access-Control-Allow-Origin"] = o;
  return h;
}

function json(data, status = 200, extra = {}) {
  return new Response(JSON.stringify(data, null, 2) + "\n", {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...extra },
  });
}

function notFoundToken() {
  return new Response(
    "campuskit: this connector link is not valid. It may be old (links stop working when the server key rotates) " +
    "or copied incompletely. Make a fresh one at " + PAGES_BASE + "/#claude-connector and update the connector URL in Claude.",
    { status: 404, headers: { "Content-Type": "text/plain; charset=utf-8" } }
  );
}

async function handleEnroll(request, env) {
  const cors = corsHeaders(request);
  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: cors });
  }
  if (request.method !== "POST") {
    return json({ error: "POST a JSON body: {\"feedUrl\": \"...\", \"bitsId\": \"optional\"}" }, 405, cors);
  }
  if (!corsOrigin(request) && request.headers.get("Origin")) {
    return json({ error: "this origin is not allowed to enroll" }, 403, cors);
  }
  let body;
  try {
    body = await request.json();
  } catch {
    return json({ error: "body must be JSON: {\"feedUrl\": \"...\", \"bitsId\": \"optional\"}" }, 400, cors);
  }
  // Never log the request body anywhere: it contains a Nalanda credential.
  let payload;
  try {
    payload = feedUrlToPayload(body.feedUrl, body.bitsId);
  } catch (e) {
    return json({ error: e.message }, 400, cors);
  }
  // Prove the feed works before minting a link.
  try {
    const resp = await fetch(payloadToFeedUrl(payload), {
      headers: { "User-Agent": "campuskit-connector/0.1 (enrollment check; read-only)" },
      signal: AbortSignal.timeout(8000),
    });
    if (!resp.ok) {
      return json({
        error: "Nalanda answered HTTP " + resp.status + " for that feed URL. Make a fresh calendar URL on Nalanda's export page (or with the bookmark) and try again.",
      }, 400, cors);
    }
    const textBody = await resp.text();
    if (!textBody.includes("BEGIN:VCALENDAR")) {
      return json({
        error: "that URL did not return a Nalanda calendar. Use the full export URL - the campuskit Nalanda bookmark copies it for you.",
      }, 400, cors);
    }
  } catch {
    return json({ error: "could not reach Nalanda to verify the feed. Nalanda may be down - try again in a bit." }, 502, cors);
  }
  const token = await encryptToken(decodeKey(env), payload);
  const origin = new URL(request.url).origin;
  const mcpUrl = origin + "/u/" + token + "/mcp";
  return json({
    connector_url: mcpUrl,
    brief_url: origin + "/u/" + token + "/brief.txt",
    setup: "In Claude: Customize > Connectors > Add custom connector, paste the connector_url, choose no sign-in. Then ask Claude things like 'what is due this week'.",
    note: "This link is your credential: it is read-only and only reads your Nalanda calendar, but do not share it. The server stores nothing; if the server key rotates, links stop working and you enroll again.",
  }, 200, cors);
}

async function handleBrief(token, env) {
  let payload;
  try {
    payload = await decryptToken(decodeKey(env), token);
  } catch {
    return notFoundToken();
  }
  const feedUrl = payloadToFeedUrl(payload);
  let events;
  try {
    const resp = await fetch(feedUrl, {
      headers: { "User-Agent": "campuskit-connector/0.1 (brief; read-only)" },
      signal: AbortSignal.timeout(8000),
    });
    if (!resp.ok) throw new Error("HTTP " + resp.status);
    const body = await resp.text();
    if (!body.includes("BEGIN:VCALENDAR")) throw new Error("not a calendar - the feed link likely expired");
    events = parseIcs(body);
  } catch (e) {
    return new Response(
      "campuskit brief: could not fetch the Nalanda feed (" + e.message + "). Nalanda may be down, or the feed link expired - make a fresh one at " + PAGES_BASE + "/#claude-connector.",
      { status: 502, headers: { "Content-Type": "text/plain; charset=utf-8" } }
    );
  }
  const now = Date.now();
  const until = now + 14 * 86400e3;
  const sel = events
    .filter((ev) => (ev.end ? ev.end >= now : ev.start >= now - 86400e3) && ev.start <= until)
    .sort((a, b) => a.start - b.start);
  const fmt = new Intl.DateTimeFormat("en-IN", {
    timeZone: "Asia/Kolkata", weekday: "short", day: "numeric", month: "short",
    hour: "numeric", minute: "2-digit", hour12: true,
  });
  const lines = sel.map((ev) => "- " + fmt.format(new Date(ev.start)) + " IST: " + ev.summary +
    (ev.categories.length ? " [" + ev.categories.join(", ") + "]" : ""));
  const body = "campuskit brief - Nalanda deadlines, next 14 days (fetched " +
    fmt.format(new Date(now)) + " IST)\n\n" +
    (lines.length ? lines.join("\n") : "(nothing due in the next 14 days)") +
    "\n\nTimes are IST. Read-only; the server stores nothing. More: " + PAGES_BASE + "/";
  return new Response(body, { headers: { "Content-Type": "text/plain; charset=utf-8" } });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const path = url.pathname;

    if (path === "/healthz") {
      return json({ ok: true, service: "campuskit-connector", version: VERSION });
    }
    if (path === "/enroll") {
      return handleEnroll(request, env);
    }
    const m = path.match(/^\/u\/(k1[a-z2-7]+)\/(mcp|brief\.txt)$/);
    if (m) {
      const [, token, kind] = m;
      if (kind === "brief.txt") {
        return handleBrief(token, env);
      }
      let payload;
      try {
        payload = await decryptToken(decodeKey(env), token);
      } catch {
        return notFoundToken();
      }
      // Fresh stateless MCP server per request, with the decrypted user closed over.
      const handler = createMcpHandler(() => buildServer(payload, url.origin), {
        onerror: () => { /* never log request data: URLs carry tokens */ },
      });
      return handler.fetch(request, env, ctx);
    }
    if (path === "/" || path === "") {
      return json({
        service: "campuskit-connector",
        version: VERSION,
        guide: PAGES_BASE + "/#claude-connector",
        source: "https://github.com/RigvedBansal/campuskit",
      });
    }
    return json({ error: "not found", guide: PAGES_BASE + "/#claude-connector" }, 404);
  },
};
