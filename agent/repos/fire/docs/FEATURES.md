---
up: "[[repos/fire]]"
title: "fire · FEATURES"
source: https://github.com/nitsuah/fire/blob/main/docs/FEATURES.md
kind: repo-doc
repo: fire
---

# Features

> 🧭 [fire](../README.md) · **Features** · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · [Changelog](./CHANGELOG.md) · [Metrics](./METRICS.md) <!-- nav -->

`nitsuah/fire` is a lightweight FIRE (Financial Independence, Retire Early) tracker and API server built with Node/Express and vanilla JavaScript, designed for local self-hosted use with full LLM integration via MCP.

## Core Infrastructure

- **Express Server** — Node/Alpine container on port 3001 (configurable via `PORT`); serves the SPA and REST API from the same process.
- **db.json Persistence** — All state stored server-side in `data/db.json` with atomic writes (write-to-tmp then rename) and full export/restore via the dashboard.
- **Optional Encryption** — `SYNC_MASTER_KEY` enables AES-256-GCM encryption of `db.json` at rest; key validated lazily so the server starts without it.
- **API Key Middleware** — `FIRE_API_KEY` is required by default (`FIRE_AUTH_DISABLED=true` opts out) and gates all `/api/*` routes behind an `X-Api-Key` header check.
- **HTTPS & Headers** — Caddy reverse proxy for `https://localhost`, loopback-only app port, CSP/X-Frame-Options/Referrer-Policy headers, SRI-pinned CDN scripts, rate limiting (300/min, 30/min on sync).
- **JSON API Errors** — unmatched `/api/*` returns JSON 404s; browser `fetchJson` reports non-JSON responses clearly.
- **Session Security** — `express-session` with `httpOnly` + `sameSite: lax` cookie flags; startup warns if `SESSION_SECRET` is unset.

## MCP Server

- **20 Read-Only Tools** — `fire_status_summary`, `get_net_worth`, `get_net_worth_trend`, `get_accounts`, `get_portfolio`, `get_transactions`, `get_recurring_charges`, `get_cds`, `get_upcoming_events`, `get_expenses`, `get_insurances`, `get_projection_settings`, `get_side_gig_income`, `get_side_gig_tax_summary`, `get_wallets`, `get_concentration_risk`, `get_diversification_score`, `get_swr_sensitivity`, `simulate_rebalance`, `get_emergency_runway`. No stubs: tools with nothing behind them were removed. A test asserts no write tools exist.
  - **`simulate_rebalance` chaos sweep:** `chaos: true` enumerates single-leg moves (sell a liquid class or one of your top positions, buy a different class) at several sizes, values each under bear/base/bull 1-year returns minus an estimated flat capital-gains tax (per-class or per-symbol return overrides via `options.returns`), and ranks by `rankBy` (`baseDelta`, `bearDelta`, `bullDelta`, `scoreChange`, `taxCost`, `largestPositionPct`). Default returns are placeholders; holding period, state tax, loss netting and CD penalties are not modeled. Distinct from the life-event Chaos projection. Code: `app/lib/rebalance-sweep.js`.
- **Data Freshness** — `fire_status_summary`, `get_net_worth` and `get_portfolio` return `dataFreshness`: oldest/newest price timestamp, `daysStale` (stale after 3 days), last CSV import, `lastSavedAt`/`daysSinceSave` (when the data was last edited, `null` for state saved before this field existed), positions with no price source and vehicle valuation age. Each net-worth snapshot records `pricesAsOf`/`stale`, and `get_net_worth_trend` counts `stalePoints`.
- **Claude Code Integration** — `.mcp.json` at repo root auto-connects the server when Claude Code starts in this directory.
- **Smoke Test** — `scripts/test-mcp.mjs` runs the full MCP handshake and validates all 20 registered read-only tools in `EXPECTED_TOOLS`.
- **fire-coach Claude Skill** — `skills/fire-coach/` (SKILL.md + a FIRE financial playbook + an app guide) makes Claude a FIRE coach: it maps questions to the MCP tools, applies the playbook (4% rule, savings rate, order of operations, taxes, sequence risk, income-gap plan) and points to the exact tab/card/button. Install steps in `skills/README.md`.
- **reseller-autopilot Claude Skill** — `skills/reseller-autopilot/` prices items from sold comps, compares the net after fees on eBay, Etsy, Mercari, Poshmark and FB Marketplace, drafts platform-specific listings for the user to post, runs a weekly low-touch selling routine, and checks side-gig taxes via MCP.
- **passive-income-lab Claude Skill** — `skills/passive-income-lab/` sizes eight low-touch income streams against the user's runway and FIRE number (realistic ranges, red flags), shows how far each moves the FIRE date, and writes a 30-day launch plan.

