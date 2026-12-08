# Security

- campuskit is **read-only**. It never writes to Nalanda, ERP, AUGSD, or your
  mail. If any version ever asks for your BITS password, do not enter it and
  report it immediately.
- Never commit tokens, calendar URLs, or student data. Tests run on fixtures.
- Report vulnerabilities by opening a GitHub issue with the prefix
  `[security]` (leave out secrets and personal data), or contact the
  maintainer through their GitHub profile.

## Connector worker

- The connector server (`worker/`) is read-only and stateless; its one secret
  is `CK_KEY`, the AES-GCM key that protects friends' personal connector
  URLs. It lives only as a Cloudflare Workers secret.
- Rotating `CK_KEY` (`wrangler secret put CK_KEY` with a fresh random key)
  revokes every issued connector link at once; friends re-enroll from the
  campuskit page. Rotate it if you suspect any leak.
- The Cloudflare account that hosts the worker can rewrite the code, so it is
  a trust point: protect it with 2FA (same for the GitHub account hosting
  this repo).
