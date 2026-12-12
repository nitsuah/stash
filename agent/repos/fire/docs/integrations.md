---
up: "[[repos/fire]]"
title: "fire · integrations"
source: https://github.com/nitsuah/fire/blob/main/docs/integrations.md
kind: repo-doc
repo: fire
---


# Integrations Reference

> 🧭 [fire](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · [Changelog](./CHANGELOG.md) · [Metrics](./METRICS.md) <!-- nav -->
>
> **Status:** Reference / current implementation  
> **Last updated:** 2026-10-08  
> **See also:** [docs/prod-plan.md](prod-plan.md), [docs/backend-sync-architecture.md](backend-sync-architecture.md), [docs/integration-status-matrix.md](integration-status-matrix.md) — what each connector reports about itself in both deploy modes

This document describes every planned external integration — what credentials are needed, what data is fetched, and what setup is required.

---

## eBay API

**Purpose:** Automatically import completed sales into the side gig ledger.  
**Phase:** PROD Phase 1 — **Live** (self-hosted Express + browser-only Netlify Functions)  
**Auth type:** OAuth 2.0 Authorization Code

### Setup

1. Register at [developer.ebay.com](https://developer.ebay.com)
2. Create a new application → select **REST APIs**
3. Set redirect URI to `http://localhost:3001/api/sync/ebay/callback`
4. Copy **Client ID** and **Client Secret** from the application credentials page
5. Start in **Sandbox** environment and switch to **Production** after testing

### Env Vars

```dotenv
EBAY_CLIENT_ID=       # From eBay developer application
EBAY_CLIENT_SECRET=   # From eBay developer application
EBAY_REFRESH_TOKEN=   # Generated during initial OAuth flow; long-lived
EBAY_ENVIRONMENT=sandbox  # Change to "production" after testing
SYNC_MASTER_KEY=      # 64 hex chars — required to encrypt stored OAuth tokens
```

### What's Fetched

- Completed orders from the [Order API v1](https://developer.ebay.com/api-docs/sell/fulfillment/resources/order/methods/getOrders)
- Fields used: `orderId`, `creationDate`, `pricingSummary.total`, `lineItems[].title`, `lineItems[].deliveryCost`
- Mapped to `sideGigLedger` entries: platform=ebay, date=creationDate, gross=total, description=item title
- Deduplication: `orderId` used as the stable upstream ID

### OAuth Scope

`https://api.ebay.com/oauth/api_scope/sell.fulfillment.readonly` — read-only access to order data.

### Current Implementation Status

- ✅ OAuth authorize endpoint: `GET /api/sync/ebay/authorize`
- ✅ OAuth callback endpoint: `GET /api/sync/ebay/callback`
- ✅ Sync endpoint: `POST /api/sync/ebay/sync`
- ✅ Status check endpoint: `GET /api/sync/ebay/status` (returns connected state, last sync, environment)
- ✅ Settings page UI with connection status display
- ⏳ Requires `EBAY_CLIENT_ID`, `EBAY_CLIENT_SECRET`, `SYNC_MASTER_KEY` environment variables to function
- ✅ Revoked access: if a token refresh fails with `invalid_grant` (the user disconnected the app or closed/deleted their eBay account), sync returns `401 {"code":"ebay_revoked"}`. The stored tokens and the ledger rows the Order API sync created (`id` exactly `ebay-<orderId>`; uploaded report rows are `ebay-csv-…` and are kept) are then deleted: on the server in self-hosted mode, and in `localStorage` in browser-only mode. The user gets an alert. Manually logged sales and uploaded CSV reports are kept.

### Browser-only deploy (Netlify Functions)

lifefire.netlify.app has no Express server, so `netlify.toml` rewrites the eBay
routes to Netlify Functions in `netlify/functions/`. The public paths stay the same.
The Functions and the Express routes share one implementation (`app/lib/ebay-handlers.js`,
`app/lib/ebay-connector.js`).
The Functions use the modern Netlify signature (`export default (req: Request) => Response`,
`.mjs`), not the Lambda-compatible `exports.handler` format. The Lambda-compatible
format caps a site's env vars at 4KB, and lifefire exceeds that.

| Public path | Function | Notes |
|---|---|---|
| `GET /api/sync/ebay/authorize` | `ebay-authorize` | Redirects to eBay; CSRF `state` in a 10-min HttpOnly cookie |
| `GET /api/sync/ebay/callback` | `ebay-callback` | Exchanges the code, stores the tokens **encrypted with `SYNC_MASTER_KEY`** in HttpOnly grant cookies (`ebay_grant.*`, path `/api/sync/ebay`), and returns `/#ebay-connected=cookie`. The SPA accepts the result only if this tab started the connect (a per-attempt nonce) |
| `POST /api/sync/ebay/sync` | `ebay-sync` | Reads the grant cookie; returns ledger `entries` and rewrites the cookie when tokens are refreshed. The SPA merges the entries into `localStorage` |
| `GET/POST /api/sync/ebay/marketplace-account-deletion` | `ebay-marketplace-account-deletion` | See below |
| `GET /api/sync/ebay/status` | `ebay-status` | Express returns `configured`/`connected`/`lastSyncOutcome`; the Netlify function returns `configured` only. Hosted connection state stays in the sealed browser blob; hosted outcome persistence is pending #326 |

No eBay data is stored server-side. The encrypted grant lives in HttpOnly,
`SameSite=Strict` cookies scoped to `/api/sync/ebay` (split into chunks when
large; see `app/lib/grant-cookie.js`), so page scripts never hold it. The
`localStorage` key `fire_tracker_ebay_token` keeps only the marker `cookie`
(kept out of JSON backups). A browser that still holds a sealed blob from
before this change sends it once; the Function moves it into the cookie and
answers with the marker. Status and the sync on/off toggle are computed in the
browser in this mode (`app/lib/side-gig.js`).

Netlify environment variables (Site configuration → Environment variables):

| Variable | Value |
|---|---|
| `EBAY_CLIENT_ID` / `EBAY_CLIENT_SECRET` | Production keyset |
| `EBAY_ENVIRONMENT` | `production` |
| `EBAY_REDIRECT_URI` | Your eBay **RuName** (User Tokens → "Get a Token from eBay via Your Application"), with its *auth accepted URL* set to `https://lifefire.netlify.app/api/sync/ebay/callback` |
| `SYNC_MASTER_KEY` | 64 hex chars (`openssl rand -hex 32`). Rotating it disconnects every browser (the sync returns `ebay_token_invalid` and the user reconnects) |
| `EBAY_VERIFICATION_TOKEN` | 32–80 chars of `[A-Za-z0-9_-]` (`openssl rand -hex 32`) |
| `EBAY_NOTIFICATION_ENDPOINT_URL` | `https://lifefire.netlify.app/api/sync/ebay/marketplace-account-deletion` |

---

### Marketplace Account Deletion (required by eBay)

eBay requires every production app to expose a notification endpoint for
Marketplace Account Deletion/Closure. This app serves one at
`/api/sync/ebay/marketplace-account-deletion` (exempt from the API-key gate,
since eBay's servers call it):

- **GET `?challenge_code=…`** — eBay's handshake. The response is
  `{ "challengeResponse": sha256(challengeCode + verificationToken + endpointUrl) }` (hex).
- **POST** — a `MARKETPLACE_ACCOUNT_DELETION` notification. The handler deletes
  the locally stored eBay tokens, turns eBay sync off, and only then returns
  `200 {"status":"acknowledged"}`; any cleanup failure returns 500 so eBay retries.

Configuration (all in `.env`):

| Variable | Meaning |
|---|---|
| `EBAY_VERIFICATION_TOKEN` | 32–80 characters; must match what you enter in the eBay Developer Portal |
| `EBAY_NOTIFICATION_ENDPOINT_URL` | The exact public HTTPS URL registered with eBay (it is part of the challenge hash) |
| `EBAY_REDIRECT_URI` | OAuth callback; defaults to the request's own host/protocol behind the Caddy proxy |

This endpoint must be reachable from the public internet over HTTPS, so it
can't be verified end to end from a laptop — register the URL in the portal
(or use a tunnel while developing). The handshake and notification logic are
covered by unit and route tests.
Every deletion notification's `X-EBAY-SIGNATURE` header is verified before
anything is purged: the connector fetches eBay's public key for the header's
`kid` from the Notification API (so `EBAY_CLIENT_ID`/`EBAY_CLIENT_SECRET` are
required; keys are cached for an hour) and checks the ECDSA signature over the
raw body, falling back to `JSON.stringify(body)`, the form eBay's SDKs sign.
Missing/invalid signatures and unknown `kid`s get `412`; if the key can't be
fetched the endpoint answers `503` so eBay retries.

On the **Netlify Function** the rules differ, because that deploy stores no eBay user data:

- If `EBAY_VERIFICATION_TOKEN` or `EBAY_NOTIFICATION_ENDPOINT_URL` is missing, the Function returns `500` and logs which variable is missing. It never hashes with an empty token.
- A valid notification is acknowledged with `200` and nothing is purged. The log line contains only the topic and `notificationId`, never the username or user ID.
- The signature is still verified when `EBAY_CLIENT_ID`/`EBAY_CLIENT_SECRET` are set. Without them the Function acknowledges after checking the payload shape; since there is nothing to purge, a forged notification has no effect.
- Removing eBay data from users' browsers is the `ebay_revoked` cleanup above; a server push can't reach a browser.

**Go-live steps (production keyset):**

1. In Netlify, set `EBAY_VERIFICATION_TOKEN` (`openssl rand -hex 32`) and `EBAY_NOTIFICATION_ENDPOINT_URL` (see the table above).
2. Deploy.
3. Check the hash: `curl "https://lifefire.netlify.app/api/sync/ebay/marketplace-account-deletion?challenge_code=test"` must return the same value as `printf '%s' "test$EBAY_VERIFICATION_TOKEN$EBAY_NOTIFICATION_ENDPOINT_URL" | sha256sum`.
4. developer.ebay.com → Application Keys → Production keyset → Notifications → Marketplace Account Deletion: enter an alert email, the endpoint URL and the verification token → Save → Send Test Notification.

### Sales-report CSV upload

Besides the API sync, the Side Gig Ledger accepts eBay Seller Hub
*Listings sales report* CSVs (Seller Hub → Performance → Sales → Download).
Revenue is item sales plus shipping paid by the buyer; expenses are total
selling costs plus shipping labels you bought. Rows are keyed by eBay item ID
plus the report's date range: re-uploading a report is skipped, and a later
report whose range contains an earlier one replaces those rows.

## Etsy Open API v3

**Purpose:** Import paid Etsy orders (shop receipts) into the Side Gig Ledger.  
**Phase:** Live (self-hosted Express + browser-only Netlify Function)  
**Auth type:** OAuth 2.0 Authorization Code with PKCE (S256)  
**Scopes:** `transactions_r shops_r` (read-only)

### Setup

1. Register an app at [etsy.com/developers](https://www.etsy.com/developers/your-apps) and wait for it to be approved for personal access.
2. Add the callback URL as an allowed redirect: `https://<your-host>/api/sync/etsy/callback` (self-hosted, e.g. `http://localhost:3001/api/sync/etsy/callback`) or `https://lifefire.netlify.app/api/sync/etsy/callback`.
3. Copy the **keystring** (and the **shared secret** if your app has one).

### Env Vars

```dotenv
ETSY_CLIENT_ID=       # App keystring (public client id; PKCE, no secret in the token exchange)
ETSY_SHARED_SECRET=   # Optional. When set, API calls send x-api-key: keystring:shared_secret
ETSY_REDIRECT_URI=    # Optional. Defaults to <request origin>/api/sync/etsy/callback
SYNC_MASTER_KEY=      # 64 hex chars — seals the PKCE cookie and encrypts the tokens
```

### Flow

| Path | Self-hosted (`app/routes/etsy.js`) | Browser-only (`netlify/functions/etsy.mjs`) |
|---|---|---|
| `GET /api/sync/etsy/authorize` | Redirects to `https://www.etsy.com/oauth/connect` with a PKCE challenge; state + verifier ride in a sealed, 10-minute HttpOnly cookie (`etsy_oauth`, path `/api/sync/etsy`) | Same |
| `GET /api/sync/etsy/callback` | Checks state, exchanges the code with the verifier, saves the tokens to `tokens-etsy.json` (AES-256-GCM via `app/lib/token-store.js`, like eBay), returns to `/#etsy-connected=stored`. Exempt from the API-key gate; the sealed cookie is its trust boundary | Same exchange; stores the tokens **sealed with `SYNC_MASTER_KEY`** in HttpOnly grant cookies (`etsy_grant.*`, path `/api/sync/etsy`) and returns `/#etsy-connected=cookie`. The page never holds the grant; `fire_tracker_etsy_token` (not in `fire_tracker_state` or its backups) keeps only the marker |
| `POST /api/sync/etsy/sync` | Pulls receipts, merges new ones into the server ledger, records the last sync | Body `{since?}`; reads the grant cookie, returns `entries`, and rewrites the cookie when tokens rotated or the shop id was looked up. The SPA merges the entries into `localStorage` |
| `GET /api/sync/etsy/status`, `POST /api/sync/etsy/toggle` | Server routes | **Browser-only fallback:** computed/stored in the browser (`app/lib/etsy-sync.js`); the Function answers `404` for these |
| `POST /api/sync/etsy/disconnect` | Server route | Clears the grant cookie |

The SPA only accepts an `#etsy-connected=` / `#etsy-error=` result when this tab started the connect (a `sessionStorage` marker), like eBay and CoinTracker.

### What's Fetched

- `GET /v3/application/users/me` once, for the `shop_id` (stored with the tokens).
- `GET /v3/application/shops/{shop_id}/receipts?was_paid=true&sort_on=created&sort_order=asc` (100 per page, at most 10 pages per sync). Later syncs pass `min_created` = last sync − 7 days; dedupe drops the overlap. A sync that hits the 10-page cap reports `truncated` and stores a resume point (the newest receipt it read, `resumeFrom` in the token store or `fire_tracker_etsy_resume_from` in the browser); the next sync starts there, so a large backlog is read across several syncs instead of being skipped.
- A 401 from the API after a successful refresh (e.g. a wrong keystring/shared secret) returns `etsy_unauthorized` and keeps the connection, the refreshed tokens and the synced rows; only `invalid_grant` (`etsy_revoked`) or an unreadable blob (`etsy_token_invalid`) drops them.
- Access tokens last an hour and are refreshed ahead of expiry or once on a 401; Etsy rotates refresh tokens, so a refreshed grant is always saved (or handed back to the browser) even when the sync then fails.

### Ledger mapping

| Ledger field | Source |
|---|---|
| `id` | `etsy-<receipt_id>` (stable upstream id; dedupe key). `etsyReceiptId` keeps the raw id |
| `date` | `create_timestamp` (UTC date) |
| `desc` | First transaction title, plus `(+N more)` for multi-item orders |
| `category` | `Etsy` |
| `revenue` | `grandtotal − total_tax_cost − total_vat_cost − refunds` (sales tax Etsy collects and remits is not income) |
| `expenses` | **Estimated** from Etsy's US fee schedule: $0.20 listing × quantity + 6.5% of revenue + (3% of grandtotal + $0.25) processing. Flagged `feesEstimated: true`; receipts carry no fee data, and the exact figures (Etsy Ads, Offsite Ads, currency conversion) are on the shop's monthly statement |
| `basisType` | Left unset for the user to tag (bought to resell / personal / gift / free) |

Canceled, unpaid and fully refunded receipts are skipped; partial refunds reduce revenue.

### Revocation and disconnect

- A refresh rejected with `invalid_grant` returns `401 {"code":"etsy_revoked"}`. The tokens and the rows the receipts sync created (`id` exactly `etsy-<receiptId>`) are deleted, on the server or in the browser. Manually logged Etsy sales are kept.
- **Disconnect** forgets the tokens only; synced sales stay in the ledger (they are the user's records, with any tax tags and costs).
- Rotating `SYNC_MASTER_KEY` disconnects browser-only users (`etsy_token_invalid`); they reconnect.

### UI

Side Hustle Hub → **Etsy Sales Sync** card, and Settings → **Marketplace Connections**: connected/disconnected state, last sync, Sync Now, Disconnect and an on/off toggle (`etsySyncEnabled`).

## Mercari, Poshmark and FB Marketplace (CSV import)

None of these has a public seller API, so sales come in through the Side Gig Ledger's **Upload sales report (CSV)** button (the same button as the eBay Seller Hub report). The file type is detected from its header row; parsing lives in `app/lib/marketplace-reports.js` (pure functions shared by the browser and Vitest). Nothing leaves the browser, so this works identically on the self-hosted and the browser-only deploy.

None of these exports is documented, so every column is matched through a list of aliases (exact header first, then prefix) and a file is only accepted when its required columns are found. **Assumed columns:**

| Platform | Detected by | Columns read (first alias shown) | Revenue / expenses |
|---|---|---|---|
| **Mercari** (Sales history export, mercari.com → Account → Sales → Download) | a header containing `Mercari`, or `Net Seller Proceeds` | `Item Id`, `Item Title`, `Sold Date`, `Item Price`*, `Buyer Shipping Fee`, `Seller Shipping Fee`, `Mercari Selling Fee`, `Payment Processing Fee Charged To Seller`, `Shipping Adjustment Fee`, `Penalty Fee`, `Net Seller Proceeds`, `Order Status`, `Canceled Date` | revenue = item price + buyer shipping; expenses = the fee/label columns, else revenue − net proceeds, else 10% (flagged estimated) |
| **Poshmark** (Sales report, Account → My Sales Report) | a header containing `Poshmark`, or `Net Earnings` with an `Order …` column | `Order Id`, `Listing Title`, `Order Date`, `Order Price`*, `Poshmark Fee`, `Seller Shipping Discount`, `Upgraded Shipping Label Fee`, `Net Earnings`, `Order Status` | revenue = order price; expenses = fee column + discounts, else price − net earnings, else $2.95 / 20% (flagged estimated) |
| **FB Marketplace** (no export; fill in [`app/templates/fb-marketplace-sales.csv`](../app/templates/fb-marketplace-sales.csv), linked as **FB CSV template**) | `Date`, `Item` and `Sale Price` columns | `Date`*, `Item`*, `Sale Price`*, `Shipping Charged`, `FB Fees`, `Shipping Cost`, `Item Cost`, `Tax Tag`, `Order ID` | revenue = sale price + shipping charged; expenses = FB fees + shipping cost; `Item Cost` → cost basis; `Tax Tag` (`business`/`personal`/`gift`/`free`) → tax tag |

\* required. Rows whose status mentions canceled/refunded/returned (or with a Mercari canceled date) are skipped. Mercari and Poshmark rows are left untagged for the user.

**Dedupe.** Rows are keyed `mercari-<Item Id>`, `poshmark-<Order Id>`, `fb-<Order ID>`. A row with no id gets `<platform>-csv-<hash of date|title|revenue>-<n>`, where `n` counts identical rows within the file, so re-uploading the same export maps every row to the same id. Rows already in the ledger are skipped, which keeps any tax tag or cost entered on them.

If an export doesn't import, its headers differ from the assumptions above: open an issue with the header row (no sales data needed).

## CoinTracker (Wallet Discovery & Balances)

**Purpose:** Offer read-only wallet and exchange-account balance/holding suggestions so users can add selected CoinTracker wallets without re-entering addresses or chains.
**Status:** Implemented and optional. Live-tested 2026-10-01: login works, but the MCP server needs `mcp:read`, which CoinTracker grants only to accounts enrolled in MCP early access (see "Token audience" below).
**Auth type:** OAuth 2.1 Authorization Code + PKCE, public client, dynamic client registration

### What CoinTracker offers

CoinTracker has **no public REST API and no personal read token**. Its only programmatic surface is the remote MCP server at `https://mcp.cointracker.com/mcp`, which accepts only OAuth bearer tokens. Its metadata (`/.well-known/oauth-protected-resource`) names the Auth0 tenant `https://login.cointracker.com/` and the scopes `mcp:read`/`mcp:write`. The tenant supports dynamic client registration (`/oidc/register`), PKCE `S256`, public clients (`token_endpoint_auth_method: none`), refresh tokens (`offline_access`) and revocation. CoinTracker describes MCP as read-only and, as of 2026-10, in early access for paid plans. A `403` from the MCP server is reported as "CoinTracker MCP may require a paid plan or early access".

The Cloudflare layer in front of CoinTracker rejects the default Node/undici user agent with `403`, so every server-side request sends `User-Agent: fire-tracker/…`. The MCP endpoint has no CORS, so the browser can't call it directly and the server brokers every call.

### Flow (identical on Express and Netlify)

| Path | What it does |
|---|---|
| `GET /api/sync/cointracker/authorize` | Registers a public client (or uses `COINTRACKER_CLIENT_ID`), creates the PKCE verifier and `state`, stores them in a 10-minute **encrypted** HttpOnly cookie, and redirects to CoinTracker |
| `GET /api/sync/cointracker/callback` | Checks `state`, exchanges the code with the verifier, seals `{access, refresh, expiry, client_id}` with `SYNC_MASTER_KEY`, and returns it to the SPA at `/#cointracker-connected=…`. Only the tab that started the connect accepts it |
| `POST /api/sync/cointracker/sync` | Body `{token}`. Refreshes the token when it has expired (or once after a `401`), calls the MCP balance tool, and returns normalized `wallets`, plus a new `token` if it refreshed |
| `POST /api/sync/cointracker/inspect` | Body `{token}`. Returns the MCP tool catalog (names, descriptions, argument names; no portfolio data) and which tool is used for balances |
| `POST /api/sync/cointracker/disconnect` | Body `{token}`. Revokes the refresh token (best effort) |

Express serves these from `app/routes/cointracker.js`, and the Netlify deploy from `netlify/functions/cointracker.mjs`. Both wrap `app/lib/cointracker-handlers.js` and `app/lib/cointracker-connector.js` (OAuth, a minimal Streamable-HTTP MCP client, and the normalizer). **Nothing is stored server-side** in either runtime. The sealed token lives in HttpOnly grant cookies (`cointracker_grant.*`, path `/api/sync/cointracker`; plain-http self-hosted installs get them without `Secure`), and `localStorage` (`fire_cointracker_token`, outside `fire_tracker_state`) keeps only the marker `cookie`. Rotating `SYNC_MASTER_KEY` disconnects every browser.

The callback is exempt from the Express `FIRE_API_KEY` gate, because it is a browser redirect from CoinTracker (like the Drive callback). The encrypted state/PKCE cookie is its trust boundary.

### What's fetched and how it's used

- **Read:** wallet/account name, chain(s), public addresses or ENS, current USD value, and per-asset holdings (symbol, quantity, USD value).
- **Never read:** transactions, cost basis, P&L, tax lots or reports. Those stay in CoinTracker. Fire never requests `mcp:write`, private keys or signing.
- **Suggestions and confirmation:** Sync presents new wallets as suggestions. Nothing is added or adopted until the user explicitly clicks **Add** for that wallet. Dismiss persists; addresses/ENS already tracked in Fire are not suggested again. Add confirms only the selected wallet and leaves unrelated manual/direct-chain rows unchanged.
- **Exclude / Include:** Exclude hides only the selected provider wallet and persists its ID. Include restores a previously confirmed wallet from cached normalized data without a provider re-import and does not auto-add other suggestions. Failed or partial syncs preserve unrelated manual/direct-chain data.
- **Stored after confirmation:** Each confirmed wallet becomes one `customAccounts` row: `type: 'Crypto'`, `source: 'cointracker'`, `cointracker: {providerId, kind, chains, addresses, holdings, syncedAt}`. The dashboard's crypto total sums confirmed rows, and each row holds one wallet's value. The account table tags them **CoinTracker**, with sync time in the tooltip.

### Dedupe (CoinTracker is the source of truth)

The logic is in `app/lib/cointracker-merge.js`, which is pure and unit-tested:

- After the user explicitly adds a suggestion, a manual Crypto account whose identifier (address or ENS, case-insensitive) matches that wallet is **adopted**. It keeps its id, name and APY, takes CoinTracker's value, and its manual `value`/`identifier`/`quantity` move to `manualSnapshot`. Disconnecting restores it exactly.
- Manual Crypto rows with no address, or with a ticker that CoinTracker also holds, are listed as **possible duplicates** in the card. They are never changed automatically.
- A wallet missing from a **partial** sync (nothing recognized, or an empty result) is kept, and so is one CoinTracker still lists but returned without a USD value this time. A wallet is removed only after a complete sync without it.
- All CoinTracker calls from the browser run one at a time across tabs (Web Locks), and every server request has a 15-second timeout. Auth0 rotates refresh tokens, so two parallel refreshes of the same token would break the connection. A token refreshed before a failure is still returned to the browser.
- Dismiss and Exclude persist the provider id in `state.coinTrackerExcluded`; later syncs skip it. Include restores only a previously confirmed wallet from cached normalized data; it does not re-import from the provider or add other suggestions.
- When a wallet in `/api/wallets` has an address that CoinTracker reports, the MCP server's `get_net_worth` doesn't count it a second time, and `get_wallets` flags it `coveredByCoinTracker`.

Direct-chain tracking (Etherscan and the others below) is unchanged and still works without CoinTracker.

See [Canonical transaction model](canonical-transactions.md) for Stripe identity/counting rules, cross-provider overlap, and current reconciliation limitations.

### Token audience

The first live connect (2026-10-01) logged in fine, but the MCP server rejected the token (`401 invalid_token`), even after a refresh. Auth0 issues a JWT for an API only when the authorize request names it as `audience`; otherwise it returns an opaque token for `/userinfo`. The connector now sends `audience` (default: the MCP URL) alongside `resource`. If the MCP server still rejects the token, the card shows the token's shape (`jwt`/`opaque`, `aud`, `scope`; never the token itself). If CoinTracker's login rejects the audience, its error is passed through to the card. Use `COINTRACKER_AUDIENCE` to try another value, or `none` to omit it.

Live result (2026-10-01): with `audience`, Auth0 issues a correct MCP-audience JWT, but `permissions: []` and the scope has no `mcp:read`. CoinTracker's Auth0 RBAC grants `mcp:read` only to accounts enrolled in MCP early access. The card now reports this as "Your CoinTracker account doesn't have MCP access yet" (`cointracker_no_access`). Once CoinTracker enables the account, connect again; no code change is needed.

### Tool selection (provisional)

CoinTracker doesn't publish its MCP tool catalog, so the connector picks the balance tool by name and description. The tool must be about wallets or accounts **and** balances or holdings, take no required arguments, and not be about transactions, tax, gains or history. The output is read from `structuredContent` or JSON text, and normalized defensively (common key spellings for name, address, chain, USD value and holdings). After connecting a real account, use **Inspect CoinTracker tools** in the card. If the connector picks the wrong tool, pin the right one with `COINTRACKER_BALANCE_TOOL`.

**Live shape (2026-10-14):** the balance tool is `get_connected_accounts`. Each entry in `connected_accounts[]` becomes one Crypto row:
- `connected_account_handle` is the id, and `name` is the row name.
- `connected_account_type` (`on_chain_wallet`, `exchange` or `manual_wallet`) is the kind.
- The value is `balance`, or `calculated_balance` when `balance` is empty. Both are fiat strings in CoinTracker's base currency. If that isn't USD, fire updates nothing: every account keeps its row, the sync is partial, and the card asks you to switch CoinTracker to USD.
- An account flagged `values_unavailable` is skipped and its existing row is kept.
- A response marked `truncated`, or one where `returned_count` < `total_count`, is treated as partial, so accounts that weren't returned aren't removed.
- If the tool publishes a `limit` maximum, fire requests that many accounts.

If the tool returns holdings by asset rather than by wallet (an array of `{symbol, quantity, value}` rows, or an object keyed by ticker), they become a single **CoinTracker portfolio** account. Its value is the reported total, or else the sum of the assets' USD values, and the per-asset holdings are kept. Because that account has no addresses, it can't adopt manual crypto rows; manual rows covering the same coins are listed as possible duplicates. If nothing in the response is readable, the sync is treated as partial (no rows change), and the card shows a `payloadShape`. That is the response's structure with every value replaced by its type, and address-like keys masked. It is safe to share when reporting the problem.

### Env vars

```dotenv
SYNC_MASTER_KEY=              # required: seals the token and the OAuth cookie
COINTRACKER_CLIENT_ID=        # optional: pre-registered public client; otherwise dynamic registration on each connect
COINTRACKER_REDIRECT_URI=     # optional: defaults to <request origin>/api/sync/cointracker/callback
COINTRACKER_BALANCE_TOOL=     # optional: exact MCP tool name to read balances from
COINTRACKER_AUDIENCE=         # optional: Auth0 audience (default: the MCP URL); `none` omits it
```

---

## Multichain Wallet Value (keyless)

**Purpose:** Value an ENS name or 0x address as one USD total across chains: native coins plus ERC-20 tokens. Used by the crypto account ⟳ Refresh and the ENS lookup card.
**Status:** Live on Express and Netlify (`app/lib/multichain-balance.js`)
**Auth type:** None. No API keys, no registration.

| Chains | Source | What's read |
|---|---|---|
| Ethereum, Base, Optimism, Arbitrum One, Polygon | Blockscout public API v2 (`eth.blockscout.com`, `base.blockscout.com`, `explorer.optimism.io`, `arbitrum.blockscout.com`, `polygon.blockscout.com`) | `GET /api/v2/addresses/{addr}` (native balance + USD rate) and `/token-balances` (every token, with USD rate) |
| BNB Smart Chain, Avalanche | publicnode.com RPCs (`eth_getBalance`) + Yahoo Finance `BNB-USD`/`AVAX-USD` | Native balance only |

- ENS names are resolved with `ensdata.net` (`crypto-balance.js`). The hosted function doesn't use the `ethers` resolver, which Netlify's bundle doesn't ship.
- **Spam filter:** a token counts only if it is ERC-20, Blockscout prices it, it isn't flagged `scam`, it has at least 50 holders, and it's worth at most $10M in this wallet (a guard against fake prices on illiquid tokens).
- **Partial results:** each chain is fetched on its own with a 10 s timeout. A failed chain comes back `ok: false` with a warning, the rest still count, and the result is marked `partial` (shown as ⚠ on the row and in the ENS card). The lookup fails only if every chain fails.
- **What's stored:** the account's `value` (the total), `chainBreakdown` (chains holding ≥ $0.01, largest first, top 3 tokens each) and `valuePartial`. Full token lists are not stored.
- **Endpoints:** `POST /api/accounts/:id/refresh-crypto` (Express) and the stateless `POST /api/accounts/refresh-crypto` `{identifier, quantity}` (Netlify `fire-api`; the browser saves the result). Both runtimes also serve `GET /api/wallets/ens/:name`.
- **Not covered:** NFTs, DeFi positions (LP/staking), chains outside the seven above, and tokens Blockscout doesn't price. CoinTracker (above) covers those once MCP access is enabled.

The Etherscan-family keys below are still used by the server-side **wallet tracker** (`/api/wallets`, `app/lib/web3-prices.js`), not by crypto accounts.

---

## Etherscan (Ethereum Wallet Balances)

**Purpose:** Fetch ETH and ERC-20 token balances for tracked wallet addresses.  
**Phase:** PROD Phase 1 (Q1 2027)  
**Auth type:** API key (BYOK)

### Setup

1. Register at [etherscan.io](https://etherscan.io)
2. Navigate to **My Account → API Keys** → create a free API key
3. Free tier: 5 requests/second, 100,000 calls/day

### Env Vars

```dotenv
ETHERSCAN_API_KEY=    # From etherscan.io account
```

### What's Fetched

- Native ETH balance: `?module=account&action=balance&address=0x...`
- ERC-20 token balances: use `tokenbalance` with an explicit token contract address (`?module=account&action=tokenbalance&contractaddress=0x...&address=0x...`). Current token balances require querying each known contract; `tokentx` returns transfer history only and must not be used to derive balances without full pagination and reconstruction.
- Prices: CoinGecko `/api/v3/simple/price?ids=ethereum&vs_currencies=usd` (no key required)

---

## BscScan (BNB Smart Chain)

**Purpose:** Fetch BNB and BEP-20 token balances.  
**Phase:** PROD Phase 1 (Q1 2027)  
**Auth type:** API key (BYOK)

### Setup

1. Register at [bscscan.com](https://bscscan.com)
2. **My Account → API Keys** → create free API key

### Env Vars

```dotenv
BSCSCAN_API_KEY=
```

---

## Polygonscan (Polygon / MATIC)

**Purpose:** MATIC and ERC-20 balances on Polygon.

### Setup

1. Register at [polygonscan.com](https://polygonscan.com)
2. Create a free API key

### Env Vars

```dotenv
POLYGONSCAN_API_KEY=
```

---

## Arbiscan (Arbitrum One)

**Purpose:** ETH and ERC-20 balances on Arbitrum.

### Setup

1. Register at [arbiscan.io](https://arbiscan.io)
2. Create a free API key

### Env Vars

```dotenv
ARBISCAN_API_KEY=
```

---

## Basescan (Base)

**Purpose:** ETH and ERC-20 balances on Base.

### Setup

1. Register at [basescan.org](https://basescan.org)
2. Create a free API key

### Env Vars

```dotenv
BASESCAN_API_KEY=
```

---

## Blockstream (Bitcoin)

**Purpose:** Fetch Bitcoin balance for a tracked wallet address.  
**Phase:** PROD Phase 1  
**Auth type:** None required

### What's Fetched

- `GET https://blockstream.info/api/address/{address}` — returns `chain_stats.funded_txo_sum` − `chain_stats.spent_txo_sum` in satoshis
- Convert satoshis to BTC (÷ 100,000,000)
- BTC price from CoinGecko

No API key, no registration. Blockstream is a public Bitcoin block explorer.

---

## Solana (Public RPC)

**Purpose:** Fetch SOL balance for a tracked wallet address.  
**Phase:** PROD Phase 1  
**Auth type:** None (public RPC endpoint)

### What's Fetched

- `POST https://api.mainnet-beta.solana.com` with `getBalance` RPC call
- Returns lamports; convert to SOL (÷ 1,000,000,000)
- SOL price from CoinGecko

No API key required for basic balance lookups.

---

## CoinGecko (Crypto Prices)

**Purpose:** USD prices for native chain tokens and tracked ERC-20/BEP-20/SPL tokens.  
**Phase:** PROD Phase 1  
**Auth type:** None for free tier

### Free Tier Limits

- 30 calls/minute, no API key required
- For higher volume: register at [coingecko.com](https://www.coingecko.com/en/api) for a free key with higher limits

### What's Fetched

```text
GET https://api.coingecko.com/api/v3/simple/price?ids=ethereum,bitcoin,solana&vs_currencies=usd
```

Coin IDs are specified in `config/chains.json` per chain.

### Env Vars

```dotenv
COINGECKO_API_KEY=    # Optional; increases rate limit
```

---

## Google Drive (Encrypted Backup)

**Purpose:** Store an AES-256-GCM encrypted copy of the user's data (db.json self-hosted, the browser's state on the hosted deploy) in the user's personal Google Drive.  
**Phase:** PROD Phase 1  
**Auth type:** User OAuth 2.0 (the only mode the code supports; there is no service-account option)

### Setup (Google OAuth)

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a project (or use existing)
3. Enable the **Google Drive API**
4. Go to **APIs & Services → Credentials** → create an **OAuth client ID** of type *Web application*
5. Add the redirect URI `http://localhost:3001/api/backup/drive/callback` (or your `GDRIVE_REDIRECT_URI`) and copy the client ID and secret
6. Optionally create a Drive folder and put its ID in `GDRIVE_BACKUP_FOLDER_ID`; otherwise `fire-tracker-backups` is created automatically
7. Configure the Google OAuth consent screen and authorize the account through `/api/backup/drive/authorize`.
8. `SYNC_MASTER_KEY` encrypts the stored Drive OAuth token and every backup before upload.

### Env Vars

```dotenv
GDRIVE_CLIENT_ID=                                    # Google OAuth 2.0 Web application client ID
GDRIVE_CLIENT_SECRET=                                # Google OAuth 2.0 Web application client secret
GDRIVE_REDIRECT_URI=                                  # Optional; defaults to the local callback URL (self-hosted) or the request origin (hosted)
GDRIVE_BACKUP_FOLDER_ID=                              # Optional: Drive folder ID (auto-created if blank)
FIRE_ALLOW_LEGACY_BACKUP_RESTORE=                    # Optional: set to 1 to restore older backups that are not bound to a Google account
SYNC_MASTER_KEY=                                      # Required: 64 hex chars (openssl rand -hex 32); encrypts backups and the Drive token
```

### Hosted deploy (lifefire.netlify.app)

`netlify/functions/gdrive-backup.mjs` serves `/api/backup/drive` and `/api/backup/drive/*` (two `netlify.toml` rewrites placed before the `/api/*` catch-all). It reuses the Drive API and AES-256-GCM helpers in `app/lib/gdrive-backup.js`. It is stateless, like the Etsy function:

- **Connect:** `GET /authorize` puts the OAuth state in a sealed HttpOnly cookie and redirects to Google. `GET /callback` exchanges the code and stores the tokens sealed with `SYNC_MASTER_KEY` in HttpOnly grant cookies (`gdrive_grant.*`, path `/api/backup/drive`), and redirects to `/#gdrive-connected=cookie`. Failures redirect to `/#gdrive-error=<code>`. The page never holds the grant; the `fire_tracker_gdrive_token` localStorage key, never part of `fire_tracker_state` or its backups, keeps only the marker. It only accepts a fragment from a connect that this tab started.
- **Back up:** `POST /api/backup/drive` with `{state}` (the grant comes from the cookie). There is no db.json on this deploy, so the browser sends its own state. The function encrypts it and uploads only ciphertext.
- **List:** `GET /list` (the grant comes from the cookie).
- **Restore:** `POST /restore` with `{fileId}` returns `{state}` decrypted. The browser applies it through `sanitizeState` and `saveState`, then reloads.
- **Status:** `GET /status` reports whether the client and key are configured. The browser decides "connected" from its blob.
- **Token refresh:** when the access token is refreshed, the response carries a resealed `tokens` blob, even if the Drive call then failed.
- **Errors:** every response is JSON. An unreadable blob returns `401 gdrive_token_invalid` and a revoked grant returns `401 gdrive_revoked`; in both cases the browser drops the blob. A backup encrypted with a different `SYNC_MASTER_KEY`, or a corrupted file, returns `422 gdrive_backup_unreadable`.

Netlify env: `GDRIVE_CLIENT_ID`, `GDRIVE_CLIENT_SECRET` and `SYNC_MASTER_KEY`, plus optional `GDRIVE_REDIRECT_URI` and `GDRIVE_BACKUP_FOLDER_ID`. **Manual step:** add `https://lifefire.netlify.app/api/backup/drive/callback` as an authorized redirect URI on the GCP OAuth client. Without it, Google rejects the connect with `redirect_uri_mismatch`. Backups are encrypted with the deploy's `SYNC_MASTER_KEY`, so a hosted backup can only be restored where that same key is set. Backups are also bound to the Google account that wrote them (`v: 2`); backups written before that are refused on restore unless `FIRE_ALLOW_LEGACY_BACKUP_RESTORE=1` is set. The next backup after a legacy restore is written in the bound format.

### Security Note

The uploaded file is encrypted with AES-256-GCM using `SYNC_MASTER_KEY` **before** it leaves the machine. Google cannot read the backup. If `SYNC_MASTER_KEY` is lost, the backup cannot be decrypted.

---

## Plaid (Bank / Fidelity Aggregation)

**Purpose:** Real-time position and balance sync from Fidelity, bank accounts, and other institutions via Plaid's aggregation network.  
**Phase:** PROD Phase 2 (Q2 2027) — **UI Ready** (Plaid Link SDK embedded, create-link-token/exchange endpoints)  
**Auth type:** OAuth 2.0 via Plaid Link (BYOK)

### Setup

1. Register at [plaid.com](https://plaid.com/docs/)
2. Create an application in the Plaid Dashboard
3. Get **Client ID** and **Secret** for the sandbox environment
4. Apply for production access after sandbox testing

### Env Vars

```dotenv
PLAID_CLIENT_ID=
PLAID_SECRET=
PLAID_ENV=sandbox    # Change to "production" after testing
SYNC_MASTER_KEY=     # 64 hex chars — required to encrypt stored OAuth tokens
```

### Products Requested

- `investments` — brokerage positions and balances (requires Plaid Partner approval for some institutions)

### Read-only boundary

The Plaid integration is strictly read-only. The test `tests/unit/plaid-read-only-boundary.test.mjs` pins the six Plaid endpoints the service may call:

- `/link/token/create`
- `/item/public_token/exchange`
- `/item/get`
- `/accounts/balance/get`
- `/investments/holdings/get`
- `/transactions/sync`

No `transfer`, `payment`, `processor`, or `signal` endpoints are used. The `products` parameter is only ever set to `['investments']`. The Express routes (`app/routes/plaid.js`) and the Netlify Function (`netlify/functions/plaid.mjs`) never call Plaid directly — all Plaid HTTP goes through the shared `plaidPost` helper in `app/lib/plaid-service.js`.

Manual CSV import remains the fallback when Plaid sync is not available or the institution is not covered.

### What's Synced

- Investment positions → `importedPositions` (replaces Fidelity CSV import when active)
- Account balances → `customAccounts`
- Transactions (optional) → expense categorization

### Note on Fidelity

Fidelity's support via Plaid depends on Plaid's institution coverage and Fidelity's data-sharing agreements. As of 2026, Fidelity supports balance and investment data via Plaid for eligible accounts. Check Plaid's [institution search](https://plaid.com/docs/institutions/) for current coverage.

### Current Implementation Status

- ✅ Create Link Token endpoint: `POST /api/sync/plaid/create-link-token`
- ✅ Exchange Public Token endpoint: `POST /api/sync/plaid/exchange`
- ✅ Sync Positions endpoint: `POST /api/sync/plaid/positions`
- ✅ Sync Accounts endpoint: `POST /api/sync/plaid/accounts`
- ✅ Transactions endpoint: `POST /api/sync/plaid/transactions` (cursor-based `/transactions/sync`)
- ✅ Status check endpoint: `GET /api/sync/plaid/status` (returns connected state, item count)
- ✅ Plaid Link SDK embedded in Settings page (`initPlaidLink()`)
- ✅ Connection status check (`checkPlaidConnection()`)
- ⏳ Requires `PLAID_CLIENT_ID`, `PLAID_SECRET`, `SYNC_MASTER_KEY` environment variables to function

### One service, two adapters

Every Plaid call lives in `app/lib/plaid-service.js`: Link token, public-token exchange, accounts, positions and cursor-based transaction sync, plus the merge helpers. It has no Express or Netlify import. `app/routes/plaid.js` (self-hosted) and `netlify/functions/plaid.mjs` (hosted) only decide where tokens and rows are kept, so both deploys run the same flow with the same responses:

- Access tokens never reach the browser. Self-hosted keeps them in the encrypted token store (`app/lib/token-store.js`); hosted seals them into the grant cookie described below.
- `public_token` must look like `public-<env>-<id>`; anything else gets a 400 before Plaid is called. `toggle` needs a boolean `enabled`.
- Error bodies are generic. Only Plaid's `error_code` is kept, never its message or payload, and logs carry codes only.
- Without `PLAID_CLIENT_ID`/`PLAID_SECRET`, status answers `configured: false` and every Plaid call answers 503 (also for Items linked before the credentials were removed), so the card shows "not configured" and hides the Link button. The button reads "Link another account" once one is linked.
- **Re-link uses Plaid's update mode.** Status lists `reauthItemIds` (ids only). `create-link-token` with `{ itemId }` opens Link for that Item with its server-held grant; afterwards `POST /api/sync/plaid/repair { itemId }` asks Plaid (`/item/get`) whether the grant works and clears the flag, or answers 409 with Plaid's error code. The Item keeps its id, cursor and rows; nothing is exchanged.
- A transaction sync merges its Item states into the store as it is when the sync finishes, so an Item linked or re-synced meanwhile is kept. A reply missing its `accounts`/`holdings` array, or a malformed transaction page, fails only that Item.
- Hosted status renews the grant cookie only in its last 30 days (or to move a pre-cookie token into the cookie). Sync and link responses renew it every time, so a slow status response can't roll the cookie back to a pre-sync cursor.
- Plaid webhooks are not used; sync is pull-based (Sync Now and the Link flow).
- `tests/unit/plaid-contract.test.mjs` runs the same contract against both adapters with Plaid mocked.

### Browser-only deploy (Netlify Function)

`netlify.toml` rewrites every `/api/sync/plaid/*` path to `netlify/functions/plaid.mjs`. That rule comes before the generic `/api/*` fallback.

- No access token is stored on the server. The function seals the linked items in an AES-256-GCM token with a key derived from `SYNC_MASTER_KEY`, and keeps it in HttpOnly grant cookies (`plaid_grant.*`, path `/api/sync/plaid`; `app/lib/grant-cookie.js`) that page scripts can't read. `localStorage` (`fire_plaid_hosted_token`) keeps only the marker `cookie`; a browser that still holds a token from before this change sends it once and gets the marker back. The token also carries the transaction cursor.
- The token has a rolling 180-day expiry that renews on every call.
- If the token is expired or can't be read, the function returns `401 {"code":"INVALID_TOKEN"}`. The browser then clears the token so the user can link again. A new link doesn't need the old token to be readable.
- Accounts, positions and transactions return `syncedItemIds`, `failedItems` (`{ itemId, code }`, where `code` is Plaid's `error_code`) and a `warning` when the sync is partial. The browser merges data only for the items that synced.

The site is public, so the function is locked with an owner key:

| Variable | Value |
|---|---|
| `PLAID_CLIENT_ID`, `PLAID_SECRET`, `PLAID_ENV` | As for Express |
| `SYNC_MASTER_KEY` | 64 hex characters. The function returns 503 before calling Plaid if it is missing or malformed. |
| `PLAID_HOSTED_ACCESS_KEY` | Required whenever `PLAID_ENV` is not `sandbox`. Every request must send it in the `x-fire-plaid-access` header. The browser asks for the key once and stores it in `localStorage`. Without it, anyone could link Items, which are billed per Item, on this deploy's Plaid credentials. |

---

## Stripe (Self-hosted, read-only balance-transaction client)

**Purpose:** Store a restricted Stripe key for a future read-only balance-transaction import.  
**Status:** Self-hosted credential/status routes are implemented. The read-only client is tracked separately by #346; no sync endpoint, sync outcome, or UI integration is available yet.  
**Auth type:** Stripe restricted API key (`rk_test_…` or `rk_live_…`); do not use a full secret key (`sk_…`).

### Setup

1. Create a Stripe restricted key with only the balance-transaction read permission needed by the connector.
2. Set `SYNC_MASTER_KEY` to 64 hexadecimal characters; it is required for encrypted local credential storage.
3. Keep the existing `FIRE_API_KEY` configured. The self-hosted `/api/sync/*` routes use Fire's API-key boundary.

### Self-hosted API

| Path | Behavior |
| --- | --- |
| `GET /api/sync/stripe/status` | Reports local `configured`, `connected`, `webhookConfigured`, and `lastUpdated`; it does not contact Stripe or validate a key with the provider. |
| `POST /api/sync/stripe/credentials` | Stores `restrictedKey` and optional `webhookSigningSecret`. Only these fields are accepted; the response is status-only and does not return secrets. |
| `DELETE /api/sync/stripe/disconnect` | Deletes the local encrypted credential record. It does not revoke the key at Stripe; remote revocation is an owner action. |
| `POST /api/sync/stripe/webhook` | Stripe webhook receiver. Verifies the `Stripe-Signature` header (HMAC-SHA256 over the raw body, timing-safe, 5-minute timestamp tolerance) with the stored `webhookSigningSecret`; answers 503 until `SYNC_MASTER_KEY` and a signing secret are configured and a generic 400 on any verification failure. Exempt from session and API-key auth (the signature is the trust boundary), rate limited. **Replay protection:** after signature verification, the event `id` is looked up in a durable JSON store under the data directory (atomic write via temp file + rename). If present, responds `200 { received: true, duplicate: true }` without reprocessing. Otherwise records `{ id, type, receivedAt }` and processes. Store capped at 10,000 entries; entries older than 30 days are pruned on each write. Concurrency-safe via in-process promise chain. Event ID validated against `^evt_[A-Za-z0-9_]+$`; invalid ID returns 400. (#491) |

Credentials are stored in the self-hosted `tokens-stripe.json` record under the configured data directory through the existing AES-256-GCM token store. The restricted key and optional webhook secret are not placed in browser storage. Hosted Netlify has no Stripe function or credential store; do not configure Stripe secrets there.

`webhookConfigured` is a local presence/format signal only. There is no webhook endpoint or sync outcome in the current implementation.

---

## Alpha Vantage / Polygon.io (Stock Prices)

**Purpose:** Stable, API-key-gated alternative to Yahoo Finance's crumb-based scraping.  
**Phase:** PROD Phase 2  
**Auth type:** API key (BYOK)

### Alpha Vantage

- Free tier: 25 requests/day (sufficient for end-of-day price refresh)
- Register at [alphavantage.co](https://www.alphavantage.co/support/#api-key)

```dotenv
ALPHA_VANTAGE_API_KEY=
```

### Polygon.io

- Free tier: delayed quotes; paid tiers offer real-time
- Register at [polygon.io](https://polygon.io)

```dotenv
POLYGON_API_KEY=
```

The price provider is selected by whichever env var is set; Yahoo Finance is the fallback if neither is configured.

---

## Vehicle Value API

**Purpose:** Auto-update vehicle market values (replaces manual entry).  
**Phase:** PROD Phase 1  
**Auth type:** BYOK (provider-dependent)

### Free Option: NHTSA VPIC

No API key required. Decodes VIN to confirm make/model/year.

```text
GET https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/{VIN}?format=json
```

Does not provide market value — only vehicle identity confirmation.

### Paid Options

| Provider | Notes | Auth |
|---|---|---|
| DataOne.io | Pay-per-request, vehicle valuations | API key |
| MarketCheck | New/used market data | API key |
| KBB (Kelley Blue Book) | Requires partner agreement with Cox Automotive | Partner key |

```dotenv
VEHICLE_VALUE_API_KEY=    # Provider-specific; set VEHICLE_VALUE_PROVIDER=dataone|marketcheck
VEHICLE_VALUE_PROVIDER=dataone
```

---

## Current Integration Status Summary

| Integration | Status | Env Vars Required |
|---|---|---|
| Yahoo Finance prices | ✅ Live | None |
| Fidelity CSV (manual) | ✅ Live | None |
| Chase / CapOne CSV (manual) | ✅ Live | None |
| eBay fee calculator (manual) | ✅ Live | None |
| eBay Order API | ✅ Live | `EBAY_CLIENT_ID`, `EBAY_CLIENT_SECRET`, `SYNC_MASTER_KEY` |
| Etherscan (ETH wallets) | ❌ Phase 1 | `ETHERSCAN_API_KEY` |
| BscScan (BNB wallets) | ❌ Phase 1 | `BSCSCAN_API_KEY` |
| Polygonscan (MATIC wallets) | ❌ Phase 1 | `POLYGONSCAN_API_KEY` |
| Arbiscan (ARB wallets) | ❌ Phase 1 | `ARBISCAN_API_KEY` |
| Basescan (BASE wallets) | ❌ Phase 1 | `BASESCAN_API_KEY` |
| Routescan (Avalanche wallets) | ❌ Phase 1 | `ROUTESCAN_API_KEY` (optional) |
| Blockstream (Bitcoin) | ❌ Phase 1 | None |
| Solana RPC | ❌ Phase 1 | None |
| CoinGecko prices | ❌ Phase 1 | None (optional key) |
| Google Drive backup | ✅ Live self-hosted and on the hosted deploy (`netlify/functions/gdrive-backup.mjs`, `/api/backup/drive/*`); success reported only after a verified read-back (#215); live round trip verified on the hosted deploy (2026-10-14) and self-hosted (2026-10-15) | `GDRIVE_CLIENT_ID`, `GDRIVE_CLIENT_SECRET`, `SYNC_MASTER_KEY` |
| NHTSA VIN decode | ❌ Phase 1 | None |
| Vehicle value API | ❌ Phase 1 | `VEHICLE_VALUE_API_KEY` |
| Plaid (Fidelity/bank sync) | ✅ Live on the hosted deploy — `netlify/functions/plaid.mjs`, reached at `/api/sync/plaid/*` via the `netlify.toml` redirects. No `app/api/sync/plaid` route exists, so self-hosted Express does not serve it. | `PLAID_CLIENT_ID`, `PLAID_SECRET` |
| Alpha Vantage / Polygon.io | ✅ Live | `ALPHA_VANTAGE_API_KEY` or `POLYGON_API_KEY` |

---

## Precious Metals (Gold / Silver Spot)

Gold and silver accounts (`Metal` type, weight in troy oz) are valued as
weight × spot by `app/lib/metals-prices.js`, via `POST /api/accounts/:id/refresh-metal`.

- **Free default** — Yahoo Finance COMEX futures (`GC=F` gold, `SI=F` silver); no key needed.
- **Optional** — set `METALS_API_KEY` to prefer the metals.dev API; failures fall back to Yahoo.