## Net Worth Tracking

- **Net-Worth History** — One snapshot per calendar day (today's updated in place) feeding the history chart and MCP `get_net_worth_trend`. Self-hosted, the Express hourly timer records it; on the hosted deploy — where no server timer runs — the browser records the same point on load and after each save. Snapshots carry `pricesAsOf`/`stale` when the server records them.
- **Unified Add Form** — Import CSV (default), Account/Asset, CD, Real Estate and Vehicle in one card.
- **Custom Accounts** — Manual entry with value, APY, and account type (Cash, Savings, Crypto, Precious Metal, Brokerage, HSA, Real Estate, Other); full CRUD via REST API with server-side validation. HSA accounts count toward equities in the dashboard, allocation chart and MCP net worth, and `get_accounts` reports an `hsaTotal` plus an optional `type` filter.
- **Precious Metals** — Gold/Silver by troy oz valued at live spot (metals.dev or free Yahoo futures fallback) with a Refresh button.
- **Crypto Accounts** — ENS name, 0x address or ticker accepted in either Name or Identifier. ⟳ Refresh on an ENS/0x account totals native coins and priced tokens (spam filtered) across Ethereum, Base, Optimism, Arbitrum and Polygon, plus native BNB and AVAX balances on BNB Chain and Avalanche (native only, no tokens), keyless, on both the self-hosted and hosted deploys. A per-chain breakdown appears under the row, and a ⚠ when a chain couldn't be read. Ticker accounts are valued as quantity × live price. The wallet tracker (multi-chain balances) appears under the form for Type = Cryptocurrency.
  - **Native balance only (no priced tokens):** Bitcoin, Solana, Tron, Litecoin, Dogecoin, Bitcoin Cash — native coin balance only; USD value requires an optional price provider key.
  - **Priced tokens supported:** Ethereum, Polygon, Arbitrum, Optimism, Base, BSC, Avalanche, Fantom — ERC-20/BEP-20/ARC-20 tokens priced through `prices-provider.js` (Yahoo Finance by default, Polygon.io when `POLYGON_API_KEY` is set). The per-chain explorer APIs (Etherscan, BscScan, Polygonscan, Arbiscan, Basescan, Routescan) are **not** Phase 1 — see `integrations.md`.
- **CoinTracker Wallets (optional)** — Connect CoinTracker in Settings (OAuth, read-only) to review wallet and exchange-account balance/holding suggestions. Nothing is added or adopted until you click **Add** for a wallet; Dismiss persists, and Exclude/Include hides or restores a previously confirmed wallet. A confirmed wallet can adopt a matching manual Crypto row, which is restored on disconnect; unconfirmed suggestions never replace manual rows. Partial/failed syncs preserve unrelated manual and direct-chain data. CoinTracker reads balances and holdings only—not transactions, cost basis, P&L, tax lots, private keys or signing.
- **Fidelity CSV Import** — Parses Fidelity brokerage position exports; aggregates symbols, quantities, and cash; deduplicates settled cash from P&L.
- **Chase / Capital One CSV Import** — Parses credit card statement debits and auto-categorizes spending into monthly cash flow.
- **Spending Upload** — Expenses-tab CSV upload with auto-categorization, editable merchant-keyword mapping, and per-transaction delete.
- **Plaid Transaction Sync** — Bank/card transactions auto-categorized into Expenses; manual CSV import is disabled while active.
- **Real Estate Tracker** — Manual entry with property name, value, equity, mortgage, and notes; collision-resistant IDs.
- **Vehicle Tracker** — Make/model/year, current value, loan balance, and depreciation estimate; fleet summary view; negative equity preserved in net worth calculation.

## Investments Dashboard

- **P&L Table** — Red/green color scale, sortable faceted columns with inline totals, pie-chart filter that greys non-selected slices.
- **Risk Concentration Badges** — ⚡ for positions ≥15% of portfolio, ⚠ for ≥20%; market return comparison badges per position.
- **Diversification Suggestion Block** — Allocation-aware tips surfaced inline with the investments view.
- **Collapse-All Toggle** — Collapses investment rows; cost basis included in facet totals.
- **Phone-Width Positions** — Symbol, value and PnL only; a + column expands description, quantity, last price and cost basis.
- **Asset Allocation Drill-Down** — Click a slice (or use the category buttons) to see the accounts, positions, CDs or vehicles behind it; breadcrumb/back navigation. Imported bond funds (known tickers, or "bond" in the description) have their own slice, matching the rebalancing tool; MCP asset-class totals still count them with equities.
- **Allocation Filter Reset** — Filter clears automatically when portfolio total is zero.

## Retirement Projections

- **Projection Engine** — Accumulation phase (adds savings) and decumulation phase (withdraws `annualExpenses`) split at retirement age; `realReturn = nominalReturn − inflation`. Drawdown is cash-first: cash is spent before invested assets, which compound at the non-cash return.
- **Growth Presets** — Conservative, Standard, Aggressive and Early Retiree (retires at 50, 3.25% SWR) set return, inflation and SWR in one click; the SWR selector matches numerically and adds a Custom option for unlisted rates.
- **Growth + Milestone Panel** — Growth Scenario and Milestone Focus sections in one card; milestone presets are buttons and follow the growth preset.
- **SWR Curves** — 3%, 3.5%, 4% withdrawal rate projections with retirement age predictions and milestone forecasts.
- **Bull/Bear Scenario Bands** — Clickable ±2% offset buttons update growth paths in real time; depletion age tracked for base/bull/bear scenarios.
- **Time-Period Filters** — 1M / 1Y / 5Y / 10Y / 15Y+ range buttons on dashboard charts.
- **Chart Line Toggles** — Toggle NW, 75%/100%/125% FIRE goals, Coast FIRE, and US Median benchmark independently.
- **CD Maturity Markers** — Overlaid on the retirement growth chart to show liquidity events.
- **Multi-Scenario FIRE Comparison** — Side-by-side comparison of FIRE dates across varying salary bumps, market downturns, and inflation spikes.
- **🌪️ Chaos Mode** — A toggle next to Bear/Bull (Projections) and on the Dashboard growth chart that rolls seeded, realistic life events onto the net worth path. There are 37 events in 8 categories (health, pets, family, career, housing, auto, windfalls, legal/money). Each has a life-average yearly probability, an age window, a lifetime cap, a repeat gap and 2–3 predefined outcomes (e.g. gallbladder surgery $2.5k / $6k / $14k).
  - **Sequences:** follow-up chains such as parent care → funeral → inheritance or inherited house, wedding → child → daycare ends, and job loss → new job. Same-year follow-ups are handled too.
  - **Good events:** an inherited house (sell, move in, or rent it out), refinance, car loan paid off, roommate/house hack, settlement payout and family gift, alongside bonuses, RSUs, a side hustle and windfalls.
  - **Accounting, in today's dollars:**
    - Lump sums land in their year and compound with the portfolio. Recurring flows change savings, or retirement withdrawals, for their duration.
    - Costs that outrun inflation escalate on top of it: rent +1%/yr, child costs +1%, elder care +3%, insurance after a claim +2%, and medical and vet bills +2%/yr the later they happen. Descriptions quote the inflation setting.
    - Wages are flat in real terms, so a promotion is a signing bump or 5–6 years of extra savings.
    - Job loss costs lost savings plus real spending. Paycheck events are skipped when gross income is under $5k.
  - **🛡️ Mitigations** (Insights): pet insurance, low-OOP plan/HSA, disability, dental, umbrella, water-backup, gap, credit freeze, safe-harbor withholding and an emergency fund. Ticked ones shrink the covered hits and charge their premiums every year, and each card shows saves vs. costs for the current simulated life. Household answers hide inapplicable choices (no pets hides pet insurance; renting hides the water-backup rider) and remove them from saved picks.
  - **UI:** ▲/▼ markers colored by category, a dashed "without chaos" line, tooltip details including "after …" causes, an event-chip timeline that follows the 1Y–All window (≥1 event in year one, ≥3 per 5 years), 🌪️ chaos-aware Milestone Predictions and 🎲 reroll.
  - Seed, toggle and mitigations persist per browser (`app/lib/chaos-events.js`, unit-tested, plus a browser test that no-event chaos equals the base projection).
- **Money Run-Out Detection** — Tracks depletion age year-by-year for base, bull, and bear scenarios when portfolio reaches zero; portfolios that survive the full projection span are flagged accordingly.

## CD & Fixed Income

- **CD Tracker** — Full CRUD with principal, rate, start date, maturity date (strict `YYYY-MM-DD` validation with UTC round-trip); annual yield badge on dashboard.
- **CD Ladder Visualizer** — Timeline view of upcoming maturities with aggregate yield overlays.
- **Next Maturity** — MCP and dashboard surface the nearest upcoming maturity; `NaN` durations excluded from sort.

## Side Hustle Tracker

- **Income Logs** — Manual entries for Etsy, FB Marketplace, Craigslist, eBay, and custom platforms; category-tagged.
- **eBay Sales-Report Upload** — Seller Hub listings report → ledger rows (revenue = item sales + buyer shipping; expenses = selling costs + shipping labels); re-uploads skipped, later cumulative reports supersede older ranges.
- **eBay Order Sync & Compliance** — OAuth order sync plus the Marketplace Account Deletion endpoint (challenge handshake, token purge).
- **Etsy Order Sync** — Open API v3 OAuth 2.0 with PKCE (`transactions_r shops_r`). Paid shop receipts become ledger rows keyed `etsy-<receipt_id>` (category Etsy; revenue excludes remitted sales tax and partial refunds; fees estimated from Etsy's schedule and flagged; tax tag left to the user). Tokens are encrypted in the token store self-hosted, or sealed in the browser on the hosted deploy (`netlify/functions/etsy.mjs`). Connection cards in the Side Hustle Hub and Settings show state, last sync, Sync Now, Disconnect and a toggle; a revoked grant removes only the API-synced rows.
- **Mercari / Poshmark / FB Marketplace CSV import** — The ledger's sales-report upload also reads Mercari sales history and Poshmark sales report exports and a fill-in FB Marketplace template (`app/templates/fb-marketplace-sales.csv`). Header sniffing with column aliases, canceled/returned rows skipped, dedupe by order id (or a stable content hash), unit-tested with fixture files.
- **Side Hustle Accelerators** — Seven rotating ideas with video/guide links; dismissible with a positive empty state.
- **Fee Calculator** — eBay, Etsy, FB Marketplace, Mercari (10% of item + buyer shipping, opt-in 2.9% + $0.50 processing) and Poshmark ($2.95 under $15, 20% at $15+) tabs compute fees, net and ROI per sale, and log the sale with its item cost.
- **Webhook Deduplication** — Incoming side-gig ledger entries deduplicated by stable upstream ID or content fingerprint.

## Prices

- **Yahoo Finance Integration** — Live portfolio valuation via crumb-based auth with stale-data fallback; `AbortSignal.timeout(10 s)` on all fetch calls.
- **Server-Side Re-Price** — The server re-prices imported positions and gold/silver accounts hourly, before each net-worth snapshot, so prices stay current with no dashboard tab open (`app/lib/server-reprice.js`). CUSIP-only holdings such as 401k collective trusts have no quote source and update only on CSV import.
- **Crumb Validation** — Rejects empty, HTML, or oversized responses before caching.
- **Price Cache** — Per-symbol freshness tracking; stale entries refetched on next request.

## Webhook / Sync Framework

- **JSONata Mapping Templates** — CRUD for data-transformation templates; expressions validated at creation time; evaluation times out after 5 s with timer cleanup.
- **HMAC Verification** — Webhook payloads verified against raw request bytes (`req.rawBody`); no JSON re-serialization fallback.
- **Payload Type Guards** — Expenses and side-gig ledger entries validated before merging into state.
- **OAuth Stub** — `/api/sync/init` + `/api/sync/callback` scaffold; CSRF state consumed immediately after verification.

## Privacy

- **Netlify Google Drive backup** — `netlify/functions/gdrive-backup.mjs` serves `/api/backup/drive` and `/api/backup/drive/*` on the hosted deploy. The OAuth tokens are sealed with `SYNC_MASTER_KEY` and held by the browser; the browser's state is encrypted with AES-256-GCM before upload, and restore hands back the decrypted state. Unit-tested against a mocked Drive, including the round trip and wrong-key/corrupted backups. A backup reports success only after the uploaded file is read back, decrypted and matched (#215). Live round trip verified on the hosted deploy (2026-10-14) and self-hosted (2026-10-15).
- **Privacy Modal** — GDPR-style consent gate backed by `docs/privacy-policy.md`; acceptance persisted to localStorage with policy-version key.
- **XSS Hardening** — Shared `html-utils.js` `escHtml()` applied across all table renderers; `data-*` attribute pattern used for event delegation to avoid onclick injection.

## Dashboard & UX

- **Glassmorphic Dark Theme** — High-end HTML5 layout with CSS glassmorphism and HSL color tokens.
- **Edit links** — Salary and expense rows on Financial Overview jump to the matching input on Expenses.
- **Dashboard Summary** — Current net worth and a one-line description; figures still at their shipped defaults are marked "Example" until changed or confirmed.
- **Header Summary Bar** — Annual Income and Spend Rate metrics (net worth in the narrow-width breakdown); at narrow widths a single minimalist bar (FIRE progress split by net-worth allocation, hover/tap for breakdown, income and spend), moved into the sidebar in portrait; alerts bell pinned right.
- **Responsive Navigation** — Collapsible sidebar on desktop; hamburger drawer on phones.
- **Wide-Screen Layouts** — Dashboard top row (Growth Path, Allocation, Cash & Fixed Income) and Financial Overview cash-flow row at ≥1400px; Retirement Growth Path expander.
- **Financial Overview** — Net Monthly Cash Flow with collapsible Income Sources / Monthly Expenses; full-width holdings, properties and vehicles.
- **Insights Tab** — Portfolio Insights tiles, Tax-Loss Harvesting alerts, Portfolio Rebalancing tool.
- **Financial Overview Tab** — Unified Accounts + CDs & Fixed Income tab with Monthly Cash Flow section (income vs. expenses, savings rate, annual surplus/deficit).
- **Mobile-Responsive Layout** — Adaptive layout for tablet and phone viewports.
- **Metric Tooltips** — Inline explanation indicators for SWR, FIRE number, Coast FIRE, etc.
- **Settings Page** — Projection defaults, notifications, eBay/Plaid/CoinTracker/Etsy (Marketplace Connections) connectors and sync toggles, privacy/terms, data management, Google Drive backup and danger zone, with colour-coded groups.
- **Customizable Layout (sections)** — Every tab is a board of sections. Each section picks a column layout (1, 2, 2 wide-left, 2 wide-right, 3, 3 wide-center, 4), and its cells stack cards. Empty cells collapse outside Customize mode, so a card alone in a section spans the full width; the old fixed per-tab grids are gone. Sections drop to 2 columns on narrow boards and to 1 on phones, using container queries.
  - **✎ Customize** is a builder canvas: dotted grid, outlined sections with a layout picker and ↑/↓/🗑, a highlighted target cell, a pulsing drop placeholder, a floating drag chip (mouse and touch), and "＋ New section" drop gaps. Cards also move with ↑/↓.
  - Click a title to collapse a card. Dashboard ＋ Add widget pins cards from other tabs (keyboard-trapped picker that restores focus), ✕ removes cards, ↺ Reset restores a tab.
  - Persisted per browser (`fire_layout_v2`, migrating v1) in `app/lib/layout-manager.js`. CSP-safe: no inline handlers or style attributes.
- **Milestone Preset Selector** — 5 financial profiles (Conservative, Standard, Aggressive, Barista FIRE, Coast FIRE) with dynamic targets based on user's income/net worth.
- **Quick Start Hub** — Appears on the Dashboard only after the privacy notice is accepted; six steps (privacy, accounts, retirement assumptions, provider, backup, explore), the first three required and the last three optional; each step opens its tab (or the Privacy & Terms control), then scrolls to, focuses and outlines the control it means; done steps read "✓ Completed"; progress updates as data is saved and when the dashboard is opened, and is never stored; any asset type counts as accounts; a downloaded JSON copy or an authorized Drive connection counts as a backup; a provider counts only when its status endpoint reports `connected: true` (hosted deploys that keep credentials in the browser may under-report); "profile" means at least one projection assumption differs from its default, or the example figures were confirmed; "explore" means Chaos mode was turned on at least once; dismissal is the only thing stored, in `localStorage` key `fire_quick_start_dismissed` (`'1'`), and a "Quick Start" button reopens the card.
- **PWA Packaging** — Offline access and lightweight installable app.

## Integrations (UI Ready)

- **eBay OAuth Status** — Connection status check with authorize/sync endpoints in Settings page.
- **Plaid Link Integration** — Plaid Link SDK embedded for bank/Fidelity aggregation; create-link-token and exchange endpoints.
- **Vehicle Value Estimates** — Estimate overlay with depreciation model and market data sources; accept/save to vehicle record.
- **Stripe Connection Card** — Self-hosted only; status (not configured / not connected / connected / partial / failed with error code), last-sync display, recovery hints, and confirm-guarded disconnect that deletes the encrypted restricted key (synced side-gig transactions stay).
- **Netlify Plaid backend** — Plaid Link, account/position sync, and transaction sync are served on the hosted deploy by `netlify/functions/plaid.mjs` via the `/api/sync/plaid/*` rewrites (PR #146), with unit coverage and a `netlify.toml` routing test. Express and the function share one Plaid service (`app/lib/plaid-service.js`), covered by provider-contract tests on both adapters and a browser smoke test of the Plaid card. A live run on the hosted deploy needs the Plaid env vars set in Netlify.

## Diversification Intelligence

- **Diversification Tip Tiles** — Data-driven dismissible cards with severity (info/warning), context-aware messages, and curated educational links.
- **LocalStorage Persistence** — Dismissed tips remembered across sessions; restore-all button when tips are dismissed.
- **Smart Triggers** — High cash (>30%), equity concentration (>70%), low equity (<30% with NW >$50k), heavy fixed income (>40% CDs), missing real estate (>$100k NW), single-stock concentration (>20%), no international exposure, emergency fund <6 months, savings rate <15%, CD maturing within 60 days, SWR >4.5%, crypto >10% of net worth.

## Architecture

- **Modular SPA** — `app/lib/` split into `charts/`, `tables/`, and `managers/` sub-directories; shared utilities in `app/lib/` root.
- **Dual Projection Copies** — `app/lib/projections.js` (browser, Chart.js) and `app/lib/finance-calcs.js` (server, MCP + API) kept in sync.
- **Input Validation** — Route-level validation for account names (non-empty string), CD maturity dates (YYYY-MM-DD + UTC round-trip), numeric fields (strict parse), and nested state objects (plain-object guard).

## Testing

- **Vitest Suite** — 715 unit and integration tests; coverage tracked via `@vitest/coverage-v8`.
- **Playwright UI Suite** — 69 real-browser regression tests (layout, navigation, drill-down, imports, presets, fee calculator tabs, responsive behaviour) run in a pinned Docker image.
- **Nightly Journeys** — 7 Playwright "AI user" journeys in `tests/journeys` (first visit, holdings, projections, side hustle, budget, insights, phone) run nightly in Docker against the demo seed, with a visual baseline per step. Failures become deduplicated `bot:journey` issues with screenshots, with no AI involved; an issue closes itself after 3 green nights. Open bot issues: [BUGS.md](https://github.com/nitsuah/fire/blob/bot/journeys/BUGS.md).
- **MCP Smoke Test** — `scripts/test-mcp.mjs` exercises the 20 tools in `EXPECTED_TOOLS` end-to-end via the SDK client.

## Planned

- **Tax Drag Estimation Engine** — Custom federal/state bracket support with capital gains configuration.
- **Netlify Functions + Blobs Backend** — Cloud data backend so MCP can read from deployed instance.
