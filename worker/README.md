# campuskit connector worker

A stateless MCP server on Cloudflare Workers free tier. Friends add it to
their own Claude (free plan, web + phone app) as a custom connector; Claude
then reads their live Nalanda deadlines, the AUGSD timetable extract, and
hands back PYQ / calendar links when they ask.

The server stores nothing: each friend's Nalanda feed credentials travel
AES-GCM-encrypted inside their personal connector URL (`/u/<token>/mcp`).
The one server secret is `CK_KEY`, used only to encrypt/decrypt those URLs.

## Develop

```bash
npm install
cp .dev.vars.example .dev.vars   # put a random base64 32-byte CK_KEY in it
npm test                         # token + ICS unit tests
npx wrangler dev                 # local server on http://localhost:8787
```

Smoke-test the MCP endpoint locally (initialize, tools/list, tools/call) with
curl; see git history for examples.

## Deploy

```bash
npx wrangler deploy
npx wrangler secret put CK_KEY   # paste: openssl rand -base64 32
```

Then set `CK_API` in `../docs/index.html` to the worker's origin
(`https://campuskit.<your-subdomain>.workers.dev`) and push, so the site's
"Connect your Claude" card can enroll people.

## Routes

- `POST /enroll` - body `{"feedUrl": "...", "bitsId": "optional"}`;
  validates the Nalanda export URL, fetches it once to prove it works, and
  returns the personal connector URL. CORS is limited to the campuskit site.
- `/u/<token>/mcp` - the MCP endpoint (this is the connector URL).
- `/u/<token>/brief.txt` - plain-text next-14-days brief; works without
  Claude (fallback for anything the connector cannot do).
- `/healthz` - liveness.

## Rules that keep this safe

- Never log request bodies or full URLs - tokens are credentials.
  `wrangler.toml` disables Workers Logs; keep it that way.
- Never answer 401 on the MCP route (Claude's client starts an OAuth dance).
  Bad tokens get a 404 with re-enroll instructions.
- Tools are read-only and every answer stays under ~3,000 characters (free
  Claude message limits).
- Rotating `CK_KEY` revokes every issued link at once.
