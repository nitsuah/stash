---
up: "[[repos/fire]]"
title: "fire · TASKS"
source: https://github.com/nitsuah/fire/blob/main/docs/TASKS.md
kind: repo-doc
repo: fire
---

# Tasks

> 🧭 [fire](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · **Tasks** · [Changelog](./CHANGELOG.md) · [Metrics](./METRICS.md) <!-- nav -->

updated: 2026-10-30

- [x] Hosted privacy modal loads the policy (#631).
- [x] Hosted deploy skips the self-hosted Stripe status route (#632).
- [x] Relay Wrangler config added; deploy stays with the owner (#515/#633).

- [x] Self-hosted Drive reconnect-required case covered (#262/#630).

---

## Stripe for the Side-Hustle Hub (#261)

- [x] Evaluation: [stripe-side-hustle-eval.md](./stripe-side-hustle-eval.md). Keep Stripe read-only and do not integrate payments.
- [x] Pure Stripe-vs-manual duplicate-candidate finder (#596).
- [x] Optional account-scoped `canonicalKey` in the mapper (#597).
- [ ] Owner decision on hosted read-only Stripe (#598).
- [ ] Live-provider acceptance with the owner's restricted key (manual).
- [x] Plaid endpoint and product list pinned by a test (#263).

## Hosted MCP browser bridge

- [x] Bridge protocol module with test vectors (child 2, #509): frame schemas, PROVE signing string, seq/id/deadline/size checks, replay and tampering vectors.
- [x] Relay: browser sessions over a non-hibernating WebSocket (child 3, #510): `relay/` session core (HELLO/CHALLENGE/PROVE, approved scope and expiry checks, ping, grace, idle and hard expiry, END), Durable Object adapter and Worker entry; memory only, with a storage-API guard (known modules and API names) and no-payload-logging tests.
- [x] Relay: Streamable HTTP `/mcp` (child 4, #511): `relay/mcp.mjs` with initialize, ping, `tools/list` filtered to the approved scope, `tools/call` forwarded as CALL, 15 s deadline, 4 in flight, 30 calls/min, 256 KB cap, §6 error mapping, GET/DELETE 405; tool groups in `app/bridge-scope.mjs`, checked-in tool catalog with a drift test.
- [x] Relay: stateless OAuth authorization server (child 5, #512): protected-resource and AS metadata, signed `client_id` registrations (24 h), signed pending authorizations (5 min) in the consent URL fragment, `/authorize`, `/authorize/complete`, `/token` with PKCE S256, `<sid>.<random>` codes (60 s, single use) and tokens, token scope is the approved scope, no refresh tokens, revocation on session end. Nothing stored.
- [x] Hosted MCP consent page (child 7, #514), UI and handshake: `#/mcp-connect` shows the unverified client name, redirect host, tool groups (transactions unticked), session length (15/30/60) and a "no fire data" state, becomes the bridge host under a Web Locks lock, offers the return link, and the relay host is added to `connect-src`. Playwright covers approve and deny against a fake relay. The tool core ships to the browser as `app/lib/mcp-tools.browser.mjs` (7b), and Playwright covers approve serving one `tools/call` on demo data.
- [x] Browser tool core and approve path (child 7b, #514): `app/lib/mcp-tools.browser.mjs` re-exports `handleTool`, so approving on the consent page no longer fails closed; the Playwright spec drives approve against a fake relay and checks one `tools/call` answered from demo data on the real tool core.
- [x] Tool core as native ES modules (child 7a, #514): `finance-calcs`, `aggregates`, `side-gig-tax`, `rebalance-sweep`, `net-worth-history`, `cointracker-merge`, `data-freshness`, `recurring-charges` and `daily-snapshot` are now `.mjs` (no bundler, no build step; Node 22 `require(esm)` keeps the server and vitest working). `net-worth-history` imports the aggregates directly instead of `finance-core`. The page loads them as module scripts with temporary `window.X` bridges, and the classic scripts after them are `defer`red so they still run in order. Shipped to the browser by 7b.
- [x] Browser bridge host (child 6, #513): `app/bridge-host.mjs` with Web Locks leader election, a non-extractable ECDSA session key held in tab memory only, the WebSocket client, independent scope/expiry/idle/grace/rate/seq checks, READY-mismatch and reload ends, get_transactions trimming to the 256 KB cap (`truncated`, `nextOffset`, bounded `byCategory` with `otherCategories`), a metadata-only activity log and the "Connected agent" banner renderer. Wiring it into the page (loading the tool core in the browser) is part of the consent page child (#514).
- [x] Sealed mode core and shim (child 10, #517): `app/bridge-sealed.mjs` and `app/fire-bridge.mjs` with tests for a key-swapping relay, a relay without the pairing secret, replay, reordering and reflection. Relay carrier, consent-page pairing and BridgeHost glue are #600.
- [x] Docs for the hosted bridge (child 9, #516): privacy policy section with the plaintext-in-memory disclosure, README hosted section (tab must stay open, session limits) and security-hardening checklist rows.

## Priority product/reliability pass — Sep 27, 2026

These items came from the current browser/production pass. **P0** items are correctness, data-integrity, security, or broken-primary-workflow issues; **P1** items are high-value UX/integration work that should follow immediately.

### P0 — Data integrity & broken primary workflows

- [x] **Fix gold/silver spot-price API 400/non-JSON failures**
  - Completed in PR #138: hosted Netlify routing reaches the metals handler; Yahoo fallback uses browser-like headers plus query1/query2 fallback; non-JSON upstream failures become structured JSON errors.
  - Done 2026-09-28: PR #138 merged

- [x] **Fix wallet/ENS refresh and return aggregate cross-chain USD value**
  - Completed in PR #138: hosted ENS resolution fans out across supported EVM chains, aggregates successful USD values, and returns JSON-safe errors while preserving partial results.
  - Done 2026-09-28: PR #138 merged

- [x] **Google Drive backup round-trip verification before rollout**
  - Priority: P0. Backup is financial data and must not be considered production-safe until encryption, upload, download, and decryption have been proven end-to-end.
  - Scope: browser-first Google login/connect flow; link the Drive account before exposing backup actions; encrypt locally/server-side with the existing AES-256-GCM design; add an explicit test fixture that uploads an encrypted backup, downloads it, decrypts it, and byte/structure-compares the restored payload.
  - Acceptance Criteria: Google OAuth connect works from the browser; Drive only receives ciphertext; a fresh restore succeeds against a real or deterministic mocked Drive round trip; corrupted/wrong-key backups fail cleanly; UI cannot report a successful backup until the round-trip verification succeeds.
  - Rollout gate: do not change the README/marketing copy to imply backup safety beyond the tested guarantees until this passes.
  - Progress 2026-10-14: on lifefire.netlify.app the Drive button returned the fire-api catch-all 404 ("not available in the hosted browser deployment"). `netlify/functions/gdrive-backup.mjs` now serves every `/api/backup/drive*` route on the hosted deploy. Tokens are sealed in the browser as Etsy's are; the browser sends its state and applies the restored state. The Drive and crypto code is shared with Express through store-free helpers in `app/lib/gdrive-backup.js`. `tests/unit/netlify-gdrive-backup.test.mjs` covers the following against a deterministic mocked Drive: authorize, callback to a sealed blob, ciphertext-only upload, list, and restore round trip (structure-compared). It also checks that wrong-key and corrupted backups and dead or unreadable grants fail with JSON. The toml routing test covers the new rewrites.
    - Remaining (needs the user): ~~add the hosted redirect URI and do a live round trip on lifefire.netlify.app~~ (done 2026-10-14, see below); ~~a live round trip on self-hosted~~ (owner-confirmed 2026-10-15).
    - ~~Remaining (code): the UI still reports success after the upload, not after a verified round trip.~~ Done 2026-10-21 (#215): the backup reads the upload back, decrypts and compares it before reporting success.
    - 2026-10-14, first live run on lifefire.netlify.app: the OAuth connect worked once the Google account was added as a test user. Listing backups then failed with only "Drive list failed. Try again later." Drive errors now carry Google's own message and reason code (for example `accessNotConfigured` when the Drive API is disabled for the project), both in the panel and in the Express responses.
    - 2026-10-14, live round trip **verified on lifefire.netlify.app**: once the Drive API was enabled in the GCP project, connect → Backup Now → Restore worked end to end. Follow-up (with the CoinTracker/web3 account work): after a restore, trigger the account refreshes (price/crypto/CoinTracker) so restored rows don't show stale values until the next scheduled refresh.
  - Done 2026-10-21: every acceptance criterion now holds. Live round trip verified on the hosted deploy 2026-10-14 (PRs #188, #191, #201) and confirmed by the owner on self-hosted 2026-10-15; since #215 the UI reports success only after the uploaded file is read back, decrypted and matched.

- [x] **Prices and net-worth history went stale with no dashboard tab open**
  - Found by the 2026-10-14 weekly check-in: `priceUpdatedAt` stuck at 2026-09-26, the Vanguard CITs never re-priced, and 8 snapshots all equal to $1,040,480.27.
  - Done 2026-10-14: the server re-prices hourly before each snapshot; MCP tools report `dataFreshness`; snapshots record `pricesAsOf`/`stale`; the weekly check-in prints "prices are N days old" when N > 3.
  - Follow-up: the CIT CUSIPs still update only on a CSV import. Pricing them needs a fund-NAV source, or a Plaid holdings sync for the 401k.

### P1 — Integration & workflow improvements

- [x] **Serve Plaid on the Netlify deploy (lifefire.netlify.app)**
  - Priority: P1. Hosted browser deployment must support the same Plaid Link → exchange → accounts → positions → transactions workflow as Express; a JSON-safe 404/status stub is not sufficient.
  - Scope: split Plaid from app/routes/sync.js, extract transport-agnostic Plaid operations, expose the required Netlify Functions/rewrites, preserve encrypted browser/local-first token handling, and keep Express behavior unchanged.
  - Acceptance Criteria: Link, public-token exchange, account/position refresh, and transaction sync all work on lifefire.netlify.app; each hosted function has unit coverage; browser smoke coverage exercises the hosted routes; no /api/sync/plaid/* request can fall through to an HTML Netlify 404.
  - Progress 2026-09-30 (PR #146): `netlify/functions/plaid.mjs` serves all `/api/sync/plaid/*` routes, with unit coverage and the toml routing test; status is verified on the deploy preview. Remaining: a live Link → sync run on lifefire.netlify.app (set `PLAID_HOSTED_ACCESS_KEY` if `PLAID_ENV` isn't sandbox) and browser smoke coverage.
  - Rule going forward (from the PR #111 follow-up, merged here on 2026-10-01): any new `/api/*` route the SPA calls needs a Netlify Function, or a documented browser-only fallback, in the same PR.
  - `docs/integrations.md` already documents the hosted function (`netlify.toml` rewrite, browser-held AES-256-GCM token, `PLAID_HOSTED_ACCESS_KEY`). The privacy policy now covers Plaid and Etsy (#314).
  - Done 2026-11-23: the function now runs the shared `app/lib/plaid-service.js` (see the item below), so hosted and self-hosted share one Link → exchange → accounts → positions → transactions flow. `tests/unit/plaid-contract.test.mjs` runs it against both adapters, and `tests/e2e-ui/plaid-card.spec.js` covers the card's connect/re-link/empty/not-configured states on both. Not verifiable from CI: a live sandbox run on lifefire.netlify.app needs `PLAID_CLIENT_ID`, `PLAID_SECRET`, `PLAID_ENV` and `SYNC_MASTER_KEY` set in Netlify (plus `PLAID_HOSTED_ACCESS_KEY` outside sandbox).

- [ ] **Live Plaid sandbox run on the hosted deploy**
  - Priority: P1. Blocked on the owner setting `PLAID_CLIENT_ID`, `PLAID_SECRET`, `PLAID_ENV` and `SYNC_MASTER_KEY` in Netlify (plus `PLAID_HOSTED_ACCESS_KEY` outside sandbox).
  - Acceptance Criteria: on lifefire.netlify.app, Link → exchange → accounts → positions → transactions succeeds against the Plaid sandbox, and a forced `ITEM_LOGIN_REQUIRED` (sandbox `/sandbox/item/reset_login`) recovers through the Re-link (update mode) button.

- [x] **Split app/routes/sync.js (942 LOC): separate eBay and Plaid routes, extract the transactions handler (F-20260916-05)**
  - Done 2026-09-30 in fire#146: split into `app/routes/ebay.js` and `app/routes/plaid.js`, with token helpers in `app/lib/token-store.js`; `app/routes/sync.js` is now ~300 LOC. Paths and cursor semantics are unchanged and the tests pass. Accounts/positions responses gained `syncedItemIds`/`warning`.
  - Findings ledger: F-20260916-05 · BV 5 · TC 3 · RR 5 · size 3.

- [x] **Share Plaid operations between Express and the hosted Netlify function**
  - Priority: P2. Left over from the sync.js split (F-20260916-05, fire#146): `netlify/functions/plaid.mjs` still duplicates the Plaid operations instead of importing a transport-agnostic module.
  - Acceptance Criteria: Express and Netlify share one Plaid operations module with no Express router import; existing route contracts and unit tests stay unchanged.
  - Done 2026-11-23: `app/lib/plaid-service.js` holds every Plaid operation (no Express or Netlify import); `app/routes/plaid.js` and `netlify/functions/plaid.mjs` are thin adapters. The existing route and function tests pass unchanged.

- [ ] **CoinTracker MCP integration for wallet discovery/investigation** _(blocked on CoinTracker: the test account isn't enrolled in MCP early access)_
  - Priority: P1.
  - Goal: reduce manual wallet tracking and avoid unnecessary direct API calls by using CoinTracker's MCP integration where users already have wallet/activity data available.
  - Scope: define a provider boundary rather than coupling wallet UI directly to CoinTracker; use CoinTracker for discovery/investigation/history where appropriate, retain fire's normalized wallet/account model and aggregate USD value, and fall back to existing direct chain providers when CoinTracker is unavailable or incomplete.
  - Acceptance Criteria: provider capabilities and data ownership are documented; duplicate calls are avoided; users can see provider/source and last-refresh state; no private keys or signing capability are ever requested; existing direct-chain tracking remains functional.
  - Progress 2026-11-02 (#139/#240/#241/#242): the connector runs on Express and Netlify and reads wallet balances/holdings only over the read-only MCP (no transactions, cost basis, P&L, tax lots, private keys or signing). New wallets are suggestions; only explicit Add confirms/adopts one. Dismiss/Exclude persists, Include restores a previously confirmed wallet from cached data, and partial/failed syncs preserve unrelated manual/direct-chain data. The docs follow-up #242 synchronizes README, FEATURES, integrations, TASKS and CHANGELOG with this behavior. Added the Settings card and source tags, 42 unit tests, and docs in `docs/integrations.md`. Remaining: connect a real CoinTracker account (MCP is paid/early access), confirm the balance tool and payload shape with "Inspect CoinTracker tools", then tighten the normalizer and close this item.
  - 2026-10-01 live test: the OAuth redirect and login work, but the MCP server answered `401 invalid_token` for the issued token. The follow-up sends an Auth0 `audience` and reports the token shape on a 401. Retest on its deploy preview. Retest result: the token is now correct (MCP audience), but `permissions: []`. The test account isn't enrolled in CoinTracker MCP early access, so this item is blocked on CoinTracker enabling it.
  - 2026-10-14 live run on lifefire.netlify.app: MCP access now works and sync succeeds, but it reported "0 wallets · ⚠ CoinTracker returned no wallets or accounts fire could recognize". The account holds ETH, POL, AVAX, BTC and PIXL. The normalizer now also reads an asset-level portfolio (an array of asset rows, or holdings keyed by ticker) as one "CoinTracker portfolio" account. It no longer treats asset rows as wallets. When nothing is readable, the card shows the response's structure (field names and types only; values and address-like keys are stripped) so the parser can be fixed from it. Remaining: re-sync live; if it is still unreadable, share that outline and the Inspect output, then tighten the normalizer.
  - 2026-10-14 second live run: the structure outline showed the real payload. The balance tool is `get_connected_accounts`, which returns `connected_accounts[]` with `name`, `connected_account_handle`, `connected_account_type`, and the fiat value as `balance`/`calculated_balance` strings, plus `truncated`/`returned_count`/`total_count`. There are no addresses and no per-asset holdings. The normalizer now reads that shape, so each CoinTracker account becomes one row. Remaining: re-sync live and confirm the rows and totals match CoinTracker; then decide whether `balance` or `calculated_balance` should win, and whether idle accounts should be included.

- [x] **Multichain crypto account value (ENS/0x)**
  - Done 2026-10-01: ⟳ Refresh on an ENS/0x crypto account totals native coins and priced tokens across Ethereum, Base, Optimism, Arbitrum and Polygon, plus native BNB and AVAX balances on BNB Chain and Avalanche (native only, no tokens) via keyless Blockscout/publicnode lookups (`app/lib/multichain-balance.js`), with a per-chain breakdown and a partial-result warning. The ENS lookup card uses the same source. It replaced the Ethereum-only ETH balance (`nitsuah.eth`: ~$29 ETH-only → ~$445 including PIXL and Base tokens).

- [x] **Restore hosted gold/silver and crypto refreshes**
  - Done 2026-10-01 (#154, #155): `fire-api` crashed on Netlify (`Cannot find module 'ethers'`), which took down metals too; crypto ⟳ Refresh had no hosted route; the hosted metal refresh threw on an undefined variable; and the retired `cloudflare-eth.com` RPC broke ENS refresh. All fixed and verified against the live site.

- [ ] **CoinTracker export-file fallback when MCP isn't available**
  - Priority: P2. CoinTracker has no public REST API, and its OAuth only offers `mcp:read`/`mcp:write`, so there is no same-login fallback. Exchange balances (not on-chain) could instead come from CoinTracker's holdings/portfolio export, imported in the CoinTracker card when MCP reports `cointracker_no_access`, using the same merge/dedupe rules. On-chain wallets are already covered by the multichain lookup.
  - Blocked on: a sample export file to confirm the column format.

- [x] **Move eBay connector into the Side Hustle Hub**
  - Completed in PR #138: eBay is now a compact Side Hustle Hub integration with connection state and manual/automatic sync controls.

- [x] **Make eBay connection completion a toast + automatic sync**
  - Priority: P1.
  - Current behavior: browser callback shows `eBay connected. Use Settings → eBay Order Sync → Sync Now.`
  - Scope: replace the alert with the site's toast system; immediately start a sync after a successful connection; show progress/success/failure without requiring navigation to Settings.
  - Acceptance Criteria: successful OAuth returns to the Side Hustle Hub, a non-blocking toast appears, sync starts automatically, and the ledger refreshes when complete. Failure leaves the connector connected and gives an actionable retry state.
  - Done 2026-09-28 (#138): the OAuth return shows the app toast and starts the first order sync; a failed first sync keeps the connector and says so.

- [x] **Normalize Side Gig Ledger form controls to the site theme**
  - Priority: P1.
  - Scope: style `Tag all`, tax-tag selects, and item-cost inputs using the existing CSS tokens/components rather than browser/default white controls.
  - Acceptance Criteria: controls match dark/glass theme in desktop and mobile, retain accessible focus/contrast states, and have Playwright coverage at the Side Hustle Hub viewport sizes.
  - Done 2026-09-28 (#138): tax-tag, bulk-tag and item-cost controls use the theme tokens.

### Chaos mode, layout customization, Claude skill — Oct 1, 2026

- [x] **Chaos button for random life events on the projection graph**
  - Shipped: 🌪️ Chaos next to Bear/Bull and on the Dashboard chart; 30 events in 8 categories with life-average odds, age windows and predefined outcome buckets; ▲/▼ markers with hover/tap details on Dashboard and Projections (desktop + mobile); density follows the 1Y/5Y/10Y/All window; seeded with 🎲 reroll.
- [x] **Rearrange and collapse cards on every tab; Dashboard widgets from other tabs; persisted across sessions**
  - Shipped: click-to-collapse titles, ✎ Customize (drag + ↑/↓), ＋ Add widget / ✕ remove on the Dashboard, ↺ Reset; saved in localStorage like the growth-chart size.
- [x] **"SKILL" section: FIRE advice + how to use the app, ready to add as a Claude skill**
  - Shipped: `skills/fire-coach/` (SKILL.md, financial playbook, app guide) and `skills/README.md` install steps.
- [x] **Update the GitHub page for Chaos mode and missing feature details**
  - Shipped: landing page Chaos + "Make it yours" sections with the `chaos-24s` video, the skill in the Claude section, the Plaid footnote updated; README/FEATURES updated.

- [x] **Section layouts: a single card fills its row; per-row column layouts (2/3/4, wide-left/right/center) with a Datadog-style builder**
  - Shipped: section board on every tab, fixed per-tab grids removed, builder canvas with highlighted drop targets and "New section" gaps, phone single-column.
- [x] **Chaos realism: more good events, sensible sequencing, costs that outrun inflation, flat wages**
  - Shipped: follow-up chains (parent care → funeral → inheritance/house, wedding → child → daycare ends, job loss → new job), 7 new positive events, real-terms escalation linked to the inflation setting, promotions as bumps or 5–6 years of extra savings.
- [x] **🛡️ Mitigation tips that offset chaos events (e.g. pet insurance)**
  - Shipped: 10 mitigations in Insights → Portfolio Insights that shrink covered hits and charge premiums in the chaos projection, with per-life saves vs. costs.
- [x] **Chaos Mode mitigation as a personalized life-event decision path (#221)**
  - Shipped (children #337, #339, #338/#399/#479, #340/#480, #408): the optional 👤 household panel (pets, children, housing; every question skippable, changeable, clearable) saves `state.chaosProfile`, drops ruled-out events from the timeline with an "Excluded by profile" note, hides inapplicable mitigations in Insights and prunes stale picks. Unanswered questions change nothing. Verified end to end in the browser on the demo seed (pets none + children no + rent: 21 events, "Excluded by profile: pet events, child events, homeowner events", pet-insurance and water-rider hidden).
  - Not built, by design: relationship, employment and caregiving questions from the original proposal; add them as their own children if a mitigation or event depends on them.

### Narrated brags + money-maker skills — Oct 7, 2026

- [x] **Narrate every brag; 30s–1min+ spots that cover every feature**
  - Shipped: offline Kokoro TTS narration in the promo pipeline (`promo/narrate.py`, music ducked under the voice, `captions.srt` per spot); `brag-22s` and `chaos-24s` are now narrated; seven narrated tours built from a shared data-driven composer (`promo/tour/`): `tour-85s`, `plan-65s`, `chaos-60s`, `insights-60s`, `hustle-60s`, `connect-55s`, `yours-60s`. `promo/features.md` maps every feature to a spot. The landing page has a new full-tour section (`site/assets/tour.mp4`), and its hero and Chaos videos are narrated.
  - Also fixed: promo capture failed outside a checkout with `data/` and `node_modules/` (worktrees).
- [x] **Fix: Etsy and FB Marketplace fee calculators never opened**
  - Their panels start hidden by a CSS class, and the tab switch cleared only the inline style. Playwright coverage added (`tests/e2e-ui/side-hustle.spec.js`).
- [x] **Money-maker SKILLS: low-touch ("AFK") income**
  - Shipped: `skills/reseller-autopilot/` (comps-based pricing, eBay/Etsy/Mercari/Poshmark/FB net-after-fees, listing templates, cross-listing, weekly routine, tax check via MCP) and `skills/passive-income-lab/` (8 low-touch streams with realistic ranges and red flags, runway-first rules, income → FIRE-date math, 30-day launch plans). fire-coach hands off to both.
- [x] **Marketplace hookups beyond eBay (Etsy, Mercari, Poshmark, FB Marketplace)**
  - Priority: P1.
  - Scope: an Etsy Open API v3 OAuth (PKCE) receipts sync into the Side Gig Ledger, with the same dedupe, tax-tag and cost-basis model as eBay; CSV/report import for platforms with no seller API (Mercari, Poshmark, FB Marketplace); Mercari and Poshmark fee calculators next to eBay/Etsy/FB.
  - Acceptance Criteria: each connector has hosted Netlify parity (or a documented browser-only fallback), unit tests for parsing/dedupe, a Settings/Side Hustle Hub connection state, and docs in `docs/integrations.md`; the `reseller-autopilot` skill and the `hustle-60s` promo are updated to match.
  - Shipped 2026-10-08: Etsy PKCE receipts sync (`app/lib/etsy-connector.js`, `etsy-handlers.js`, `app/routes/etsy.js`, `netlify/functions/etsy.mjs`, `app/lib/etsy-sync.js`), browser-side Mercari/Poshmark/FB CSV import (`app/lib/marketplace-reports.js`, fixtures in `tests/unit/fixtures/marketplaces/`), Mercari/Poshmark calculator tabs, cards in Side Hustle Hub + Settings, docs, skill and promo.
- [ ] **Etsy: exact fees instead of estimates**
  - Priority: P2.
  - Receipts carry no fee data, so synced rows use Etsy's published schedule (`feesEstimated: true`). Reading the shop's payment-account ledger entries (`/shops/{id}/payment-account/ledger-entries`, also `transactions_r`) and matching them to receipts would give real transaction, processing, Etsy Ads and Offsite Ads fees.
  - Acceptance Criteria: synced rows carry actual fees when the ledger entries can be matched, fall back to the estimate otherwise, and the flag says which.
- [ ] **Verify Mercari/Poshmark export headers against real files**
  - Priority: P2.
  - The parsers use assumed column names with aliases (`docs/integrations.md`). Confirm against a current Mercari sales history and Poshmark sales report download, add any missing aliases and replace the fixtures with anonymized real headers.
- [ ] **Etsy live run against a real shop** (self-hosted and lifefire.netlify.app) once an Etsy app keystring is approved; record the result in `docs/integrations.md`.
  - Hosted setup (found in the 2026-10-14 auth audit): `/api/sync/etsy/authorize` on lifefire.netlify.app currently redirects to `#etsy-error=not_configured`. Register an Etsy app at https://www.etsy.com/developers/register, add the callback `https://lifefire.netlify.app/api/sync/etsy/callback`, set `ETSY_CLIENT_ID` (and optionally `ETSY_SHARED_SECRET`) on the Netlify site `lifefire`, redeploy, then run a live connect.

### P1 — GitHub README / promo parity

- [ ] **README feature-parity and product-story refresh**
  - Priority: P1.
  - Add/verify the user-facing story for: Side Gig tax tagging + cost basis, automatic eBay order sync, encrypted Google Drive backup, vehicle valuation, local-first/privacy model, browser demo, MCP/LLM workflow, diversification/rebalancing/harvesting insights, notifications/alerts, and CSV/Plaid ingestion.
  - Remove or qualify claims that depend on rollout-gated work (especially Google Drive).
  - Add a compact architecture/privacy diagram or equivalent visual explanation and a clearer “Try it / Run it / Ask Claude” path.
    - Progress 2026-10-14: the architecture diagram is done (`docs/diagrams/architecture.mmd`, plus `projection-dataflow.mmd`, rendered in CI and embedded in the README). The privacy diagram and the "Try it / Run it / Ask Claude" path are still open.
  - Acceptance Criteria: every prominent README feature is either demonstrably shipped or explicitly labeled planned; no stale environment/setup instructions remain; links to the live demo, docs, security model, and integration setup are easy to find.

- [ ] **Promo ledger audit**
  - Priority: P1.
  - `promo/features.md` currently has several shipped capabilities marked as capture-needed and several important current capabilities absent from the primary promo story.
  - Add capture targets for tax tagging, automatic eBay sync, Google OAuth backup/linking, wallet aggregate value, vehicle valuation, notification/alert UX, and the Side Hustle Hub connector.
  - Reconcile chain count/source-of-truth claims across README, FEATURES, promo, and `config/chains.json`.
  - Acceptance Criteria: promo claims map one-to-one to README/FEATURES capabilities and no promo asset claims behavior that the product does not currently provide.
  - Progress 2026-10-07: `promo/capture-tour.js` now captures tax tagging (seeded ledger), eBay sync, the crypto/ENS form, vehicles, alerts, Drive and every Side Hustle Hub card; `promo/features.md` lists 46 rows with the spots that use each. Remaining: Google OAuth backup/linking and notification UX in a spot (gated/unused), a depleting-seed capture for money run-out, and the chain-count reconcile.

- [ ] **Feature-discovery pass for the GitHub landing page**
  - Priority: P1.
  - Add a short “What makes fire different” section emphasizing local-first storage, encrypted-at-rest option, read-only external integrations, MCP/LLM access, and the breadth of tracked asset types.
  - Surface screenshots/demo links and the production/security posture above the long architecture details.
  - Keep README scannable: move implementation-heavy material below the product story rather than deleting technical documentation.

### Follow-up architecture / tests

- [ ] **Add provider-contract tests for all price/balance integrations**
  - Priority: P1. A common failure mode is a provider returning HTML/plain text while the browser assumes JSON.
  - Acceptance Criteria: shared fetch helper tests assert content-type/body diagnostics; route tests assert JSON error envelopes; provider adapters never leak raw HTML into user-facing errors.
  - eBay connector slice: exchangeCodeForTokens, refreshAccessToken, fetchCompletedOrders wrap `res.json()` with `readJson` that throws a 502 on non-JSON replies (#744).
  - Multichain slice: getJson wraps res.json() in try/catch; unreadable provider replies become a fixed message instead of raw HTML (#743).

- [x] **Add sync-health state to the Side Hustle Hub**
  - Priority: P1. Pair the eBay move with the roadmap's broader connector-health direction: connected/disconnected, last attempt, last success, and actionable failure.
  - Acceptance Criteria: eBay exposes last sync state in the hub; architecture can later extend the same component to Plaid, wallets, and Drive.
  - Done: `syncHealthText` in `app/lib/ebay-status.js` shows last success and last attempt on the eBay hub card; reusable for Plaid, wallets and Drive.

---

### Nightly journeys + review-pass findings — Oct 9, 2026

- [x] **Nightly "AI user" journeys (pilot for the cross-repo loop)**
  - Done 2026-10-09: 7 journeys, 19 baselines, nightly caller on the shared nitsuah/.github harness. nitsuah/.github#19 is merged, the manual `journeys.yml` run completed successfully, `bot/journeys` exists, and the nightly schedule is running.
- [x] **Fix the review-pass findings** (label `bot:review`). Fixing one may change a baseline: regenerate it in Docker in the same PR.
  - Priority: P1: ~~#169 insights equity % counts crypto~~ (fixed in #236), ~~#170 single-stock warning on broad ETFs (wrong advice)~~ (fixed in #230). ~~#178 MCP fire_status_summary disagrees with the dashboard~~ (Done 2026-10-28: both use `FireAggregates.fireStatus`; demo seed metals now carry the mocked payout).
  - Priority: P2: ~~#166 privacy-modal nav links 404~~ (fixed in #229), ~~#167 allocation legend clipped~~ (fixed in #233), ~~#168 expense label/hint collisions~~ (fixed in #427), ~~#171 settings toggles misaligned~~ (fixed in #245), ~~#172 truncated selects~~ (fixed in #477), ~~#173 ledger add-row on phones~~ (fixed in #428).
  - Promo: #174 seed history dropped, #175 `vitalik.eth` in the demo seed. Done 2026-10-09 in the /promo refresh (#176): `capture.js` pre-writes the seed's history, and the demo wallet is now the unregistered `fire-demo-wallet.eth`.
- [x] **/promo refresh (2026-10-09)**
  - Done: spots.json culled (38 of 95 `"visual": "none"`), 13 docs screenshots from the journeys (`npm run capture:screenshots`, `visual-docs.yml`), published spots re-captured with the fixed seed.
- [ ] **Split the long spots into ~21 s feature spots + one hero cut**
  - Priority: P2
  - `tour-85s`, `plan-65s`, `chaos-60s`, `insights-60s`, `hustle-60s`, `connect-55s` and `yours-60s` run 55–85 s (vigil audit `spot-long`). Port vigil's reusable composition first (#274: `promo/spot-config.js`, `T(id)` blocks, `cue()`), so each new spot is just a `spot.json` + `share-copy.txt`.
  - Acceptance: one spot per category, 12–21 s, no shared intro/outro (frame-grid check), a hero cut, spots.json updated, published on Pages.
- [ ] **FEATURES.md over-reports (40% culled)**: confirm trims. The 38 `"visual": "none"` ids in promo/spots.json are implementation details, sub-items or duplicates. Candidates to fold or drop from FEATURES.md: Webhook / Sync Framework (4), Prices internals (3), Architecture (3), `financial-overview` (duplicate of the tab), `smoke-test` (duplicate of MCP Smoke Test).
  - Priority: P3 (needs owner sign-off)
- [ ] **Journey coverage**: 23 of 92 spots.json features are tagged. After /promo culls `"visual": "none"`, add journeys for the user-visible rest (chaos mode, CD ladder, customize layout, CSV import, settings).
  - Priority: P2

- [x] **Weekly check-in as a script**
  - Done 2026-10-30: `scripts/fin-checkin.mjs` does the data pulls deterministically and makes at most one 9router call for prose (templated fallback). The `week-fin-sum` scheduled task can switch to running it; the Task Scheduler example is in the README. Remaining (owner): schedule it and retire the agentic run.

## In Progress

_None — PR #111 (Product/UI + reliability pass) merged 2026-09-19; see
`docs/CHANGELOG.md`'s Unreleased section for the full detail and `docs/FEATURES.md`
for shipped capabilities. Its follow-up items are below._

---

## Todo

### Follow-ups from PR #111 — Sep 2026

- [ ] Stop exposing browser helpers as classic-script globals (`app/lib/fetch-utils.js` `fetchJson`, and the rest of `app/lib/**`)
  - Priority: P3 (maintainability) — deferred from PR #111 review (CodeRabbit, `fetch-utils.js` thread).
  - Context: the SPA loads ~40 plain `<script>` files that share one global scope, so any helper is a cross-file global by design. Fixing just `fetchJson` would mean converting every consumer to `import`; doing it properly means moving the frontend to ES modules with a bundler (or native `type="module"`) as one migration.
  - Acceptance Criteria: decision recorded (native modules vs. bundler), helpers exported/imported explicitly, `no-undef` lint enforced for cross-file references, and the Playwright suite still green.
  - [x] Native-module migration step 2: `ens-lookup.js` imports `fetchJson` directly (#634).

---

### PROD Phase 1 — Real-Time Data Connectors ✅ (open items in ROADMAP.md 2027 Q1)

- [x] Model real eBay fee brackets in `calculateEbayFeesTotal` (`app/lib/side-gig.js`), not just a flat rate + order fee.
  - Priority: P1
  - Done: part 1 (#566) added `EBAY_FEE_RULES` and `calculateEbayFeesByRule` in `app/lib/finance-platforms.js`; part 2 (#569) made `#ebay-category-rate` hold rule ids and `calculateEbayFeesTotal` resolve their tiers (the page loads `finance-platforms.js` as `FireFinancePlatforms`). Acceptance criteria met; the `/ebay/refresh` route test is now added (#745).
  - Context: flagged by CodeRabbit on PR #103 (2026-09-10) — the calculator (pre-existing, not introduced by that PR) applies one percentage across the whole transaction value with the pre-#103-corrected $0.30 order fee. Real eBay fee structure has marginal percentage tiers above each category's sale cap, and several categories' effective rate changes at that cap. The $0.30-vs-$0.40 order-fee threshold was fixed directly (order value ≤$10 vs. >$10); the marginal-bracket-per-category modeling was not — it needs each category's actual cap/tier data (not currently captured anywhere in this codebase) and a real per-category fee-rule schema, not a scalar percentage dropdown.
  - Acceptance Criteria: `ebay-category-rate` stores a fee-rule identifier (not a bare percentage), and `calculateEbayFeesTotal` resolves that rule's tiers/caps rather than multiplying one flat rate across the full transaction value.

---

### PROD Phase 2 — Financial Institution Integration ✅ (see ROADMAP.md 2027 Q2)

Plaid transaction sync implementation detail (cursor handling, category
resolution, partial-failure edge cases) moved to `CHANGELOG.md`. Route-level
coverage for `/plaid/create-link-token`, `/plaid/exchange`, `/plaid/positions`
and `/plaid/accounts` landed in `tests/unit/plaid-contract.test.mjs`
(2026-11-23). Known gap: no automated e2e
test confirms the disabled Fidelity CSV drop-zone is actually inert while
Plaid sync is active (only the underlying status the gate reads is covered).

### Real-Time Price Improvements
- [x] Write tests for `app/lib/prices-provider.js` (Alpha Vantage + Polygon paths)
  - Done 2026-10-09: `tests/unit/prices-provider.test.mjs` (26 tests, all HTTP mocked) covers provider selection, Alpha Vantage and Polygon success paths, 429/HTTP-error/empty/malformed responses, Yahoo fallback, crumb refresh and `fetchYahooChart`.
  - Priority: P2
  - Type: Tech debt

---

### PROD Phase 3 — Security Hardening ✅ (see ROADMAP.md 2027 Q3; remaining item below)

See [security-hardening.md](./security-hardening.md) for full remediation detail.

- [ ] Run full penetration testing checklist from docs/security-hardening.md
  - Reviewed the checklist (see docs/security-hardening.md) and triaged which items
    are checkable from this sandboxed dev environment vs. which need a real deployment:
    - **Checkable here (sandbox/unit-test level):** all of Authentication & Authorization
      except session-cookie forgery edge cases already covered incidentally; all of
      Injection; all of Information Disclosure; all of Denial of Service; MCP-Specific
      "no write tools" (now covered) and "audit log excludes response content" (log
      format is inspectable directly). Rate-limit-window-reset is checkable but needs
      fake timers or a real 60s wait.
    - **Needs a live/running deployment:** the entire Transport section (HTTP→HTTPS
      redirect, `Strict-Transport-Security` header, `Secure` cookie flag) requires an
      actual TLS handshake through the new Caddy container — doable locally via
      `docker compose -f config/docker-compose.yml up -d` + `curl -kv https://localhost`,
      but not a unit test. MCP "makes no external network calls" is only rigorously
      verifiable with the process's network access physically disabled (OS-level
      firewall / no-network container) — mocking `fetch` in a test is a reasonable
      proxy but not proof. OAuth CSRF replay and `tokens.json` encryption-after-callback
      both need a real (or fully mocked) OAuth provider round-trip, which exists only
      partially in the current test suite.
  - Priority: P2
  - Type: Security
  - Not attempted as part of this pass — flagging for a follow-up task.

_Coverage: 84.31% stmts / 77.16% branch / 84.66% funcs / 84.97% lines (715 tests, 2026-10-01). CI runs `npm run test:coverage`, but its thresholds apply only to the 8 files in `coverage.include` (`app/server.js` plus 7 `app/lib` calculation/aggregation modules). Routes, managers, `gdrive-backup.js`, Netlify Functions and the browser app are not measured, so CI does not enforce coverage for them. See `docs/METRICS.md`. _

---

### PROD Phase 4 — Feature Parity (2027 Q4)

- [~] Portfolio rebalancing suggestions — v1 tool on the Insights tab (targets vs. current); suggestion polish pending
- [~] Tax-loss harvesting alert — v1 table on the Insights tab; threshold config/notifications pending
- [ ] Income vs. expense 12-month rolling trend view
  - Priority: P2
  - Type: Feature
- [x] PWA: `manifest.json` + service worker for installable offline mode
  - Priority: P2
  - Type: Feature
  - Done (#81, 2026-08-23): `app/manifest.json` is linked from `index.html` and `app/sw.js` is registered by `lib/service-worker-registration.js`.
- [~] CD maturity and FIRE milestone notification system — in-app alerts bell + browser-notification settings shipped; push/outbound delivery pending
- [ ] Optional multi-user mode (separate encrypted db.json per user, HTTP Basic auth gate)
  - Priority: P3
  - Type: Feature

---

## Done

- [x] Manual step: turn on eBay connect/sync on Netlify. Set `EBAY_CLIENT_ID`, `EBAY_CLIENT_SECRET`, `EBAY_ENVIRONMENT=production`, `EBAY_REDIRECT_URI` (RuName) and `SYNC_MASTER_KEY` in Netlify, and point the RuName's auth-accepted URL at `https://lifefire.netlify.app/api/sync/ebay/callback` (see the Browser-only deploy section of `docs/integrations.md`)
  - Done 2026-09-27: env vars set on Netlify; connect/sync verified working in production.

_Fully condensed into `docs/FEATURES.md` (shipped capabilities), `docs/ROADMAP.md`
(milestones), and `docs/CHANGELOG.md` (change-by-change history) — see those
files rather than a duplicated list here._
