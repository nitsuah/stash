---
up: "[[repos/fire]]"
title: "fire · security-hardening"
source: https://github.com/nitsuah/fire/blob/main/docs/security-hardening.md
kind: repo-doc
repo: fire
---


# Security Hardening Plan

> 🧭 [fire](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · [Changelog](./CHANGELOG.md) · [Metrics](./METRICS.md) <!-- nav -->
>
> **Status:** Current hardening reference  
> **Last updated:** 2026-09-27  
> **See also:** [docs/prod-plan.md](prod-plan.md)

---

## Threat Model

fire is a locally self-hosted personal finance dashboard. It is **not designed for public internet exposure**. Its threat model is:

- **Primary:** Unauthorized local access — shared machine, physical access, or local network exposure via misconfigured Docker port binding
- **Secondary:** Injected content — malicious CSV files, webhook payloads, or JSONata expressions crafted to extract data or crash the server
- **Tertiary:** Dependency supply chain — npm package compromise in production deps

**Out of scope:** Nation-state actors, hardware attacks, OS-level compromise, browser extensions.

If you intend to expose this server beyond `localhost`, complete all Critical and High items before doing so.

---

## Current Security Inventory

### Implemented

| Control | Where | Strength |
|---|---|---|
| XSS prevention | `html-utils.js` `escHtml()` on all table renderers | Strong |
| CSRF prevention | OAuth `oauthState` consumed immediately on use | Strong |
| HMAC webhook verification | `crypto.timingSafeEqual` on raw request bytes | Strong |
| Atomic writes | write-to-tmp then `renameSync` | Strong |
| Write concurrency | `mutateState()` promise queue | Strong |
| Webhook secret suppression | `omitSecret()` on all list/get responses | Strong |
| Data encryption at rest | AES-256-GCM via `SYNC_MASTER_KEY` | Strong (opt-in) |
| Input validation | Non-empty strings, `Number.isFinite`, YYYY-MM-DD + UTC round-trip | Strong |
| JSONata sandbox | 5-second evaluation timeout with `finally` cleanup | Moderate |
| Session security | `httpOnly: true`, `sameSite: lax` | Moderate |
| API key gate | `X-Api-Key` header (required by default; `FIRE_AUTH_DISABLED=true` opt-out) | Strong |
| HTTPS on localhost | Caddy reverse proxy (`config/Caddyfile`, `tls internal`) via `config/docker-compose.yml` | Strong (opt-in — plain HTTP on 3001 still works directly) |
| MCP server is read-only | No tool calls `writeState`/`mutateState`; locked in by `tests/unit/mcp-server-read-only.test.mjs` | Strong |
| Global error handler | 500 JSON response — no stack trace exposed | Moderate |
| event delegation pattern | `data-*` attributes for onclick — no inline handler injection | Strong |
| Yahoo Finance abort | `AbortSignal.timeout(10000)` on all fetch calls | Moderate |

### Remaining Gaps

One row per roadmap item that still carries risk. Done items stay listed with the residual risk their fix leaves behind; full detail is under each `H-xx` heading below.

| ID | Gap | Status | Impact | Severity |
|---|---|---|---|---|
| H-01 | Rate limiting fails open: if `express-rate-limit` fails to load, both limiters become no-ops | Done (residual) | Brute-force / flooding protection silently disappears | Low |
| H-03 | `SESSION_SECRET` still has a development fallback (`a-very-secret-key`) | Partial | Session forgery if production is misconfigured | High |
| H-05 | Webhook body cap is the global 1 MB, not the planned 16 KB | Partial | Memory pressure from large webhook payloads | Low |
| H-06 | Webhook `sideGigLedger` fields are key-checked but not type/format-checked | Partial | Malformed ledger entries in state | Moderate |
| H-07 | CI audit gates production deps only (`--omit=dev`, high+); dev-dep vulns are not gated | Done (residual) | Dev-dep supply-chain issues merge unnoticed (see H-13 — those deps do reach the production image) | Low |
| H-12 | JSONata not statically analyzed | Open | Complex expression side effects | Low |
| H-13 | 6 moderate/critical dev dependency vulns | Open | Supply chain — the `config/Dockerfile` base stage runs a plain `npm install` (no `--omit=dev`) and the final image inherits that layer, so dev deps **are** present in the production image. Their presence does not establish that the deployed process reaches the vulnerable code paths. | Low |

---

## Hardening Roadmap

### Critical — Do before any external-facing deployment

---

#### H-01: Rate Limiting

**Status: Done.** `express-rate-limit` in `app/server.js`: a general limiter (300 req/min) and a sync limiter (30 req/min). If the package fails to load the limiter becomes a no-op, so keep it in `dependencies`.

**Gap (original):** No request rate limiting on any API endpoint.  
**Risk:** API key brute force, memory exhaustion via rapid state writes, webhook flooding.

```bash
npm install express-rate-limit
```

Apply in `app/server.js`:
```js
import rateLimit from 'express-rate-limit';

const apiLimiter = rateLimit({
  windowMs: 60 * 1000,
  limit: (req) => req.headers['x-api-key'] === process.env.FIRE_API_KEY ? 300 : 30,
  standardHeaders: 'draft-7',
  legacyHeaders: false,
});

const webhookLimiter = rateLimit({
  windowMs: 60 * 1000,
  limit: 60,
});

app.use('/api/sync/webhook', webhookLimiter);
app.use('/api', apiLimiter);
```

---

#### H-02: HTTPS via Caddy Reverse Proxy

**Status: Done.** See `config/Caddyfile` and the `caddy` service in `config/docker-compose.yml`.

**Gap:** Server binds HTTP on 0.0.0.0 inside its container. Any device on the LAN could reach the API and receive tokens in plaintext — adding Caddy alongside the *existing* `fire` service alone would not have closed this, since `fire`'s own port was still published to every host interface (`"3001:3001"`).  
**Fix:** Add Caddy as a TLS-terminating reverse proxy in docker-compose, **and** rebind `fire`'s published port to loopback only (`"127.0.0.1:3001:3001"`, not `"3001:3001"`) so Docker never forwards LAN traffic to it in the first place — regardless of what the container listens on internally. A full unpublish (`expose:` instead of `ports:`) was considered but rejected: `fire`'s port is the configured target for two real OAuth redirect callbacks (eBay, Google Drive — see README.md/.env.example/docs/integrations.md), which browsers reach directly after the provider's auth step; loopback-only binding keeps those working for same-machine use while still closing the LAN-reachability gap this item exists to fix.

`config/docker-compose.yml` addition:
```yaml
services:
  caddy:
    image: caddy:2-alpine
    ports:
      - "443:443"
      - "80:80"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile
      - caddy_data:/data
      - caddy_config:/config
    depends_on:
      - fire

volumes:
  caddy_data:
  caddy_config:
```

`config/Caddyfile` for localhost TLS:
```text
localhost {
  reverse_proxy fire:3001
  tls internal
}
```

For LAN IP access with a self-signed cert, add the IP to the Caddyfile and pin the cert in the browser. For a public domain with Let's Encrypt, replace `localhost` with the domain.

---

#### H-03: SESSION_SECRET Fail-Fast

**Status: Partial.** Production already rejects an unset secret and the `change_me_in_production` placeholder. The remaining gap is rejecting the explicit `a-very-secret-key` fallback, which is still used by the session middleware.

**Gap:** Server starts with a hardcoded fallback `'a-very-secret-key'` — a warning is logged but the server runs.  
**Fix:** Fail-fast in production mode.

In `app/server.js`, after session middleware setup:
```js
if (process.env.NODE_ENV === 'production' &&
    (!process.env.SESSION_SECRET || process.env.SESSION_SECRET === 'a-very-secret-key')) {
  console.error('FATAL: SESSION_SECRET must be a random string in production. Set it in .env.');
  process.exit(1);
}
```

---

### High — Implement in PROD Phase 3

---

#### H-04: FIRE_API_KEY Required by Default

**Status: Done.** See the `AUTH_DISABLED` fail-fast check and `/api` gate in `app/server.js`.

**Gap:** API key auth is opt-in; a fresh install has zero authentication.  
**Fix:** Flip the default. Require the key unless explicitly opted out.

In `app/server.js` API key middleware:
```js
const authRequired = process.env.FIRE_AUTH_DISABLED !== 'true';
if (authRequired) {
  // existing X-Api-Key check; fail if FIRE_API_KEY is unset too
  if (!process.env.FIRE_API_KEY) {
    console.error('FATAL: Set FIRE_API_KEY or set FIRE_AUTH_DISABLED=true for local-only use.');
    process.exit(1);
  }
}
```

Update `.env.example` to document the opt-out.

---

#### H-05: Webhook Payload Size Cap

**Status: Partial.** Every JSON body, webhooks included, is capped at 1 MB by the global `express.json({ limit: '1mb' })` in `app/server.js`. The tighter 16 KB cap on webhook routes below is still open.

**Gap (original):** Webhook receiver applies no body size limit. A large payload could exhaust server memory.  
**Fix:** Limit raw body capture to 16KB on webhook routes (before the existing HMAC check):

```js
// In app/routes/sync.js, before the webhook receiver middleware:
app.use(
  '/api/sync/webhook',
  express.raw({ type: '*/*', limit: '16kb' }),
);
```

---

#### H-06: Webhook sideGigLedger Field Validation

**Status: Partial.** The webhook validates required-key presence for ledger entries, but it does not yet enforce field types/formats. Full schema validation remains open.

**Gap:** Required keys are checked, but field types and formats are not (e.g. a non-numeric amount or a malformed date is accepted).  
**Fix:** Validate required fields before merging:

```js
function isValidLedgerEntry(e) {
  return (
    typeof e.id === 'string' && e.id.length > 0 &&
    typeof e.description === 'string' &&
    Number.isFinite(e.net) &&
    /^\d{4}-\d{2}-\d{2}/.test(e.date)
  );
}
```

Reject entries that fail validation with a 400 + descriptive error.

---

#### H-07: npm audit in CI

**Status: Done.** `.github/workflows/ci.yml` runs `npm audit --audit-level=high --omit=dev` on pushes to `main` and pull requests targeting `main`.

**Gap (original):** No automated vulnerability gate; regressions can silently enter production deps.  
**Fix:** Add to `.github/workflows/ci.yml`:

```yaml
- name: Audit production dependencies
  run: npm audit --audit-level=high --omit=dev
```

Fail the workflow on high/critical findings in production deps. Dev-only vulns are allowed-list candidates.

---

#### H-08: Security Headers (helmet.js)

```bash
npm install helmet
```

In `app/server.js` before route registration:
```js
import helmet from 'helmet';

app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'", "'unsafe-inline'", "cdn.jsdelivr.net"],
      styleSrc:  ["'self'", "'unsafe-inline'", "fonts.googleapis.com"],
      fontSrc:   ["'self'", "fonts.gstatic.com"],
      imgSrc:    ["'self'", "data:"],
      connectSrc: ["'self'", "query1.finance.yahoo.com", "finance.yahoo.com"],
    },
  },
  crossOriginEmbedderPolicy: false, // Chart.js CDN compatibility
}));
```

Headers added: `Strict-Transport-Security`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`.

---

### Medium — Implement in PROD Phase 3

---

#### H-09: SYNC_MASTER_KEY Rotation

**Gap:** No mechanism to rotate the encryption key — key compromise means either keeping the compromised key or losing the database.

**New endpoint:** `POST /api/admin/rotate-key` (gated by `FIRE_API_KEY`):
1. Accept `{ newKey: "64-hex-chars" }` in request body
2. Validate `newKey` format
3. Decrypt db.json with the current `SYNC_MASTER_KEY` in memory
4. Re-encrypt with `newKey` using AES-256-GCM with a fresh IV
5. Write atomically (tmp → rename)
6. Return `{ success: true }` — user updates env var and restarts container

The old key is never written to disk during rotation.

---

#### H-10: MCP Audit Log

**Gap:** No visibility into which LLM tools access what data, or when.

Write to `data/mcp-audit.log` (JSON Lines, append-only):
```json
{"ts":"2026-08-12T10:00:00.000Z","tool":"get_portfolio","responseBytes":2341}
```

**Never log:** response content, financial balances, or position values. Only metadata.

Rotate the log file when it exceeds 1MB (rename to `mcp-audit.log.1`, start fresh).

---

#### H-11: MCP Response Identifier Truncation

**Gap:** `get_accounts` and `get_portfolio` return account names verbatim — if an account name contains an account number, it passes through MCP to the LLM context.

**Fix:** In `app/mcp-server.mjs`, sanitize string fields before returning:
- Account names: strip numeric sequences > 6 digits
- Wallet addresses: truncate to `...` + last 8 chars
- Position descriptions: pass through (no numbers to strip)

This is defense-in-depth — properly named accounts ("Fidelity Brokerage") are not affected.

---

#### H-14: Google Drive backup/restore authorization matrix

**Gap (closed):** restore took a client-supplied `fileId` and fetched it with `alt=media` under the server's single Drive token, which reads *any* file that token can see — not just the ones this app uploaded. Nothing tied a restore to the backup folder.

**Authn/authz matrix, route by route** (`app/routes/backup.js`, mounted at `/api/backup`). Unless noted, every route sits behind the `app.use('/api', …)` gate in `app/server.js`, which requires `X-Api-Key` to equal `FIRE_API_KEY` (or `FIRE_AUTH_DISABLED=true`). That gate is also the CSRF boundary: browsers cannot set a custom header cross-origin without a CORS preflight this server never grants, and session cookies cannot reach the API on their own.

| Route | Method | Auth | Principal | Notes |
|---|---|---|---|---|
| `/drive/status` | GET | API key | single-user server | Reports configured flags only; no data, no token exposure |
| `/drive/authorize` | GET | API key | single-user server | Requires OAuth client + `SYNC_MASTER_KEY`; `req.session.driveOauthState` set from 16 random bytes |
| `/drive/callback` | GET | **exempt** | Google's redirect | Only exempt route here. Trust boundary is the session-held `state` compared before use, deleted immediately after; provider error text HTML-escaped |
| `/drive` | POST | API key | single-user server | Uploads the local DB encrypted under `SYNC_MASTER_KEY`; success only after verified read-back |
| `/drive/list` | GET | API key | single-user server | Lists the app's own folder only |
| `/drive/restore` | POST | API key | single-user server | `fileId` validated against `DRIVE_FILE_ID_RE`, then **must be in the backup folder** and untrashed (`assertBackupFileInFolder`) before any content is fetched |

Model: this is a single-user self-hosted server, so "cross-user" access is not a distinction the API draws — the one API key *is* the owner. What the routes must not allow is an authenticated caller (or a leaked key) reading arbitrary Drive content through the app's grant, and that is the ownership check above. The hosted function (`netlify/functions/gdrive-backup.mjs`) is stateless and holds no server-side token: the browser passes a sealed grant per request, so the same check exists mainly to stop a caller smuggling a non-backup file through it.

**Logging:** `console.error` calls log `err.message` and Google's safe error explanation only. `driveError` truncates provider text to 300 chars; no tokens, backup contents, or keys are logged (`decryptBackup` errors surface as codes, not key material).

**Regression tests:** `tests/unit/gdrive-backup.test.mjs` (outside-folder refusal, trashed refusal, no content fetch on refusal, no token in the error message) and `tests/unit/netlify-gdrive-backup.test.mjs` (hosted restore of an outside-folder file → 404 `gdrive_not_a_backup`, no `alt=media` call).

---

### Low — Implement opportunistically


---

#### H-12: JSONata Static Analysis

**Gap:** JSONata expressions are executed after a 5-second timeout but not statically analyzed for dangerous patterns.

**Options:**
- Allowlist expression forms (only field access + arithmetic — no `$eval`, no `$split` on secrets)
- Parse-only pass before execution to detect `$eval` or recursive calls

---

#### H-13: Resolve Dev Dependency Vulnerabilities (Audit: 2026-09-24)

6 moderate/critical vulnerabilities exist in dev deps. Both `config/Dockerfile` and the root `Dockerfile` run a plain `npm install` (no `--omit=dev`), so these dev deps are present in the image too (see the H-13 row above). Running `npm audit fix` for dev deps reduces noise and prevents tooling from being a vector.

Run:
```bash
npm audit fix --save-dev
# Review any breaking changes from major version bumps
```

---

## Penetration Testing Checklist

Run this before any external-facing deployment or after major changes to the sync layer.

### Authentication & Authorization

- [ ] All `/api/*` routes return `401` without valid `X-Api-Key` when key is configured
- [ ] Invalid session cookies are rejected (no 200 response to forged sessions)
- [ ] OAuth CSRF state tokens cannot be reused (send same callback request twice)
- [ ] Rate limiting triggers after threshold (send 35 rapid unauthenticated requests)
- [ ] Rate limit resets after time window (verify limiter uses sliding window, not fixed)

### Injection

- [ ] `POST /api/accounts` with `{ "name": "<script>alert(1)</script>" }` → `escHtml()` sanitizes in all rendered table cells
- [ ] `POST /api/sync/webhook/templates` with malicious JSONata expression (e.g., infinite recursion) → rejects or times out within 5s, no crash
- [ ] `POST /api/sync/webhook/:id` with payload > 16KB → 413 response
- [ ] `POST /api/cds` with `{ "maturity": "'; DROP TABLE cds; --" }` → YYYY-MM-DD validation rejects with 400
- [ ] `POST /api/accounts` with `{ "value": "Infinity" }` or `{ "value": NaN }` → `Number.isFinite` check rejects

### Information Disclosure

- [ ] `GET /api/sync/webhook-templates` does not include `secret` fields in any response
- [ ] Express error responses do not include stack traces (trigger a 500 and inspect response)
- [ ] MCP `get_accounts` does not include raw OAuth tokens
- [ ] `data/db.json` is encrypted when `SYNC_MASTER_KEY` is set (inspect the file directly)
- [ ] `data/tokens.json` is always encrypted (inspect after OAuth callback)

### Transport (when HTTPS/Caddy is enabled)

- [ ] HTTP requests redirect to HTTPS (`301` or `308`)
- [ ] `Strict-Transport-Security` header present on HTTPS responses
- [ ] No `Set-Cookie` without `Secure` flag on HTTPS
- [ ] No sensitive data in URL query parameters (confirm OAuth state is a session value, not URL param)

### Denial of Service

- [ ] Webhook endpoint rejects payloads > 16KB with `413 Payload Too Large`
- [ ] Rate limiter triggers and returns `429` after threshold
- [ ] JSONata evaluation with infinite recursion terminates within 5s
- [ ] `POST /api/state` with a 100MB JSON body is rejected by body-parser limit

### MCP-Specific

- [x] MCP server registers no write tools — see `tests/unit/mcp-server-read-only.test.mjs`: a name-based check, a byte-diff check that db.json is untouched after calling every registered tool (caught and fixed a real violation in `set_price_target_alert`), a write-syscall spy on `fs.writeFileSync`/`renameSync` (catches a same-content rewrite the byte-diff alone can't distinguish from never writing — flagged by CodeRabbit on PR #105), and a static check that the file never references `writeState`/`mutateState` at all
- [ ] MCP server does not make external network calls (run with network blocked; all 20 tools should still respond from db.json)
- [ ] MCP audit log records tool calls without logging response content

#### Hosted browser bridge (relay and browser host)

- [x] Relay stores nothing: `tests/unit/relay/relay-hygiene.test.mjs` fails if relay code imports or calls known storage APIs (fs, sqlite, Durable Object storage, alarms, KV, browser storage) or the hibernation API
- [x] No payload, token or session id reaches relay logs: the log sink only accepts a fixed list of event names (`tests/unit/relay/relay-hygiene.test.mjs`)
- [x] Browser enforces scope, expiry, idle, grace, rate and call sequencing independently of the relay: `tests/unit/bridge-host.test.mjs` (relay-supplied out-of-scope, replayed, late and over-rate calls are refused; a mismatched `READY` ends the session)
- [x] Session key is non-extractable and never persisted; a reload ends the session; only a metadata activity log is written (`tests/unit/bridge-host.test.mjs`)
- [x] OAuth: PKCE S256 required, exact `redirect_uri` match, `resource` checked, single-use 60 s codes, signed 24 h registrations and 5 min pending authorizations, no refresh tokens, token scope is the approved scope (`tests/unit/relay/oauth.test.mjs`)
- [x] Secrets compared in constant time (HMAC verify, token and PKCE comparisons); the relay HMAC key is a Worker secret and missing or short keys fail closed
- [ ] Deploy checks (owner-gated, with the Cloudflare deploy): confirm host request logs carry no bodies, confirm Durable Object keepalive behaviour on workerd, and rotate the relay HMAC key once to confirm registrations and pending authorizations then fail cleanly

---

## What We Intentionally Do Not Harden Against

- **Physical machine access** — if an attacker has shell access, all bets are off. Use OS-level full-disk encryption (BitLocker, FileVault) as the first line of defense.
- **Compromise of SYNC_MASTER_KEY** — back it up offline (password manager, printed paper). If lost, `db.json` is unrecoverable. If stolen without the key, the ciphertext is safe.
- **Browser extension access** — the browser SPA is only as isolated as the browser itself. Use a dedicated browser profile if high security is needed.
- **npm package tampering at install time** — use a lockfile (`package-lock.json`) and verify with `npm ci` in Docker builds. The Dockerfile already uses `npm ci`.
