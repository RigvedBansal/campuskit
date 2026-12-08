// Personal connector tokens: AES-GCM encrypted payload carried inside the
// connector URL path. The server stores nothing; the URL is the credential.
//
// Format: "k1" + base32lower( iv(12B) || ciphertext || gcm-tag(16B) )
// Payload: {"u": nalandaUserId, "a": nalandaAuthtoken,
//           "pw": preset_what, "pt": preset_time, "b": bitsId?}

const B32 = "abcdefghijklmnopqrstuvwxyz234567";

export function b32encode(bytes) {
  let bits = 0, value = 0, out = "";
  for (const b of bytes) {
    value = (value << 8) | b;
    bits += 8;
    while (bits >= 5) {
      out += B32[(value >>> (bits - 5)) & 31];
      bits -= 5;
    }
  }
  if (bits > 0) out += B32[(value << (5 - bits)) & 31];
  return out;
}

export function b32decode(str) {
  let bits = 0, value = 0;
  const out = [];
  for (const ch of String(str).toLowerCase()) {
    const idx = B32.indexOf(ch);
    if (idx === -1) throw new Error("bad base32 character");
    value = (value << 5) | idx;
    bits += 5;
    if (bits >= 8) {
      out.push((value >>> (bits - 8)) & 255);
      bits -= 8;
    }
  }
  return new Uint8Array(out);
}

export function decodeKey(env) {
  // CK_KEY is the base64 encoding of 32 random bytes, set with wrangler secret.
  const raw = atob(String(env.CK_KEY || "").trim());
  const key = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) key[i] = raw.charCodeAt(i);
  if (key.length !== 32) throw new Error("CK_KEY must be 32 bytes, base64-encoded");
  return key;
}

async function importAesKey(keyBytes, usages) {
  return crypto.subtle.importKey("raw", keyBytes, { name: "AES-GCM" }, false, usages);
}

export async function encryptToken(keyBytes, payload) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const key = await importAesKey(keyBytes, ["encrypt"]);
  const ct = new Uint8Array(await crypto.subtle.encrypt(
    { name: "AES-GCM", iv }, key, new TextEncoder().encode(JSON.stringify(payload))
  ));
  const blob = new Uint8Array(iv.length + ct.length);
  blob.set(iv, 0);
  blob.set(ct, iv.length);
  return "k1" + b32encode(blob);
}

export async function decryptToken(keyBytes, token) {
  const t = String(token || "").toLowerCase();
  if (!t.startsWith("k1")) throw new Error("unknown token version");
  const blob = b32decode(t.slice(2));
  if (blob.length < 12 + 16 + 1) throw new Error("token too short");
  const iv = blob.slice(0, 12);
  const ct = blob.slice(12);
  const key = await importAesKey(keyBytes, ["decrypt"]);
  let plain;
  try {
    plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv }, key, ct);
  } catch {
    throw new Error("token could not be decrypted (wrong or rotated key)");
  }
  const payload = JSON.parse(new TextDecoder().decode(plain));
  if (!payload || !/^\d+$/.test(String(payload.u)) || !/^[0-9a-f]{20,64}$/i.test(String(payload.a))) {
    throw new Error("token payload is malformed");
  }
  return payload;
}

const ALLOWED_WHAT = new Set(["all", "course", "groups", "user"]);
const ALLOWED_TIME = new Set([
  "weeknow", "monthnow", "monthupcoming", "recentupcoming", "custom",
]);

// Validate a Nalanda calendar export URL and shrink it to the payload fields.
export function feedUrlToPayload(feedUrl, bitsId) {
  let u;
  try {
    u = new URL(String(feedUrl || "").trim());
  } catch {
    throw new Error("that is not a URL");
  }
  if (u.protocol !== "https:" || u.hostname !== "nalanda.bits-pilani.ac.in" ||
      u.pathname !== "/calendar/export_execute.php") {
    throw new Error("only https://nalanda.bits-pilani.ac.in/calendar/export_execute.php URLs are accepted");
  }
  const userid = u.searchParams.get("userid") || "";
  const authtoken = u.searchParams.get("authtoken") || "";
  if (!/^\d+$/.test(userid)) throw new Error("the URL has no numeric userid");
  if (!/^[0-9a-f]{20,64}$/i.test(authtoken)) throw new Error("the URL has no valid authtoken");
  const pw = (u.searchParams.get("preset_what") || "all").toLowerCase();
  const pt = (u.searchParams.get("preset_time") || "recentupcoming").toLowerCase();
  const payload = {
    u: userid,
    a: authtoken.toLowerCase(),
    pw: ALLOWED_WHAT.has(pw) ? pw : "all",
    pt: ALLOWED_TIME.has(pt) ? pt : "recentupcoming",
  };
  if (bitsId) {
    const b = String(bitsId).replace(/\s+/g, "").toUpperCase();
    if (!/^20\d{2}[A-Z0-9]{7,11}$/.test(b)) {
      throw new Error("BITS ID should look like 2025A7PS0001P");
    }
    payload.b = b;
  }
  return payload;
}

export function payloadToFeedUrl(p) {
  const q = new URLSearchParams({
    userid: String(p.u),
    authtoken: String(p.a),
    preset_what: p.pw || "all",
    preset_time: p.pt || "recentupcoming",
  });
  return "https://nalanda.bits-pilani.ac.in/calendar/export_execute.php?" + q.toString();
}
