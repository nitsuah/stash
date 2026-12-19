---
up: "[[repos/fire]]"
title: "fire · CHANGELOG"
source: https://github.com/nitsuah/fire/blob/main/docs/CHANGELOG.md
kind: repo-doc
repo: fire
---

# Changelog

> 🧭 [fire](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · **Changelog** · [Metrics](./METRICS.md) <!-- nav -->

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
- Security: fix SAST failures on main — add dependabot cooldown (default-days: 7), pin all GitHub Actions to immutable SHAs, fix HTML entity in index.html, and exclude local preview files from semgrep scans.

- CI: add `.gitleaksignore` with reviewed fingerprints for 27 history findings that are test fixtures or a localStorage key name, so the full-history Gitleaks scan on main passes.
- Test: split `tests/unit/cointracker-connector.test.mjs` (991 lines) into `cointracker-connector.test.mjs` and `cointracker-connector-handlers.test.mjs`; the tests are moved unchanged (#840).
- Test: split `tests/unit/mcp-tools.test.mjs` (968 lines) into `mcp-tools.test.mjs` and `mcp-tools-paging.test.mjs`; the tests are moved unchanged (#840).
- Refactor (#851): move the mitigation table out of `app/lib/chaos-events.js` (705 lines) into `app/lib/chaos-mitigations.js`. No behavior change.
- Refactor (#849): move the category lookup tables out of `app/lib/finance-parsing.js` (669 lines) into `app/lib/finance-category-maps.js`. No behavior change.
- Refactor (#847): split `app/lib/chaos-catalog.js` (752 lines) into two data files; housing, auto, windfall, legal and follow-up events now live in `chaos-catalog-life.js`. No behavior change.
- Revert the app.js split into five modules (#843); it turned main CI red. The split will return once the e2e suite passes with it.
- Refactor (#842): split `app/mcp-tools.mjs` (734 lines) into focused modules: `mcp-tools-financial.mjs` (fire_status_summary, get_net_worth, get_accounts, get_portfolio, get_cds, get_upcoming_events, get_expenses, get_insurances, get_projection_settings), `mcp-tools-side-gig.mjs` (get_side_gig_income, get_side_gig_tax_summary), `mcp-tools-risk.mjs` (get_concentration_risk, simulate_rebalance, get_swr_sensitivity, get_diversification_score), `mcp-tools-transactions.mjs` (get_transactions, get_recurring_charges, get_emergency_runway, get_net_worth_trend), `mcp-tools-crypto.mjs` (get_wallets), `mcp-tools-helpers.mjs` (pagingFingerprint, MAX_PAGE_SIZE). Original `mcp-tools.mjs` becomes a thin re-export layer. All existing MCP tool tests pass.
- CI: bump the Playwright image pin to v1.66.0 in ci.yml, journeys.yml and the e2e Dockerfile to match @playwright/test 1.66.0.
- Security: bugbash 2026-12-13 re-validated 11 open advisories against main; all were already fixed (API-key gate order and constant-time compare, key rotation re-encrypting tokens and local backups, table-renderer escaping, OAuth nonce binding, Drive backup account binding and plaintext rejection, JSONata worker timeout, vehicle year bounds, isolated Playwright data dir). Added a regression test for an imported string `taxRate` in the tax-harvest summary.
- Pages: pin the showcase `expand.js` script to an immutable commit with a subresource integrity hash.
- CI: run Semgrep against PRs and the current tree on a weekly schedule; run Gitleaks on PRs and scan full Git history weekly via the pinned shared workflow.

- Test: unit tests pin the hustle-accelerator dismissal state and rendering (#836).

- Fix (#788): startup waits at most 5 seconds for a missing split script, and finishes its setup if the script arrives later.
- Fix (#788): if cached pre-split HTML is served beside the new scripts during an upgrade, startup now loads `projections-controls.js` and `tables/diversification-tips.js` itself.
- Security: update `cross-spawn` to 7.1.2 in the lockfile (GHSA-w3gc-668g-rf8f), clearing the high-severity `npm audit` failure in CI.
- Refactor (#788): `tables/dashboard.js` and `projections.js` are each under 600 lines. The diversification tip catalogue moved to `tables/diversification-tips.js`, and the Chaos, chart-window and growth-settings controls to `projections-controls.js`, as pure moves with no behaviour change; new characterization tests pin the moved code.
- Fix (#788): `side-gig.js` and `layout-manager.js` load before the files split out of them, so a stale pre-split copy served from the offline cache during an upgrade still works.
- Security (behaviour change, separate from the #788 moves): the structure outline for an unreadable CoinTracker response now masks any key that is not shaped like a field name (emails, ids, spaced or capitalised names), so identifiers used as keys are not shown.
- Fix (behaviour change, separate from the #788 moves): a truncated CoinTracker account list with a null `total_count` no longer warns "1 of 0 accounts".
- Fix (behaviour change, separate from the #788 moves): a truncated CoinTracker asset portfolio now syncs as partial, so rows it did not list are not removed.
- Fix (behaviour change, separate from the #788 moves): a CoinTracker asset portfolio reported in a non-USD base currency is no longer stored as USD; the existing row is kept and the sync warns.
- Refactor (#788): `side-gig.js`, `chaos-events.js`, `layout-manager.js`, `cointracker-connector.js` and `mcp-tools.mjs` are each under 800 lines, split into smaller files by pure moves with no behaviour change. Public names, globals and exports are the same; new characterization tests pin the moved code.
- Web3: a Bitcoin or Solana balance fetch that returns no usable balance now reports a warning and keeps the wallet's last known balance instead of overwriting it with zero; tests cover both chains and the preserved values.
- Promo: the metric-tooltip capture now activates the Projections tab and waits for the settings panel before capturing; tests assert that order and cover the SWR-curves audio synth.
- Security: pin ws to >=8.23.0 via overrides (ethers pulled in ws 8.21.0, GHSA-37g9-w4hg-h9qr), clearing the high-severity `npm audit` failure in CI.
- CI: nightly journeys pin moved to nitsuah/.github#472: if the report upload fails, no issues are filed or closed.

- CI: nightly journeys call a pinned shared workflow, and pull request runs use a read-only job. Also, visual docs are generated by a read-only job; a separate job opens the bot PR with a SHA-pinned action.

### Fixed
- The Pages site links text transcripts for the 22-second and Chaos mode videos, published from `site/assets` so the links resolve (#714).
- eBay connect, refresh and order sync show a fixed message when eBay replies with something that is not JSON.
- First-visit journey accepts the Quick Start "essentials completed" progress text, and the journey screenshot baselines match the current UI.
- The Pages site links the published 22-second vertical cut (`brag-22s-vert`) under the tour video (#709).
- Multichain wallet lookups show a fixed message when a provider replies with something that is not JSON (#743).

### Added
- Route-level coverage for the eBay token refresh route (`POST /api/sync/ebay/refresh`) (#745).
- The dashboard shows current net worth as a number, with a one-line description of the app (#684, #679).
- Income, spending and growth figures that are still the shipped defaults are marked "Example" until you change or confirm them (#679).

### Security

- Add regression coverage that the global API-key gate protects Etsy status, toggle, and disconnect routes against missing and incorrect credentials.

- CI: run the risk guard from the trusted base-branch workflow after bootstrap.

- CI: pull requests now run the shared risk guard check (`.github/workflows/risk-guard.yml`) (#638).

- Test: unit tests pin the merchant-mapping editor and spending transaction table (#835).

### Fixed
- Site Quick Start now shows configuration before startup, as separate steps (#665).
- Settings → Projection Defaults now shows the same values as a fresh Projections tab ($25,000 savings, 8% return, 2.5% inflation) from one shared defaults object (#690).
- "Add CD" now says why nothing was added when maturity is before the start date or the save fails (#691).
- On the hosted site, saving no longer calls `/api/state`, so adding records stops logging 404 errors (#699).
- Phone widths: menu rows, header and chart controls have touch areas of at least 44 px (#700).
- The note at the bottom of the privacy window meets 4.5:1 contrast (#704).
- The Settings privacy card matches the privacy policy: all opt-in connections, public lookups, where data is stored and the third-party page assets (#695).
- Relay Worker Wrangler config added (`relay/wrangler.toml`); deploy stays with the owner (#515/#633).
- Hosted deployments no longer request the self-hosted Stripe status route; self-hosted checks remain unchanged (#632).
- `promo/spots.json` lists the shipped features it was missing, and the MCP entry now says 20 tools (#711).
- On the hosted site, marketplace and provider cards (eBay, Etsy, Plaid, CoinTracker, Google Drive) now say plainly that an unavailable connection is not available, without server setup instructions, and eBay points to CSV upload (#693, #694).
- Removed the static "Sandbox" badge from the Plaid card (#694).
- Hosted privacy modal now loads the policy from the Pages output directory; a byte-for-byte test keeps the published copy synchronized (#631).
- The hosted deploy remembers its answer per origin (`fire.deployMode` in `localStorage`, valid for 7 days), so later loads skip the `/api/state` probe and no longer log a 404 each time. A self-hosted answer is never cached (#583).
- The tax-loss alert names the Insights tab (there is no Taxes tab) and its "Show me" button opens the Tax-Loss Harvesting card (#696).
- Spending and positions CSV imports and adding an account now report through one non-blocking status message instead of browser alert boxes (#697).
- `buildProjectionData` no longer throws when `projectionSettings` is missing, so `fire_status_summary` and `get_expenses` answer on a partial state (for example a fresh browser profile on the hosted bridge) instead of failing with a TypeError. A new test calls every MCP tool on the demo seed and on an empty state.
- On the hosted site the Stripe card no longer shows server setup instructions (#694).
- `GET/POST /api/sync/ebay/marketplace-account-deletion` answers `503` (not `500`) when the eBay verification token or endpoint URL is unset; a missing `challenge_code` stays `400`. Added `app/404.html` so unknown paths on Pages are a real 404 (#544, #520).
- The 404 page uses the app theme (#698).
- The mobile menu now has JSON export, JSON import and Privacy & Terms (#701).
- The CSV drop-zone text wraps instead of being cut off, and the privacy policy tables no longer scroll the window sideways on phones (#702).
- The privacy window is a real dialog: it takes focus, makes the page behind it inert, returns focus on close, and closes with Escape once accepted (#703).
- Privacy modal: the hosted-bridge design link is now an absolute GitHub URL, so it no longer 404s inside the app.
- The Etsy, Facebook Marketplace, Mercari and Poshmark fee calculators now reject negative values: they show a message, hide results and disable Log Sale, as the eBay calculator does (#692).

### Added
- Self-hosted Google Drive backup now has regression coverage for revoked refresh grants and transient refresh failures (#630).
- Unit tests for the eBay handler helpers (#622).
- Unit tests for `app/lib/crypto-balance.js`.
- Unit tests for `integrateWebhookData` covering the accounts, cds, positions, expenses, taxRate and projectionSettings webhook types (#619).
- Unit tests for `integrateWebhookData` dedupe on `sideGigLedger` and `importedFiles`, including the id-less file name-only match (#620).
- Unit tests for `app/lib/server-utils.js`.
- Optional `accountId` argument on `stripeBalanceTransactionsToEntries` that records `canonicalKey` (#597).
- `findStripeManualOverlapCandidates` in `app/lib/ledger-overlap.js`: pure helper that finds Stripe-vs-manual duplicate candidates by gross match and date window, used by the Stripe overlap audit (#596).
- Unit tests for `app/lib/plaid-status.js` (#608).
- Unit tests for `app/lib/oauth-nonce.js` (#607).
- `pages-router.yml` CI job: runs the Cloudflare Pages Function router under `wrangler pages dev` (pinned 4.168.0, no secrets) and curls `/api/health`, the eBay deletion endpoint (503), eBay status (`configured:false`), `/api/state` (404 JSON) and an unknown path (404) via `scripts/pages-router-smoke.sh` (#582).
- MCP hosted bridge sealed mode (child 10, #517): `app/bridge-sealed.mjs` (pairing string, ECDH + HKDF into two AES-256-GCM keys, counter nonces, replay and reorder rejection) and the `app/fire-bridge.mjs` stdio shim. Not yet reachable from the consent page or relay (#600). The stdio server and self-hosted `/mcp` are unchanged.
- `app/lib/mcp-tools.browser.mjs`: the browser's MCP tool core. Approving on the hosted consent page now starts serving tools instead of failing with "This build cannot serve MCP tools yet"; a Playwright test covers one `tools/call` on demo data (#514).
- Chaos Mode household decision path (#221) is complete: the optional pets/children/housing answers filter the timeline and the Insights mitigations and survive reload, verified end to end on the demo seed. Relationship, employment and caregiving questions are not built.
- Stripe Side-Hustle Hub evaluation (`docs/stripe-side-hustle-eval.md`, #261): keep Stripe read-only, no payments; follow-ups #596 (duplicate candidates), #597 (account-scoped key) and #598 (hosted decision).
- eBay fee-rule table (`EBAY_FEE_RULES`: standard, books-movies-music, trading-cards, clothing) and `calculateEbayFeesByRule` in `app/lib/finance-platforms.js`: marginal tiers (13.6% / 15.3% / 13.25% up to $7,500, then 2.35%), the $0.30/$0.40 order fee and the ad rate. The calculator's category select now holds these rule ids and the eBay fee total resolves their tiers, so sales above $7,500 are no longer charged the full rate (nitsuah/fire#566, #569).
- Plaid runs from one shared service (`app/lib/plaid-service.js`) used by both the Express routes and the hosted Netlify function, so Link, exchange, accounts, positions and transactions behave the same on both deploys. Provider-contract tests cover both adapters, and a browser smoke test covers the Plaid card on both. Plaid error bodies and logs keep only error codes; `public_token` and `toggle` input is validated before any Plaid call. Re-link opens Plaid Link in update mode for the broken Item and confirms the repair with Plaid, so the Item keeps its id and history. A transaction sync no longer drops an Item linked while it ran, and a malformed Plaid reply fails only its own Item.
- The hosted Plaid token is kept in an HttpOnly, `SameSite=Strict` cookie scoped to `/api/sync/plaid` instead of `localStorage`; the page keeps only a connected marker, and an existing connection moves over on its next request.
- Connector grants for eBay, Etsy, Google Drive and CoinTracker are kept in HttpOnly, `SameSite=Strict` cookies scoped to each connector's API path (`app/lib/grant-cookie.js`), instead of `localStorage`; the page keeps only a connected marker. Existing connections move over on their next request. Etsy disconnect clears the cookie on the hosted deploy too.
- `GET /api/health` reports which integrations are configured (booleans only) (#546).
- MCP hosted browser bridge (child 1): extracted browser-safe tool core into `app/mcp-tools.mjs` with no Node imports, used by both stdio server and browser; added `offset`/`pagingKey` paging to `get_transactions` with bounds (non-negative integers, max page size 1000) and stable ordering; `stale_offset` error when matched rows change between pages; `handleTool` stays synchronous and the paging key uses a built-in fingerprint, so Node and browser hosts agree (#508).
- MCP hosted browser bridge relay sessions (child 3): `relay/session.mjs` accepts the browser socket with the standard (non-hibernating) WebSocket API and runs HELLO/CHALLENGE/PROVE with a single-use nonce, checks the approved scope (a subset of the requested one) and `expiresAt` (at most 60 min), sends a keepalive every 20 s (a protocol ping where the socket has one; on Workers a small `PING` frame that the browser host (child 6) must ignore), ends on a 30 s reconnect grace, idle or hard expiry, and fails closed on an unknown session id. Memory only, with tests that fail on imports of known storage modules (fs, sqlite, redis and similar) and on storage, alarm, KV and hibernation API names and on any payload, token or session id reaching logs (#510).
- MCP hosted browser bridge `/mcp` (child 4): the relay answers Streamable HTTP JSON-RPC (`initialize`, `ping`, `tools/list` filtered to the approved scope, `tools/call` forwarded to the browser) with the 15 s deadline, 4-in-flight and 30-calls-per-minute limits and the failure-table error mapping; an unticked tool is neither listed nor callable, and `GET /mcp` is 405. Tool groups live in `app/bridge-scope.mjs` (#511).
- MCP hosted browser bridge OAuth (child 5): the relay is its own OAuth 2.1 authorization server with no stored state: metadata, dynamic client registration whose `client_id` is a 24 h HMAC-signed registration, `/authorize` that signs a 5 min pending authorization into the consent URL fragment, `/authorize/complete`, and `/token` (PKCE S256 required, exact `redirect_uri`, `resource` checked, single-use 60 s codes, no refresh tokens). The issued scope is the approved scope, never the requested one, and tokens die with the session (#512).
- Hosted MCP consent page: `#/mcp-connect` reads the relay-signed request from the URL fragment, shows the unverified client name and redirect host, lets you untick tool groups (transactions start unticked) and pick 15/30/60 minutes, and starts the browser bridge host; `app/_headers` adds only the relay host to `connect-src` (#514).
- MCP hosted browser bridge host (child 6): `app/bridge-host.mjs` enforces scope, expiry, idle timeout, reconnect grace, rate limit and call sequencing in the browser itself, keeps the non-extractable session key and approved policy in tab memory only (a reload ends the session), trims `get_transactions` results to the 256 KB frame cap with `truncated`/`nextOffset` and a bounded `byCategory`, and records a metadata-only activity log (#513).
- Docs for the hosted MCP browser bridge: privacy policy section 6a (including the plaintext-in-memory and compromised-relay disclosure), README hosted section, security-hardening checklist rows (#516).
- The Side Hustle Hub eBay card shows last success and last attempt (`syncHealthText`, reusable for other connectors).

### Fixed
- Imported bond funds such as BND show as "Bonds & Bond Funds" in Asset Allocation instead of Equities, using the same rule as the rebalancing tool (#688).

### Changed
- The MCP tool core helpers (`finance-calcs`, `aggregates`, `side-gig-tax`, `rebalance-sweep`, `net-worth-history`, `cointracker-merge`, `data-freshness`, `recurring-charges`, `daily-snapshot`) are native ES modules (`.mjs`), so a browser can load them without a bundler; Node 22 loads them from the CommonJS server through `require(esm)`. The page loads them as module scripts with temporary `window` bridges and defers the classic scripts after them (#514).
- `app/lib/service-worker-registration.js` loads as a native module script; step of nitsuah/fire#568.
- `app/lib/privacy.js` is a native ES module (`export`, with a `window.openPrivacyModal` bridge for the CSP click dispatcher); step of nitsuah/fire#568.
- `app/lib/fetch-utils.js` is a native ES module (`export`, with a `window.fetchJson` bridge for classic scripts); first step of nitsuah/fire#568.
- `config/Dockerfile.playwright` uses the Playwright 1.65.1 image, matching `@playwright/test` and CI.
- API key checks (`/api`, the admin key-rotation route and `/mcp`) use one constant-time comparison helper, `app/lib/safe-compare.js`.
- Integration status matrix: record the remaining live-provider checks (OAuth reconnect, real sync, revocation, multi-account) as a manual checklist; #301 and #302 close on merged code, #262 tracks the live acceptance.
- Playwright 1.65.0: `@playwright/test`, the CI e2e container, the Journeys image and `config/Dockerfile.playwright` move together; journey baselines refreshed for the #351 summary bar and the separated budget hints.
- Dev dependencies: `@eslint/js` 10 (its new `no-useless-assignment` findings in the CSV import parsers are fixed), prettier 3.10.1, supertest 7.3.2; express-rate-limit 8.7.4.
- CoinTracker docs now describe suggestion-first wallet discovery, explicit Add/Dismiss, Exclude/Include restoration, and the balances/holdings-only read boundary (#242).
- Stripe (self-hosted): document the encrypted restricted-key credential/status contract and local-only disconnect; live provider verification and hosted credential storage remain unavailable (#409).
- Settings gains a Stripe connection card showing status and last sync, with a confirm-guarded disconnect (#349).

### Fixed
- Each Quick Start step scrolls to, focuses and outlines its control; the Chaos Mode step now opens Projections, where the button is (#680).
- Downloading a JSON copy completes the Quick Start backup step, so hosted visitors can finish it (#681).
- Quick Start progress updates as you work, marks done steps with "✓ Completed", counts every asset type and accepts confirmed example figures (#682).
- Financial Overview's salary and expense rows have "Edit" links that focus the matching input on Expenses (#685).
- The Add Account form shows crypto and metal fields only for those types (#686).
- Spending Upload says that uploads do not change Base Monthly Expenses or projections (#687).

### Changed
- The privacy window opens with a short summary made of sentences from the policy, followed by the unchanged full policy (#683).

### Removed

- The Estimated Net Worth block in the summary bar and its renderers; net worth stays in the compact bar tooltip. FIRE-eligible assets, target and ETA move into the compact bar tooltip. Positional banner CSS shifted to match (#482).
- Dead CSS for legacy banner: `.fire-prog-*`, `.banner-target`, `.banner-fire-eta`, `.banner-networth`, `.banner-alloc-bars`, `.alloc-mini-bars`, `.alloc-bar-track`, `.alloc-bar-seg` (superseded by `#compact-fire-bar` in #351). Updated FEATURES.md and app-guide.md accordingly (#352).

### Fixed
- The hosted deploy no longer requests the wallet API, which only exists on a self-hosted server; the wallet list says so instead.
- CI runs browser tests in the Playwright image that matches the installed test runner.
- Google Drive, Etsy, eBay and CoinTracker connect results are accepted only when they carry the per-attempt random nonce this tab generated, sealed into the pending cookie and echoed back in the return fragment.
- Stripe: a rejected or revoked restricted key (`unauthorized`) now shows the reconnect hint instead of generic retry text, and `storage_error` gets its own hint (#483).
- Webhook mapping templates are evaluated in a worker thread with memory, time and result-size limits, and template expressions are capped at 8192 characters.
- The Playwright and journeys test servers, and the server/e2e Vitest suites (`app/server.test.js`, `tests/e2e/*.test.js`), run against a private temporary `FIRE_DATA_DIR`, so test runs never touch the repo's `data/` directory (tokens, backups).
- Key rotation (`POST /api/admin/rotate-key`) now also re-encrypts the provider token files and local daily backups, all-or-nothing with rollback. Backups already stored in Google Drive keep the old key; run a new Drive backup after rotating.
- The server listens on loopback by default (`FIRE_BIND_HOST` to change it; container images set it), the `/api` limiters run before the API-key check, and API/admin keys are compared in constant time. Forwarded client addresses are trusted only when `FIRE_TRUST_PROXY` is set (Compose sets it for Caddy).
- Selects no longer truncate the selected value: shorter Filing State and eBay category option labels, the eBay category select spans the form row, and the Side Gig Ledger tax-tag select sizes to its longest tag (#172).
- Table and projection summaries escape stored text before rendering. The shared `escHtml` in `lib/html-utils.js` (which also escapes single quotes and returns '' for null/undefined) is now the one used everywhere; the duplicate helpers in dashboard, real-estate, tax-harvest and projections were removed.

### Added

- Self-hosted remote MCP: `POST /mcp` serves the same read-only tools over stateless Streamable HTTP, authenticated with `Authorization: Bearer $FIRE_API_KEY` (constant-time check; 503 when the key is unset, never anonymous). The hosted Netlify deploy has no `/mcp` (#492).
- Bridge protocol module (`app/bridge-protocol.mjs`): pure shared protocol for the hosted MCP browser bridge — frame schemas (`HELLO`, `CHALLENGE`, `PROVE`, `READY`, `CALL`, `RESULT`, `END`), `seq`/`id`/`deadline` checks, `PROVE` signing string (`"fire-bridge/v1" ‖ relayOrigin ‖ sid ‖ nonce ‖ scope ‖ expiresAt`), size limits, `verifyProve` (ECDSA P-256 signature check over the signing string, WebCrypto), public-JWK validation for `HELLO`, challenge expiry, and test vectors (#509).
- Stripe webhook receiver `POST /api/sync/stripe/webhook` (self-hosted): verifies Stripe signatures with a 5-minute tolerance, fails closed until a signing secret is stored, rate limited (#348).
- Stripe webhook idempotency (self-hosted): durable event-ID replay protection. After signature verification, `event.id` is looked up in a JSON store under the data directory (atomic write via temp file + rename). Duplicate IDs return `200 { received: true, duplicate: true }` without reprocessing. Store capped at 10,000 entries; entries older than 30 days pruned on write. Event ID validated against `^evt_[A-Za-z0-9_]+$`. Concurrency-safe via in-process promise chain. (#491)
- Quick Start Hub: six-step card on the Dashboard (privacy, accounts, retirement assumptions, provider, backup, explore), progress from real state on every render, dismissal in `localStorage` with reopen button (#223).
- Quick Start card controller: shows the Dashboard Quick Start card after privacy consent (no reload needed), with dismiss and a reopen control that stays reachable; step buttons open their tabs (#444).
- Quick Start card styling (progress, step list with 44px tap targets, dismiss and reopen controls), and both Quick Start scripts are precached by the service worker for offline loads (#440).
- Quick Start steps now reflect real state: privacy consent, accounts, projection profile, connected providers (only `connected: true` counts), Drive backup and Chaos Mode; recomputed on each render, never stored (#484).
- Quick Start Hub browser acceptance: `tests/e2e-ui/quick-start.spec.js` covers consent, six steps with progress and optional labels, step navigation, dismiss/reload/reopen, and phone width (#398).
- Stripe (self-hosted): Settings connection card with five-state status (not configured / not connected / connected / partial / failed with error code), last-sync display from `lastSyncOutcome`/`lastSyncedAt`, recovery hints per state, and confirm-guarded disconnect that deletes the encrypted restricted key (synced side-gig transactions stay). Permissions: read-only restricted key; retention: key stored encrypted until disconnect; no live provider check; webhook handling not implemented (#261, #349).
- Chaos Mode household profiles now filter inapplicable Insights mitigations and prune hidden selections from browser storage (#480).

- Chaos Mode household profile controls: a 👤 toggle opens a panel to save or clear a household profile that persists and rehydrates with Chaos state, and hides when Chaos is off (#399).
- Insights: add an Early-Retirement Cash Buffer tile (warns when FIRE is reached and cash plus CDs cover under 2 years of expenses) and cover the CD Maturity Concentration tile with e2e tests using relative maturity dates (#335, #336).

- Stripe (self-hosted): add a read-only balance-transaction client with cursor pagination, safe 401/429 errors, and partial-page recovery; no route/UI or credential persistence is added (#346).
- Stripe (self-hosted): sync read-only balance transactions into the side-gig ledger by canonical transaction ID, preserve manual/Etsy rows, resume partial batches without reporting full success, and record bounded outcomes; payouts remain excluded (#347).
- Stripe (self-hosted): bound each balance-transaction page fetch to a 10-second deadline; timeout errors are sanitized and later-page failures preserve partial rows/cursor (#454).

- Etsy (hosted): persist a sanitized last-sync outcome in browser storage so failures survive reloads; clear it on success, disconnect, lost grant, or reconnect (#321).
- eBay (hosted): persist a sanitized last-sync outcome in browser storage; failures survive reloads, success replaces failure, and OAuth reconnect or lost grant clears stale state (#326).

- Docs: `docs/hosted-mcp-browser-bridge.md` proposes the hosted MCP browser bridge: a memory-only relay, browser-held session keys, OAuth bound to a live browser session, short sessions, replay protection, a relay threat model and a proposed split into child issues. Design only; no code (#341).
- Docs: `docs/stripe-overlap-audit.md` records where a Stripe connector could overlap eBay, Etsy, manual rows and bank deposits, the canonical Stripe key, and the rule that payouts are never income (#261).
- Docs: add `docs/canonical-transactions.md` describing the current Stripe mapper, source provenance, cross-provider duplicate limits, and the manual user correction path (#344).
- `scripts/fin-checkin.mjs`: the weekly financial check-in as a script. It pulls net worth, runway, CDs, concentration and price freshness through the read-only MCP code, picks the action item by fixed rules, and makes at most one 9router call to rewrite the templated text (templated fallback when it is down). Flags `--no-model`, `--rates`, `--json`; documented in the README with a Task Scheduler example.
- Insights: a Precious Metals Share tile appears when metals are over 10% of net worth (#222).
- `docs/integration-status-matrix.md` records each connector's credential location, status source, five-state vocabulary and test coverage. It now reflects eBay's completed configured/status work in both runtimes (#322/#324) and self-hosted last-sync outcome (#323); hosted browser outcome persistence remains tracked by #326. Live provider/account acceptance remains manual (#301).
- CoinTracker: `GET /api/sync/cointracker/status` (both the Express route and the hosted function) answers `configured` and `connected`, and the card hydrates from it on load instead of showing whatever the last client call happened to write. The sealed token travels in the `Authorization` header rather than the query string, so it never lands in access logs; a blob the server cannot unseal is dropped so the card offers Connect instead of failing on every sync, and a deploy without `SYNC_MASTER_KEY` says "not configured" and hides Connect (#294).
- Accounts: `HSA` is now its own account type, selectable in the Add Account form and accepted by `POST`/`PUT /api/accounts`. It counts as invested (the equities bucket) in the dashboard, allocation chart, rebalancing table and MCP `get_net_worth`, so it never lands in "Other Assets"; `get_accounts` gains an `hsaTotal` and an optional `type` filter (#271).
- MCP: `get_recurring_charges({ minOccurrences })` infers subscriptions and recurring bills from the stored spending transactions — merchants charged at a steady weekly (3+), monthly (3+) or annual (2+) interval with amounts within 10% — and reports each one's amount, last/next expected date, monthly equivalent and the combined monthly and annual totals. Grouping strips per-store noise from merchant strings, and a price rise inside the tolerance keeps the series. There is no subscriptions model; this detects, it doesn't store (#268).
- MCP: `get_transactions({ from, to, category, merchant, limit })` exposes `state.spendingTransactions` (CSV imports and Plaid sync) newest first, with `count`/`matched`/`total` and per-category totals for the filtered rows. Dates are validated as `YYYY-MM-DD` and filtered on the parsed instant, since CSV imports write locale dates (#267).
- MCP: `get_upcoming_events({ days = 90 })` returns a date-ordered list of CD maturities inside the window, plus CDs that matured in the last 7 days with a negative `daysAway` so they get acted on. `days` is clamped to 1–730 (#270).
- MCP: `get_insurances` returns each policy's amount and frequency, normalized monthly and annual amounts, and combined totals, reusing the app's own aggregates helpers (#269).
- State now records a top-level `lastSavedAt` timestamp on every save, and `dataFreshness` reports it as `lastSavedAt`/`daysSinceSave` so a consumer can tell when the data was last edited. A backup restore keeps the backup's own timestamp (clamped to now if it's in the future); state written before this field existed reports `null` (#272).

### Fixed

- Quick Start card now actually appears: the layout manager adopts it while hidden (`data-lm-adopt`) and places it first on the Dashboard instead of stranding it in an emptied column; the progress line ("N of 6 done") and real "Optional" labels render, done steps stay clickable, and the reopen control honours `hidden` (#398).
- e2e-ui: Playwright blocks service workers, so per-test `page.route` mocks are not bypassed by the precaching worker (9 Stripe card scenarios failed on every PR after #484).
- Stripe connection card: a 404 from the status route (a deployment without Stripe routes) shows the self-hosted guidance again instead of "Unable to load Stripe status"; other failures still show the load error.
- Compact summary bar now reflows when the device rotates within the narrow breakpoint, and the e2e layout test waits for the tab fade-in animation before measuring card positions (fixes flaky `chaos-and-layout.spec.js` "a card alone in its section spans the full width").
- Side Gig Ledger manual-entry form now stacks with visible labels at tablet/phone widths, and the tax summary wraps without horizontal overflow (#173).

- Expenses: budget hints and Tax Estimator summary rows have explicit spacing and stay within their layout cells at desktop and mobile widths (#168).
- Privacy policy now describes the Plaid and Etsy integrations: what each fetches, that both are opt-in, where tokens live (a sealed blob in browser `localStorage` on the hosted site, `data/tokens-*.json` self-hosted), the third-party hosts contacted, and how to delete or revoke them (#314).

- Etsy card (self-hosted) now shows "Last sync failed (code)" from the status endpoint's `lastSyncOutcome` instead of a success-colored timestamp (step 1 of #302; hosted deploy is step 2).
- Vehicle depreciation estimate returns no value for model years before 1886 or more than one year ahead, instead of looping once per year of age.
- Imported-files table escapes file name, source and date before inserting them into the page.
- **Fixed:** projection span uses shared normalizeSpanYears (browser & server) — capped at 120 years, defaults to 30
- **Fixed:** projection settings summary values are HTML-escaped
- eBay: self-hosted `GET /api/sync/ebay/status` now reports `configured`, so a deploy with no `EBAY_CLIENT_ID` is distinguishable from a revoked token (step 1 of #301).
- eBay: self-hosted sync records its last outcome. `GET /api/sync/ebay/status` returns `lastSyncOutcome: { at, ok, errorCode }`, so a failed sync stays visible after a reload and a successful one clears it. Codes only, never tokens or provider messages (step 2 of #301).
- eBay (hosted): `GET /api/sync/ebay/status` is a Netlify Function that reports `configured`, so the browser-only deploy can tell "no credentials" from "no token" (step 3 of #301).
- Promo: re-rendered the hero spot (`brag-22s`, `site/assets/fire-tracker.mp4` and `poster.jpg`) from the current demo seed, so it shows the 95% metals payout (gold $7,220, net worth $287,897.50) and the shared FIRE headline (25.8%, ~12 years to FIRE) that the dashboard and MCP `fire_status_summary` now agree on (#309).
- Docs: MCP tool count is 20 in the README tool list (now including `get_transactions`, `get_recurring_charges`, `get_upcoming_events`), FEATURES.md and the security checklist; the integration matrix names the Drive token file `data/tokens-gdrive.json`; the privacy policy no longer says data lives "exclusively" in `localStorage`, and Section 3 now covers the opt-in eBay and CoinTracker integrations.
- MCP `fire_status_summary` now uses the dashboard's FIRE calculation (`FireAggregates.fireStatus`: net worth, progress, years to FIRE), and the promo demo seed stores the mocked metals payout, so Claude and the dashboard report identical numbers (#178).
- Plaid status now says why it can't sync instead of a blanket "Not Linked". `GET /api/sync/plaid/status` (and the hosted function, which answers 200 even when `PLAID_CLIENT_ID`/`PLAID_SECRET` are missing) reports `configured`, a `lastSync: { at, ok, errorCode }` outcome and `reauthRequired`. A failed fetch stores a sanitized `lastErrorCode` on the item — `ITEM_LOGIN_REQUIRED`, `ITEM_LOCKED`, `INVALID_ACCESS_TOKEN` and `USER_PERMISSION_REVOKED` mean the grant is dead until re-link, and the frontend says "Re-link required" instead of "Linked". Codes only: no tokens, provider messages or payloads are stored or returned, and a successful sync clears the flag. Shared code list lives in `app/lib/plaid-status.js` so the Express route and the hosted function can't disagree (#293).
- Etsy card on the hosted deploy now says "Etsy is not configured on this deployment (ETSY_CLIENT_ID / SYNC_MASTER_KEY)" instead of "Disconnected" when the function has no credentials, and hides the Connect button in that case — the browser holds the token there, so status was computed without ever asking the server whether connecting could work (#219).
- Net-worth history is no longer empty on the hosted deploy: the browser records one snapshot per day on load and after each save when `GET /api/state` is unreachable (the Express timer that owns the field never runs there), using the same aggregates the dashboard shows. Self-hosted behavior is unchanged — the server still owns `netWorthHistory` and drops a client copy (`app/lib/daily-snapshot.js`) (#275).
- Google Drive restore now refuses a `fileId` that is not in this server's own backup folder (or is trashed) before fetching any content. Previously the route passed the ID straight to `alt=media` under the server's single Drive grant, which reads any file that grant can see — not just backups. The hosted function does the same check. Route-by-route authn/authz matrix and logging review recorded in `docs/security-hardening.md` (#279).
- Google Drive card keeps showing Connected after a refresh on the hosted deploy (#246).
- Integration status cards no longer read a slow `/api/state` as "this is the hosted deploy". `isBrowserOnlyMode()` inferred the deploy mode from `syncedRevision === null`, which is also true of a self-hosted tab whose hydration has not answered yet, so a connected eBay/Etsy/Drive integration could render as "Disconnected" on first paint. `app/lib/deploy-mode.js` now holds one explicit answer, reported by the first `/api/state` probe and awaited (bounded) by every status path (#292).
- Quotes no longer freeze on the hosted deploy: `/api/prices` fell through to the catch-all and returned 404, so every refresh tick returned silently and positions kept the last import's price. The hosted function now answers it with the same keyless per-symbol Yahoo chart read the self-hosted route falls back to, and a failed refresh warns instead of passing quietly (#218).
- Settings: checkboxes in Notifications & Alerts and Plaid sync now sit inline with their labels (#171).
- Insights: the equity share excludes crypto, matching the Asset Allocation chart (#169).
- **Fixed:** the production `ignore` command now returns 1 (build) when `CACHED_COMMIT_REF` or `COMMIT_REF` is empty, and quotes both. Unquoted, an empty `CACHED_COMMIT_REF` made the shell drop the argument, so `git diff --quiet` compared a commit to the working tree and could exit 0, skipping a production deploy instead of failing open.
- Privacy modal no longer shows the GitHub docs nav row (#166).
- **Fixed:** tax rate is HTML-escaped in the tax-harvest summary
- Insights: broad-market funds such as VTI no longer trigger the single-stock concentration warning, and its copy and the CD-maturity copy read correctly (#170).
- Dashboard: the Asset Allocation legend sits under the chart, so long labels are no longer clipped (#167).

### 2026-10-22 — Skip no-op Netlify production deploys

- **Changed:** `netlify.toml` gains a `[context.production]` `ignore` command, so a push to `main` only deploys lifefire when `app/`, `netlify/`, `netlify.toml`, `package.json` or `package-lock.json` changed. Docs, screenshot/diagram regeneration, tests, `promo/`, `site/` and `config/` no longer spend 15 production-deploy credits each. Deploy previews are unaffected (free), and a missing `CACHED_COMMIT_REF` makes the check fail open so the build still runs.

### 2026-10-22 — Rebalance chaos sweep

- **Added:** `simulate_rebalance` takes `chaos: true` to sweep single-leg moves (liquid asset classes and your top positions, several sizes) under bear/base/bull return assumptions net of estimated capital-gains tax, ranked by a metric you choose (`app/lib/rebalance-sweep.js`). Default returns are placeholders; supply your own, including per-symbol overrides, in `options.returns`. Output is a table with no recommended row, and the tool stays read-only. The single-move path is unchanged.

### 2026-10-21 — Drive backup verifies its round trip

- **Docs:** the Drive backup P0 is closed against all of its acceptance criteria; README, FEATURES (moved out of Planned) and `docs/integrations.md` now record the self-hosted round trip (2026-10-15) and verify-before-success.
- **Changed:** a Google Drive backup now reads the uploaded file back, decrypts it and compares it to what was sent before reporting success (`uploadBackupWithToken`, so self-hosted and the Netlify function both get it). A mismatch or unreadable file fails the backup with `gdrive_verify_failed` and the UI shows "Backup failed", not "Backup saved and verified". The response includes `verified: true`. A file that fails verification (including a plaintext copy) is deleted from Drive so list and restore never offer it.

### 2026-10-15 — Drive backup status docs

- **Changed:** FEATURES, README and integrations now show the hosted Google Drive round trip as verified (2026-10-14); self-hosted verification is still open.

### 2026-10-14 — Vertical short (showcase board)

- **Added:** `brag-22s-vert`, a narrated 9:16 cut of the hero spot (22 s, 1080x1920, burned-in captions from the narration), published to `site/assets/brag-22s-vert.mp4`. `promo/render.js` reads `size` from `spot.json`; `promo/pipeline.sh` accepts `"synth": "<spot>"` so a spot can reuse another spot's music. The six 55–65 s tour spots stay unpublished (see TASKS: split them first).

### 2026-10-14 — Diagrams and feature links (showcase board)

#### Added

- `docs/diagrams/architecture.mmd` (app, API, sync routes, hourly timers, MCP server, db.json) and `docs/diagrams/projection-dataflow.mmd` (one db.json feeding the browser projection and the MCP tools). `visual-docs.yml` renders them to SVG with mermaid-cli and rewrites the README's `visual-docs` block via `scripts/visual-docs-readme.mjs`.
- `promo/spots.json`: five more features linked to a spot or screenshot; three non-visual features marked `"visual": "none"`.

### 2026-10-14 — CoinTracker connected accounts

#### Fixed

- CoinTracker still synced "0 wallets" after #192. The structure outline from that PR showed the real payload: `get_connected_accounts` returns `connected_accounts[]`, and each account's fiat value is in `balance`/`calculated_balance` strings, keyed by `connected_account_handle`. The parser didn't search `connected_accounts`, and it read `balance` only as a coin quantity, so no account passed the wallet check. `app/lib/cointracker-connector.js` now reads that shape:
  - each account becomes one row (`balance`, falling back to `calculated_balance`), keyed by the handle and typed by `connected_account_type`;
  - accounts flagged `values_unavailable` are kept as they were, not set to $0;
  - truncated lists are treated as partial;
  - a non-USD base currency updates nothing: every account is skipped (rows kept) and the sync is partial, because fire has no FX conversion;
  - the tool's maximum `limit` is requested when it publishes one;
  - currency strings like `"688.65 USD"` parse.
  - On holding rows, `balance` still means quantity.
- `tests/unit/server-ratelimit-flag.test.mjs` (from #194) sent 8 × 301 requests and started a server per request, so under full-suite load it timed out and slowed other server tests. It now uses one listener per case. A single 301-request burst proves the 429, and the other cases check the limiter's `RateLimit-*` headers with one request, which cuts the file from up to 40 s to about 2.5 s.

#### Added

- 6 tests in `tests/unit/cointracker-connector.test.mjs`, using a fixture that mirrors the live `get_connected_accounts` structure with made-up values. They cover reading accounts, `values_unavailable`, truncation, non-USD, `balance` on holdings, and the `limit` argument.

### 2026-10-14 — e2e rate-limit flake

#### Fixed

- The e2e-ui job on #192 failed `data-integrity.spec.js` › "live price refresh" at its seed `POST /api/state`, and then passed on rerun. Cause, measured with a per-minute request counter on the e2e server: the suite sends more than 225 `/api` requests per minute even at the slower local pace, and about 600 per minute at CI speed. The general limit is 300 per minute per client, so late tests got 429s. `config/playwright.config.js` now sets `FIRE_RATE_LIMIT_DISABLED=true` for its own server, and the journeys config inherits it. `app/server.js` honours the flag only when `NODE_ENV` is explicitly `test` or `development` (the Playwright server sets `NODE_ENV=test`). If `NODE_ENV` is unset, misspelled or `production`, the server keeps its limits, and it logs a warning either way. A failed seed now prints the response status and body.

#### Added

- `tests/unit/server-ratelimit-flag.test.mjs`: the limiter still returns 429 after 301 requests when the flag is unset, when it's set to anything other than `true`, and when `NODE_ENV` is unset, `production`, misspelled or `staging`. With the flag set and `NODE_ENV` `test` or `development`, all 301 requests succeed.

### 2026-10-14 — `.env.example` matches the code

#### Changed

- CI: repo-health shared kit pinned to `nitsuah/.github@a0df883` (was `7d3c243`), which no longer ships the stale `msgpack` advisory row.
- `.env.example`: documents `FIRE_ADMIN_KEY` (required in production for key rotation) and adds the optional Etsy block (`ETSY_CLIENT_ID`, `ETSY_SHARED_SECRET`, `ETSY_REDIRECT_URI`). Removes `SECRET_KEY` and `DATABASE_URL`, which nothing in `app/`, `netlify/`, `scripts/` or `config/` reads.

### 2026-10-14 — CoinTracker asset-level portfolios

#### Fixed

- CoinTracker sync on the hosted deploy reported "0 wallets · CoinTracker returned no wallets or accounts fire could recognize" for an account holding ETH, POL, AVAX, BTC and PIXL. `app/lib/cointracker-connector.js` now reads holdings by asset (an array of asset rows, or an object keyed by ticker) as one **CoinTracker portfolio** account, using the reported total or the sum of USD values. Asset rows are no longer mistaken for wallets. More USD-value key spellings are recognized.

#### Added

- When CoinTracker's response still can't be read, the sync returns `payloadShape`: the structure with every value replaced by its type and address-like keys masked. The CoinTracker card shows it in a collapsible block so it can be shared. 6 new tests in `tests/unit/cointracker-connector.test.mjs`, including one that checks no amounts, labels, addresses or strings leak into the outline.

### 2026-10-14 — Drive backup errors explain themselves

#### Fixed

- On the hosted deploy, a failed Drive call showed only "Drive list failed. Try again later.", and Netlify's function logs don't keep the detail. `app/lib/gdrive-backup.js` now builds every Drive error from Google's response body: the status, Google's message, and its reason code (for example, "Google Drive API has not been used in project … or it is disabled" / `accessNotConfigured`). `netlify/functions/gdrive-backup.mjs` returns that message plus a `reason` field, so the Settings panel shows it. Errors that don't come from Drive keep the generic text. Covered by a new test in `tests/unit/netlify-gdrive-backup.test.mjs`.

### 2026-10-14 — Google Drive backup on the hosted deploy

#### Fixed

- On lifefire.netlify.app, Connect / Back up / Restore for Google Drive returned `{"error":"This API endpoint is not available in the hosted browser deployment."}` because no function served `/api/backup/drive/*`. New `netlify/functions/gdrive-backup.mjs` serves status, authorize, callback, back up, list and restore. Two new `netlify.toml` rewrites (`/api/backup/drive` and `/api/backup/drive/*`) are placed before the catch-all.

#### Changed

- `app/lib/gdrive-backup.js`: split into store-free primitives (`requestTokens`, `refreshTokens`, `uploadBackupWithToken`, `listBackupsWithToken`, `downloadBackupWithToken`, plus the existing AES-256-GCM helpers) that the hosted function reuses. The Express wrappers keep the encrypted token file and behave as before. `db.js` is now loaded lazily.
- `app/lib/managers/gdrive-backup.js`: on the hosted deploy, the Settings panel keeps a sealed token blob in its own localStorage key and sends it with each call. It backs up the browser's state, applies a restored state locally, and drops the blob when the grant is revoked or unreadable. `/#gdrive-connected=` results are only accepted from a connect that this tab started.

#### Added

- `tests/unit/netlify-gdrive-backup.test.mjs` (19 tests, Google HTTP mocked): authorize redirect, callback to a sealed blob, ciphertext-only upload, token refresh and reseal, list, restore round trip, wrong-key and corrupted backups (`422`, JSON), dead grants (`401`, JSON), and Drive outages (JSON). `tests/unit/netlify-api.test.mjs` asserts the new rewrites come before the `/api/*` catch-all.
- Docs: hosted setup in `docs/integrations.md` and `.env.example`. Manual step: add `https://lifefire.netlify.app/api/backup/drive/callback` to the GCP OAuth client's redirect URIs.

### 2026-10-14 — Price freshness: server-side re-price + stale flags

#### Fixed

- **Prices stopped refreshing after 2026-09-26.** Positions and metals were re-priced only by `app/lib/prices.js` in an open dashboard tab, and the server's hourly net-worth snapshot just copied the stored values forward. With no tab open, every snapshot from 09-26 to 10-14 read exactly $1,040,480.27. The server now fetches quotes before each hourly snapshot (`app/lib/server-reprice.js`: Alpha Vantage/Polygon when configured, otherwise Yahoo's crumb-free chart endpoint; gold/silver via `metals-prices.js`). It applies them through the same merge rules as `PATCH /api/state/live-values`, which moved to `app/lib/live-values.js`. A dry run against the live DB priced 14/14 tickers and both metals.

#### Added

- `app/lib/data-freshness.js`: `dataFreshness` on the MCP `fire_status_summary`, `get_net_worth` and `get_portfolio`. It reports oldest/newest price, `daysStale`, `stale` (more than 3 days), last import, `positionsWithoutPriceSource` (e.g. the Vanguard CIT CUSIPs 92202V344/92202V476, which have no ticker) and vehicle valuation age. `get_portfolio` positions carry `priceUpdatedAt`.
- `netWorthHistory` entries record `pricesAsOf` and `stale`. `get_net_worth_trend` returns both per point (`null` on older snapshots) and a `stalePoints` count.
- `docs/weekly-checkin-prompt.md`: the check-in opens with "Prices are N days old" when `daysStale` > 3 and lists positions with no price source. The fire-coach skill follows the same rule.

### 2026-10-09 — Price provider fallback fix

#### Fixed

- `app/lib/prices-provider.js`: an unknown `PRICE_PROVIDER` value ran Yahoo and then retried Yahoo for the symbols it missed, because the missing-symbol fallback only skipped the literal `'yahoo'`. The fallback now skips whenever Yahoo was the provider that ran, so each price fetch makes one Yahoo request. `tests/unit/prices-provider.test.mjs` asserts the single request.

### 2026-10-09 — Nightly "AI user" journeys + review pass

- **Added:** `tests/journeys/`: 7 Playwright journeys over the demo seed with mocked prices, a frozen clock and Chart.js animation off, and one visual baseline per step (19). `npm run test:journeys`, `config/playwright.journeys.config.js`, and `.github/workflows/journeys.yml`, which runs nightly through the shared nitsuah/.github harness: failures become fingerprint-deduplicated `bot:journey` issues, and BUGS.md and metrics live on the `bot/journeys` branch. Soak: 70/70 green.
- **Changed:** the promo price mocks moved to `promo/demo-mocks.js`, shared by `capture.js` and the journeys.
- **/promo refresh:** spots.json culled to 57 user-visible features, 43 of them with a visual. The journeys now also write `docs/screenshots/<feature-id>.png` (`npm run capture:screenshots`; `visual-docs.yml` PRs them). Published spots were re-captured. Fixed #174 (the seed's net-worth history was dropped, so captures showed an empty trend) and #175 (the demo wallet was `vitalik.eth`, now the unregistered `fire-demo-wallet.eth`; the ENS placeholder is `name.eth`).
- **Review pass:** one AI pass over the app, the Pages site and the promo materials filed #166–#175 (`bot:review`).

### 2026-10-09 — prices-provider tests

#### Added

- `tests/unit/prices-provider.test.mjs`: 26 unit tests for `app/lib/prices-provider.js` with all HTTP mocked. They cover provider selection (`PRICE_PROVIDER`, Alpha Vantage and Polygon keys), both providers' success and failure paths (429, HTTP errors, empty and malformed bodies, network errors), the Yahoo fallback and crumb refresh, and `fetchYahooChart`.

### 2026-10-08 — Docs accuracy pass (CodeRabbit review of the stash vault mirror)

- Docs now say BNB Chain and Avalanche refresh native balances only (priced tokens come from the five Blockscout chains), the hosted Plaid function still duplicates the Express handlers, and dev dependencies do ship in the Docker image (H-13). The fire-coach skill fetches financial data only for questions that need it, qualifies the HSA reimbursement rule, notes the CoinTracker MCP early-access gate and gives the current Customize → Skills upload path. The chaos-24s storyboard is in the Docs Index.

### 2026-10-08 — Marketplace hookups beyond eBay

#### Added

- **Etsy order sync.** Etsy Open API v3 OAuth 2.0 with PKCE (read-only `transactions_r shops_r`) pulls paid shop receipts into the Side Gig Ledger as `etsy-<receipt_id>` rows (category Etsy). Revenue excludes the sales tax Etsy remits and partial refunds; fees are estimated from Etsy's fee schedule and flagged `feesEstimated`; the tax tag is left for you. Self-hosted keeps the tokens encrypted in `tokens-etsy.json` (like eBay) and merges server-side (`/api/sync/etsy/{authorize,callback,status,toggle,sync,disconnect}`); the hosted deploy serves authorize/callback/sync from a new Netlify v2 Function (`netlify/functions/etsy.mjs`) and keeps a `SYNC_MASTER_KEY`-sealed blob in the browser, with status/toggle/disconnect handled browser-side. A revoked grant removes only the API-synced rows. New env: `ETSY_CLIENT_ID`, optional `ETSY_SHARED_SECRET`, `ETSY_REDIRECT_URI`.
- **Etsy connection cards** in the Side Hustle Hub and in Settings → **Marketplace Connections**: connected/disconnected state, last sync, Sync Now, Disconnect and an on/off toggle.
- **Mercari, Poshmark and FB Marketplace CSV import.** The ledger's upload button (now **Upload sales report (CSV)**) also reads Mercari sales history and Poshmark sales report exports and a new fill-in FB Marketplace template (`app/templates/fb-marketplace-sales.csv`, linked next to the button). Header sniffing with column aliases; canceled/returned rows skipped; dedupe by order id or a stable content hash, so re-uploads are skipped. Assumed columns are documented in `docs/integrations.md`.
- **Mercari and Poshmark fee calculators** next to eBay/Etsy/FB: Mercari 10% of item + buyer shipping with an opt-in 2.9% + $0.50 processing fee (Mercari has charged it to sellers and to buyers at different times); Poshmark $2.95 under $15, 20% at $15+. Logged sales keep the item cost as cost basis.
- The manual ledger form's category list gains Etsy, Mercari, Poshmark and FB Marketplace.

#### Changed

- `reseller-autopilot` skill and the `hustle-60s` promo (spot, share copy, capture list) cover Etsy sync, the CSV imports and the new calculator tabs.
- Connector status reads (`GET /api/sync/<provider>/status`) no longer count against the 30/min sync rate limit (the general 300/min limit still applies). Each page load reads every connector's status, so quick reloads used to 429 the status cards.

### 2026-10 — Narrated promo spots + money-maker skills

#### Added

- **Narrated promo videos.** The promo pipeline now voices every spot with Kokoro-82M (offline, Apache-2.0) and ducks the music under the voice. It also writes `captions.srt`. `brag-22s` and `chaos-24s` are narrated, and seven new narrated tours (57–83s) cover every feature: `tour-85s`, `plan-65s`, `chaos-60s`, `insights-60s`, `hustle-60s`, `connect-55s` and `yours-60s`. They're built from a data-driven composer (`promo/tour/`) whose scene timing follows the narration.
- **Landing page: "Everything fire does, in 85 seconds."** A new section plays the narrated tour (`site/assets/tour.mp4`, 720p, on demand). The hero and Chaos videos are republished with narration (the hero's "Tap for sound" now plays the voice-over).
- **Claude skills for low-touch income.** `skills/reseller-autopilot` handles pricing from sold comps, net after fees on eBay, Etsy, Mercari, Poshmark and FB Marketplace, listings, cross-listing, a weekly routine and an MCP tax check. `skills/passive-income-lab` covers eight AFK income streams with realistic ranges, runway-first rules, the income → FIRE-number math and 30-day launch plans.

#### Fixed

- The Side Hustle Hub's **Etsy and FB Marketplace fee calculators** never appeared when their tab was clicked, because a CSS class kept them hidden. Covered by a new Playwright spec.
- Promo capture failed in a fresh checkout or worktree (`/repo/data` on a read-only mount; ESM couldn't find `node_modules`).

#### Changed

- The promo demo seed tags its side-gig sales (three resales and one personal item) and has one position below cost basis, so the tax summary and tax-loss harvesting cards show real numbers.

### 2026-10-07 — Visual showcase

- **Added:** Visual showcase ([standard](https://github.com/nitsuah/.github/blob/main/showcase/STANDARD.md)): `promo/spots.json` lists every shipped FEATURES.md entry and links the existing launch video(s) to the features they show (screenshot links get filled in as screenshot CI lands); the Pages site loads the shared expand kit (click-to-expand images, fullscreen button on videos). `<html data-no-expand="images">` keeps the page's own lightbox for images, so the kit only adds the video buttons.

### 2026-10 — Multichain crypto account value

#### Added
- **Multichain value for ENS/0x crypto accounts.** ⟳ Refresh now totals native coins plus priced ERC-20 tokens across Ethereum, Base, Optimism, Arbitrum and Polygon, plus native BNB and AVAX balances on BNB Chain and Avalanche (native only, no tokens) (`app/lib/multichain-balance.js`). It uses keyless Blockscout explorers and publicnode.com RPCs, and filters spam tokens: unpriced, flagged as scam, few holders, or absurd values. The row shows a per-chain breakdown, plus ⚠ when a chain couldn't be read. The ENS lookup card uses the same source, with top tokens per chain. Previously only mainnet ETH counted.

#### Changed

- The hosted `fire-api` no longer imports `web3-prices`/`config/chains.json` for the ENS lookup (and `netlify.toml` no longer bundles the file). Etherscan-family keys are now used only by the server-side wallet tracker.

#### Docs
- Brought every doc up to date: the README architecture tree (route split, CoinTracker, multichain, Netlify functions) and integrations; integrations.md (multichain section); privacy policy (lookup services); FEATURES; TASKS/ROADMAP status; METRICS coverage; and `copilot-instructions.md` (it claimed SQLite/Postgres; the app uses `db.json`).

### 2026-10 — CoinTracker wallet sync (#139)

#### Fixed (follow-up)
- ENS/address crypto refresh failed with `ETH RPC error: Internal error`: the retired `cloudflare-eth.com` gateway was replaced with `ethereum-rpc.publicnode.com` (override with `ETH_RPC_URL`), the same default the ENS resolver uses.
- **Hosted site: gold/silver and crypto refresh were broken.** `fire-api` imported the `ethers`-based ENS resolver, which Netlify's function bundle doesn't ship, so the whole function crashed (`Cannot find module 'ethers'`), metals included. It now resolves ENS with the dependency-free resolver in `crypto-balance.js`. Crypto account ⟳ Refresh works on the hosted site through a new stateless `POST /api/accounts/refresh-crypto`. The hosted metal refresh no longer throws on an undefined variable, and both refreshes now save the new value in browser-only mode.
- The first live connect logged in, but CoinTracker's MCP server rejected the token. The authorize request now asks Auth0 for an MCP-audience token (`audience`, configurable with `COINTRACKER_AUDIENCE`). A 401 now shows the rejected token's shape (format, `aud`, `scope`) in the card, and CoinTracker's own login errors are passed through instead of a generic `access_denied`.

#### Added
- **CoinTracker connector (optional).** Settings → CoinTracker Wallets connects through OAuth 2.1 + PKCE (dynamic client registration, `mcp:read offline_access`) and reads wallet balances from CoinTracker's read-only MCP server. CoinTracker offers no REST API or personal token. The same `/api/sync/cointracker/*` routes run on Express and as a Netlify Function, and neither stores anything: the token is sealed with `SYNC_MASTER_KEY` and kept in the browser.
- Each CoinTracker wallet becomes a Crypto account, tagged "CoinTracker" with its sync time and per-asset holdings, so the dashboard shows the multichain total and each wallet's value. Balances refresh automatically on load when they are more than 6 hours old.
- **Dedupe, with CoinTracker as the source of truth:** a manual crypto account with the same address or ENS is adopted (it keeps its name and APY and takes CoinTracker's value) and is restored on disconnect. Ticker-only or address-less manual entries are listed as possible duplicates. Wallets can be excluded, and partial syncs never remove wallets. The MCP server's net worth no longer double-counts tracked wallets that CoinTracker also reports.
- "Inspect CoinTracker tools" lists CoinTracker's MCP tools (no portfolio data) and the one used for balances. `COINTRACKER_BALANCE_TOOL` pins it.

### 2026-10 — Chaos mode, customizable layout, fire-coach skill

#### Added (follow-up)
- **Section layouts:** every tab is now a board of sections. Each section has a column layout (1, 2, 2 wide-left, 2 wide-right, 3, 3 wide-center, 4) and its cells stack cards. A card alone in a section spans the full width, and the fixed per-tab grids (such as the locked Growth Settings column) are gone. Customize mode is a drag-and-drop builder with highlighted targets, a drop placeholder and "New section" gaps.
- **Chaos sequences:** parent care → funeral → inheritance or inherited house; wedding → child → daycare ends; job loss → new job. Follow-ups show "after …" in tooltips and chips.
- **More good events:** inherited house (sell, move in or rent out), refinance, car loan paid off, roommate/house hack, settlement payout, family gift. The catalog now has 37 events.
- **Costs that outrun inflation:** rent (+1%/yr), child costs (+1%), elder care (+3%), insurance after a claim (+2%), and medical and vet bills (+2%/yr) escalate in the real-terms projection. Descriptions quote the inflation setting.
- **🛡️ Mitigations** in Insights: tick coverage you have (pet insurance, HSA/low-OOP plan, disability, dental, umbrella, water-backup, gap, credit freeze, safe-harbor withholding, emergency fund). Chaos shrinks the covered hits and charges the premiums every year. Each card shows what it saves and costs in the current simulated life.
- `promo/chaos-24s` (renamed from `chaos-22s`) adds a Mitigate scene and uses chaos seed 23, which includes a funeral → inherited house sequence.

#### Changed (follow-up)
- Promotions are a signing bump or 5–6 years of extra savings rather than a permanent raise, since wages are flat in real terms.
- Merged the strict CSP (#150): the Chaos/🎲 buttons use `data-csp-click-action`, and chip colors and layout previews are set via the CSSOM. A new browser test asserts no CSP violations.

#### Fixed (follow-up)
- Same-year chain follow-ups, and follow-ups of top-up events, were dropped; they now run in year order.
- On phones, 3- and 4-column sections now collapse to one column (a CSS specificity bug left them at two).
- The widget picker traps Tab, keeps focus on the row you acted on and returns focus to its opener. Malformed saved layouts are rejected or sanitized before use.
- Landing page: zoomed images toggle actual size with Enter/Space, and the picker screenshot keeps its position when made zoomable.
- Bear / Base / Bull: after the strict-CSP change (#150) the click delegation passed the offset as a string, so "8" + "0" projected an 80% return. The offset is now coerced to a number, with a browser test.

#### Added
- **🌪️ Chaos mode:** a toggle next to Bear/Bull on Projections and on the Dashboard growth chart rolls seeded, realistic life events onto the projection. There are 30 events in 8 categories, each with a life-average probability, an age window, a lifetime cap, a repeat gap and 2–3 predefined outcomes. The app shows ▲/▼ category-colored markers, a dashed "Without chaos" line, event details in the chart tooltip, an event-chip timeline that follows the 1Y–All window, and 🎲 reroll. The chart's FIRE-crossing markers, the Milestone Predictions estimates (marked 🌪️) and the run-out age all follow the chaos path. The toggle and seed are saved in localStorage (`app/lib/chaos-events.js`, 20 unit tests, plus a browser test that the engine with no events reproduces the app's projection exactly).
- **How chaos changes net worth:** one-time costs and gains land in the year they happen and then compound (or fail to) with the rest of the portfolio. Recurring costs and income change the yearly savings, or the yearly withdrawal once retired, for their duration. A job loss costs the lost months of savings plus real spending; the FIRE number's tax padding is left out, since there's no paycheck to tax. Paycheck events (job loss, pay cut, bonus, RSUs) are skipped when Expenses → gross income is under $5k.
- **Customizable layout:** clicking a card title collapses it on every tab. ✎ Customize adds pointer drag (mouse and touch) and ↑/↓ reorder, and Dashboard cards can move between columns. ＋ Add widget pins any card from another tab to the Dashboard and leaves a "Move back here" placeholder; ✕ removes Dashboard cards and ↺ Reset restores a tab. Saved in localStorage (`app/lib/layout-manager.js`).
- **fire-coach Claude skill** (`skills/fire-coach/`): `SKILL.md` maps questions to MCP tools, with a FIRE financial playbook and an app guide as references. `skills/README.md` covers installation.
- **Landing page:** new Chaos mode and "Make it yours" sections, the `chaos-24s` demo video, and the skill in the Claude section. The nav adds "Chaos", and the Plaid footnote reflects the Netlify Functions from #146. Screenshots are larger (wider page, wider image column), and every screenshot and the Chaos video open full size on tap or click; tapping again shows actual pixels.
- **Promo:** `promo/chaos-24s` spot. `capture.js` now also shoots the chaos chart, tooltip, phone and Customize/picker views, using shared price mocks and chaos seed 60.
- 8 Playwright tests for chaos and layout (`tests/e2e-ui/chaos-and-layout.spec.js`).

#### Changed
- Card titles are focusable and show a collapse chevron; they keep their heading role.
- After you arrange the Dashboard by hand, wide screens (≥1400px) keep the two columns instead of the fixed three-column grid.
- Service worker cache is bumped to `fire-tracker-v4` and precaches the two new scripts.

### 2026-09 — Drive backup, privacy and security doc accuracy (PR #149)

#### Fixed
- Google Drive setup docs describe the OAuth client flow the code actually uses (no service-account mode) and list `SYNC_MASTER_KEY` as required.
- Privacy policy discloses the opt-in encrypted Drive backup under self-hosted mode (`drive.file` scope, encrypted token in `data/tokens-gdrive.json`), lists the Google endpoints it calls, and explains how to delete it.
- `security-hardening.md` Remaining Gaps is one well-formed table again, with H-01, H-03, H-05, H-06, H-07, H-12 and H-13 and their status.
- TASKS/METRICS/CHANGELOG no longer imply CI enforces coverage codebase-wide: the thresholds apply only to the 8 files in `coverage.include`.

### 2026-09 — Split sync routes, Plaid on the Netlify deploy (PR #146)

#### Added
- **Plaid routes on the Netlify deploy:** `netlify/functions/plaid.mjs` serves Link, exchange, accounts, positions and transactions at the same `/api/sync/plaid/*` paths. No access tokens are stored on the server. The browser holds an AES-256-GCM token (rolling 180-day expiry) that also carries the transaction cursor.
- Hosted Plaid needs `PLAID_HOSTED_ACCESS_KEY` outside the sandbox and a 64-hex `SYNC_MASTER_KEY`. It checks both before calling Plaid.

#### Changed
- `app/routes/sync.js` is split into `app/routes/ebay.js` and `app/routes/plaid.js`, and the token file helpers are in `app/lib/token-store.js`. Route paths are unchanged.
- Plaid accounts and positions record `plaidItemId`. A partial sync replaces only the items that synced, and responses report `syncedItemIds` and a `warning`.

#### Fixed
- `/plaid/positions` no longer wipes saved positions when every item fails, and Plaid rows saved before item ids existed are replaced instead of duplicated.
- `/plaid/status` reports `lastUpdated` again, and token saves no longer collide on a shared temp file.

### 2026-09 — eBay on the Netlify deploy (PR #130)

#### Added
- **eBay routes on lifefire.netlify.app:** Marketplace Account Deletion, Connect (authorize/callback) and Sync are served by Netlify Functions at the same `/api/sync/ebay/*` paths the Express server uses. The deletion endpoint is live, and eBay accepted it on 2026-09-26.
- Browser-only eBay mode keeps only an encrypted token blob in `localStorage`. The server stores nothing.
- If eBay access is revoked (`invalid_grant`), the token and the API-synced ledger rows are removed and the user is told. Uploaded report rows and manual entries are kept.

#### Changed
- The deletion and sync logic lives in `app/lib/ebay-handlers.js`, which both Express and the Functions use.

#### Fixed (PR #132)
- eBay Sync Now returned 502 in production. The Order API rejects the filter `orderfulfillmentstatus:{FULFILLED}`, so sync now uses `{FULFILLED|IN_PROGRESS}`.
- Plaid Link called `create-link-token` with GET, but the route only accepts POST.

### 2026-09 — Hardening, tests, real MCP tools (PR #129)

#### Added
- **FIRE progress sub-line:** past 100% it shows safe-withdrawal income and how many times it covers spending; before that, estimated years to FIRE.
- **Daily local backups** of db.json (`data/backups/`, newest 14 kept) and cleanup of stale temp files.
- **MCP:** `get_diversification_score`, `get_swr_sensitivity` and `simulate_rebalance` now return real results.
- **Playwright data-integrity suite**, and the UI suite now runs in CI.

#### Changed
- Net-worth, interest and expense math lives in one shared module (`app/lib/aggregates.js`) used by both the browser and the server.
- The container's time zone defaults to America/New_York.
- Removed the MCP stub tools that only returned `not_implemented`.

#### Fixed
- Switching tabs kept the previous tab's scroll position.
- The notification icon 404'd.

### 2026-09 — Income vs. assets cleanup

#### Changed
- **Side hustle income is no longer counted in net worth** (dashboard banner, allocation chart, projections, `getAggregateNetWorth`). It's income: once paid out it already sits in a cash balance, so adding the ledger too double counted it. It stays on the income side (Annual Income sub-line, cash flow).
- **Crypto staking/lending yield counts toward Annual Income** alongside HYSA and CD interest (`getEstimatedAnnualInterest().staking`; MCP `estimatedAnnualInterest.staking`).

#### Added
- **Net Worth History**: the server records a daily net-worth snapshot (`netWorthHistory`, updated hourly for the current day). There's a dashboard chart with 1M/3M/1Y/All ranges and change stats, and MCP `get_net_worth_trend` is now implemented (latest, 7/30/365-day and since-start changes, optional `days` limit).
- **Price-move alerts**: holdings that move at least N% in a day (default 5%, configurable in Settings) raise a bell alert and push once per symbol per day.
- **Side Gig Ledger tools**: totals strip (sales, fees & shipping, item costs entered, net profit, missing-cost warning), "Tag all untagged as…", an "Only items missing a cost" filter, and Enter-to-next-row cost entry.
- "Live · 3:42 PM · Today −$2,855" freshness pill on Top Investment Positions (greys out as "Prices as of …" once quotes are over 30 minutes old), plus each position's daily % move under its last price.
- Asset Allocation (and the banner bar) split out **Crypto** (blue) and **Precious Metals** (gold) slices with their own drill-downs; Other Assets is now neutral grey.

#### Fixed
- **The service worker served stale code forever.** Shell assets were cache-first under a fixed cache name, so browsers with the worker installed kept running old JS after every deploy. They are now network-first, with the cache as an offline fallback (cache v3).
- **Full saves from an out-of-date tab are refused** (`stateRevision` / `baseRevision` → 409) instead of overwriting newer data; the tab re-syncs and asks you to redo the change.
- **Stale tabs re-sync when you come back to them.** A tab left open reloads the data from the server when it becomes visible again (skipped while an edit is in progress), so editing in an old tab no longer posts its hours-old copy over newer changes.
- Matured CDs no longer count toward estimated interest (dashboard, Annual Income, cash flow, MCP).
- MCP `get_net_worth` floors underwater real estate / vehicle equity at $0, matching the dashboard.
- **Open tabs overwrote newer data every 5 minutes.** The background price refresh called `saveState()`, posting the tab's entire state, so an older tab silently reverted edits made elsewhere (e.g. a corrected eBay import). It now writes only price-derived fields via `PATCH /api/state/live-values`.

### 2026-09 — Live market values, Other Assets, interest roll-up (PR #126)

#### Added
- **Live gold/silver** (`/api/metals`): Metal accounts are valued at what a dealer pays — oz × spot × 95% (gold) / 88% (silver) — refreshed every 5 minutes.
- **Other Assets** dashboard card: metals (with the spot × payout math), real estate and vehicle equity, and other valuables, with a total.
- **Interest estimates**: HYSA/cash accounts with an APY show green est. yearly earnings in Cash & Fixed Income; HYSA + CD interest is rolled into the Annual Income banner and a new Savings Interest cash-flow row. MCP `get_accounts` reports `estimatedAnnualInterest`.
- Per-type holdings badges (savings green, cash teal, crypto blue, CD amber, metals animated gold/silver sheen).

#### Fixed
- **Stock prices stopped updating** when Yahoo's v7 quote API returned 401; `/api/prices` now falls back to the crumb-free v8 chart endpoint, so position value/PnL stay live.
- **eBay report import double-counted shipping labels** ("Total selling costs" already includes them), understating side-gig net; it now matches eBay's Net sales. Re-importing the same report refreshes changed rows in place.
- Income Sources / Monthly Expenses start expanded on desktop (collapsed only on phones) instead of looking empty.
- `side-gig-tax.js` threw `round2 is not defined` under Node (MCP `get_side_gig_tax_summary`, tests); the metals refresh timer blocked process exit and was never scheduled in the browser (undeclared `metalsRefreshTimer`).

#### Changed
- MCP `get_net_worth` reports metals/other valuables as `otherAssets` instead of folding them into cash.

### 2026-09 — eBay notification signature verification (PR #123)

#### Security
- **Marketplace Account Deletion notifications are now signature-verified** (CWE-345). `POST /api/sync/ebay/marketplace-account-deletion` checks eBay's `X-EBAY-SIGNATURE` (ECDSA, public key per `kid` fetched from the Notification API and cached) over the raw request body, falling back to `JSON.stringify(body)` as eBay's SDKs do, before purging tokens or disabling sync. Unsigned, tampered or unknown-`kid` notifications get `412`; key-lookup failures or missing `EBAY_CLIENT_ID`/`EBAY_CLIENT_SECRET` get `503` so eBay retries. Previously the endpoint trusted only the secret URL + verification token.

### 2026-09 — Coverage gate + docs reset

#### Fixed
- Branch coverage restored above the 70% threshold (74.85%, 484 tests via `tests/unit/finance-calcs-branches.test.mjs`) and CI now runs `npm run test:coverage`, so the threshold fails the build for the 8 files in `coverage.include` (not the whole codebase) (#118, #119).
- Docker `test` image can write coverage output (`chown node:node /app`) (#119).

#### Changed
- Netlify deploy-status badge in README (#117); generated `coverage_summary.txt` untracked (#121); vitest / coverage-v8 5.0.1, prettier 3.9.8 (#114–#116).
- Planning docs reset for 2027 (`pmo-ff`): completed roadmap/TASKS items condensed into FEATURES/CHANGELOG, open 2026 Q4 items carried into 2027 Q1, relative doc links fixed, breadcrumb navigation + README docs index added.

### 2026-09 — Side gig tax tagging

#### Added
- **Tax tags on Side Gig Ledger sales** (`app/lib/side-gig-tax.js`): tag each sale as business/resale, personal, gift or free ($0 basis) with an optional item cost. The ledger shows an estimated-taxable summary, flags untagged sales and personal/gift sales missing a cost, and treats personal losses as non-taxable and non-deductible.
- **MCP tool `get_side_gig_tax_summary`** (read-only, optional `year`).

#### Fixed
- `get_side_gig_income` grouped every entry under "Other" with $0 gross because it read legacy `platform`/`gross` fields; it now reads `category`/`revenue`.
- The eBay calculator no longer folds item cost into Fees/Expenses; it is stored as `costBasis` (net is unchanged).

### 2026-09 — Product / UI + Reliability pass (PR #111)

#### Added
- **eBay Marketplace Account Deletion endpoint** (`GET/POST /api/sync/ebay/marketplace-account-deletion`) with the SHA-256 challenge handshake, token purge on notification, and `EBAY_VERIFICATION_TOKEN` / `EBAY_NOTIFICATION_ENDPOINT_URL` config; `trust proxy` so the OAuth redirect and endpoint URL follow the real host/protocol.
- **Precious metals** — `Metal` account type (gold/silver + troy oz) with live spot valuation (`app/lib/metals-prices.js`, metals.dev + Yahoo `GC=F`/`SI=F` fallback) and `POST /api/accounts/:id/refresh-metal`.
- **eBay sales-report CSV upload** (`app/lib/ebay-report.js`) into the Side Gig Ledger with dedupe by item + report range; the main CSV import recognises the format too.
- **Unified add form** — Import CSV is now the first/default option; crypto Name/Identifier are interchangeable (ENS, 0x address or ticker) client- and server-side; wallet tracking appears under the form for Type = Cryptocurrency.
- **Insights tab** (renamed from Taxes) with Portfolio Insights, Tax-Loss Harvesting, Portfolio Rebalancing and five new watchers (emergency fund, savings rate, CDs maturing, aggressive SWR, crypto share).
- **Side Hustle Accelerators** — seven rotating, dismissible ideas with video/guide links and a motivational empty state.
- **Dashboard** — interactive drill-down Asset Allocation (replaces Quick Stats); 3-column top row on wide screens; Retirement Growth Path expander.
- **Responsive shell** — hamburger nav drawer, single-bar summary at narrow widths (bell pinned right; moves into the top bar in portrait), collapsible cash-flow cards, collapsible position details (+ column) at phone width, Financial Overview 3-column cash-flow row on wide screens.
- **Settings** reordered with colour-coded groups; eBay/Plaid connectors moved here from Financial Overview.
- **Projections panel** — Growth Scenario and Milestone Focus sections in one card; growth presets drive the milestone preset; Early Retiree retires at 50.
- `app/lib/fetch-utils.js` `fetchJson`; JSON 404 for unmatched `/api/*`.
- Real-browser UI suite (`tests/e2e-ui`, Playwright) grown to 50 tests; unit suite to 472 tests.

#### Changed
- **Retirement drawdown is cash-first** — cash (Cash/Savings/money-market) is spent before invested assets, which grow at the non-cash return; both projection copies updated; cash fraction clamped; zero-asset retirements now record depletion.
- Emergency Fund milestones now scale off annual expenses (they were scaled off the FIRE number, ~12× too large).
- Financial Overview holdings/properties/vehicles use the full content width; Expenses tab leads with Basic Budget (consistent two-line labels) with Tax Estimator beside Spending Upload.
- Vehicles: Estimate button lives in Actions.
- Ledger table tolerates sync-shaped entries (`platform`/`gross`/`fees`).
- Playwright Docker image pinned to 1.63.0 to match `package.json`.

#### Fixed
- Wallet add/sync/lookup no longer throws `Unexpected token '<'` on API 404s.
- SWR selector compared values as text (4 never matched "4.0", 3.25 matched nothing) — now numeric with a Custom option.
- Notification dropdown rendering under dashboard cards (stacking-context trap on the banner).
- Dead sidebar collapse arrow; summary banner shrinking under its content once data loaded; positions table sideways scroll and insurance fields overlapping at narrow widths.
- Metal edit/PUT validation (positive weight, valid type, stale value/timestamp cleared); eBay deletion acknowledged only after full cleanup; malformed JSON rejected by `fetchJson`.
- Several review-round fixes (CodeRabbit) across projections, CSV a11y, position expand keys and hustle storage.

### Since the last changelog update (merged to `main`, Aug 27 → Sep 18)
- **Plaid transaction sync** (`POST /api/sync/plaid/transactions`, #108) with auto-categorization, cursor persistence and modified/removed handling; Fidelity CSV import disabled while Plaid sync is active. Follow-up fixes: apply `data.modified`/`data.removed`, not just `data.added` (was silently losing posted/reversed changes while still advancing the cursor); an item finishing pagination with zero new transactions no longer counts toward the "all items failed" 502 path; exhausting the 20-page defensive cap while Plaid still reports `has_more: true` now discards that item's partial batch and keeps the original cursor instead of silently skipping the unfetched remainder; a `saveTokens()` write failure now returns a specific 5xx instead of reporting `status: 'success'` with a stalled cursor.
- **Security** — `FIRE_API_KEY` required by default (`FIRE_AUTH_DISABLED=true` opt-out), Caddy HTTPS with loopback-only app port, MCP read-only guard test (found and fixed a write tool) (#105); CSP/SRI headers (#91); fail-fast and rate-limit fallback tests (#107).
- **UI wiring** for eBay sync, wallet manager, vehicle refresh and Drive backup (#103).
- **Expenses CSV spending upload** with auto-categorization and merchant mapping; ENS wallet lookup; collapsible nav and dashboard scroll fixes.
- Tax fix (TN missing from no-income-tax states) and true FIRE-basis expense total (#93).
- MCP portfolio-analysis tools and persisted price-target handling fix (#89); MCP now 12 functional tools + 7 stubs.
- Test coverage gap closed (branch/function thresholds met), webhook sync end-to-end and Playwright UI suites added.
- Dependency bumps (vitest 5, eslint 10.10, Playwright 1.63, express-rate-limit 8.7, hono, qs, fast-uri, globals) and METRICS refreshes.

### Added

- **MCP Server** (`app/mcp-server.mjs`) — 8 read-only tools (`fire_status_summary`, `get_net_worth`, `get_accounts`, `get_portfolio`, `get_cds`, `get_expenses`, `get_projection_settings`, `get_side_gig_income`) over stdio via `@modelcontextprotocol/sdk`.
- `.mcp.json` project-scoped MCP config; `scripts/test-mcp.mjs` smoke-tests all 8 tools end-to-end.
- **Privacy modal** — GDPR-style consent gate backed by `docs/privacy-policy.md`; acceptance persisted to localStorage.
- **API key middleware** — `FIRE_API_KEY` env var gates all `/api/*` routes.
- `app/lib/html-utils.js` — shared `escHtml()` XSS escape utility loaded before all table scripts.
- `SESSION_SECRET` startup warning; `httpOnly` + `sameSite: lax` added to session cookie config.
- `OAUTH_CALLBACK_URL` environment variable for configuring the OAuth redirect URI instead of deriving it from the port.
- JSONata mapping expressions validated at template creation time (`POST /api/sync/templates`).
- Webhook type validated against supported values at template creation time.
- JSONata evaluation times out after 5 seconds; timer handle cleared in `finally` to prevent leaks.
- `AbortSignal.timeout(10000)` on all outbound Yahoo Finance fetch calls.
- `defaultState()` extracted from `initDatabase` and reused in `readState` fallback.
- Express error-handling middleware in `server.js` catches unhandled route errors and returns 500 JSON.
- `findAvailablePort` rejects immediately on empty candidates array.
- API endpoints for managing user profiles and authentication.
- CRUD operations for income, expense, and investment transactions.
- Data models for financial records (income, expenses, investments, assets, liabilities).
- **Settings Page** — Unified configuration page with notification preferences, export/import, projection defaults, privacy/terms, and danger zone.
- **Milestone Presets** — 5 financial profiles (Conservative, Standard, Aggressive, Barista FIRE, Coast FIRE) with dynamic targets based on user's income/net worth.
- **Diversification Tips Redesign** — Data-driven dismissible tiles with curated educational links, persisted via localStorage.
- **Vehicle Estimate Overlay** — Complete CSS styling for the vehicle value estimate tooltip/overlay.
- **eBay & Plaid Integration UI** — Functional connection status checks and Plaid Link SDK integration in Settings page.

### Changed

- Agent instructions (`.github/copilot-instructions.md`) now require closing tracked work in the same PR: update `docs/TASKS.md`, `docs/ROADMAP.md` and this changelog before the last push, and confirm `git diff origin/main...HEAD --stat` includes them before merge; added `.github/pull_request_template.md` with a "Closes TASKS item(s)" checklist.
- **Projection drawdown** — portfolio now withdraws `annualExpenses` per year after retirement age instead of continuing to accumulate; both `projections.js` (browser) and `finance-calcs.js` (server/MCP) updated.
- **db.js atomic writes** — `writeState` serialises to a `.tmp` file then `fs.renameSync` to prevent corrupt state on mid-write failure.
- **db.js `readState`** — distinguishes missing file (returns `defaultState()`) from corrupt/unreadable file (throws, propagating to Express error handler).
- **`routes/state.js`** POST merges `req.body` over current persisted state (not `defaultState()`); deep-merges `expenses` and `projectionSettings`; type-guards both nested fields against non-object payloads.
- **`routes/accounts.js`** POST validates non-empty name; PUT validates name when supplied and validates `value`/`apy` with `Number.isFinite`.
- **`routes/cds.js`** POST and PUT validate maturity as strict `YYYY-MM-DD` string with UTC round-trip check; rejects numeric timestamps and normalised invalid dates.
- **`crypto-utils.js`** — `SYNC_MASTER_KEY` validated lazily at call time (not module load) so server starts without it; random fallback key removed.
- **`sync.js`** — `oauthState` consumed immediately after CSRF verification; auth code removed from logs; `rawBody` required for HMAC (no `JSON.stringify` fallback); `mapping` type-checked before `jsonata()` call.
- **`real-estate.js` manager** — IDs now use `Date.now() + random suffix` (matches vehicles.js) to avoid millisecond collisions.
- **`yahoo-prices.js`** — crumb validation rejects empty, HTML, or oversized (>100 char) responses.
- **`mcp-server.mjs`** — negative equity preserved (removed `Math.max(0, ...)` clamping); `monthlyExpenses` derived from `fireNumber × swr / 12`; CD sort uses `Number.isFinite` to exclude `NaN` durations.
- **`webhook-integration.js`** — CD id ordering fixed so upstream id overrides fallback; `expenses` validated as plain object before spread; `sideGigLedger` entries deduplicated by stable id or content fingerprint.
- **`charts/allocation.js`** — stale filter reset when portfolio total is zero; non-position categories (CDs, Other, RealEstate, Vehicles) no longer unconditionally match every row.
- `readState` returns full default state schema on parse failure instead of empty object.
- `GET /api/sync/init` sets `req.session.oauthState` instead of replacing the entire session.
- `GET /api/sync/data` wraps token file read and decryption in try/catch.
- `routes/prices.js` validates `req.query.symbols` is a string before `.split()`.
- `managers/accounts.js` `saveEditAccount` validates `value` is finite before mutating state.
- `managers/vehicles.js` `saveEditVehicle` preserves `trim`, `color`, `monthlyPayment`, `notes` when edit form omits those inputs.
- `managers/cds.js` CD start date default uses local date instead of UTC `toISOString()`.
- `managers/real-estate.js` `saveEditRealEstate` preserves `notes` when input is not in the DOM.
- `tables/dashboard.js` `renderQuickStatsList` uses null-safe element lookups.
- `tables/liquid.js` CD entries missing `maturity` or `rate` are skipped.
- `tables/projections-table.js` `coastYears` clamped to 0.
- `charts/cd-ladder.js` empty-state hides canvas and inserts placeholder; tooltip normalises undefined `cd.rate` to 0; `var` replaced with `let`.
- `charts/allocation.js` unused `ALLOC_CATEGORY_KEYS` constant removed.
- `webhook-integration.js` warn/error logs no longer include full data payload.
- `yahoo-prices.js` cookie extraction uses `headers.getSetCookie()` on Node 18+.

### Fixed

- `DELETE /api/accounts/:id` returned HTTP 444 for a missing account; corrected to 404.
- **Retirement projection depletion math** — corrected money run-out calculation when real return < SWR; now accurately computes depletion age using continuous compounding for base/bull/bear scenarios.

### Security

- XSS: `escHtml()` applied across all table renderers (`positions`, `liquid`, `vehicles`, `side-gig-table`, `dashboard`, `real-estate`, `fixed-income`).
- XSS: `data-acc-name` attribute pattern in `positions.js` prevents onclick injection via account names.
- CSRF: `oauthState` deleted from session immediately after verification to prevent replay.
- HMAC: webhook handler rejects requests where `req.rawBody` is absent.
- Session: `httpOnly` and `sameSite: lax` flags added; startup warns on weak or missing `SESSION_SECRET`.

### Added (earlier)

- API endpoints for managing user profiles and authentication.
- CRUD operations for income, expense, and investment transactions.
- Data models for financial records (income, expenses, investments, assets, liabilities).
- Initial calculations for net worth and basic FIRE progress indicators.
- Basic data persistence layer (file-based db.json).

## [0.1.0] - 2026-06-03

### Added

- Project initialization

[Unreleased]: https://github.com/nitsuah/fire/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/nitsuah/fire/releases/tag/v0.1.0
