---
up: "[[repos/fire]]"
title: "fire · fidelity-access-research"
source: https://github.com/nitsuah/fire/blob/main/docs/fidelity-access-research.md
kind: repo-doc
repo: fire
---

# Fidelity Read-Only Data Access — Research & Recommendation

**Date:** 2026-11-30  
**Status:** Research complete — go/no-go decision documented below
> **Scope note:** This document addresses **only acceptance criterion 1 of issue #263** ("Document and verify the supported Fidelity data-access provider"). Criteria 2–8 (server-side read-only enforcement, negative tests for write operations, data import, idempotent syncs, connection status persistence, comprehensive tests, setup documentation) require code changes and are tracked separately. This PR does **not** close #263.
---
## Executive Summary
**No supported, production-ready, read-only API path exists for direct Fidelity integration as of 2026-11-30.**  
Fidelity does not publish a public OAuth 2.0 / REST API for retail account aggregation. The only viable paths are:

| Path | Production ready? | Read-only enforceable server-side? | Notes |
|------|-------------------|-----------------------------------|-------|
| **Plaid aggregation** | ✅ Yes (live in this repo) | ✅ Yes — only `investments` product requested; no transfer/payment endpoints called | Recommended. Used by Fidelity NetBenefits, Rocket Money, Monarch, Copilot. |
| **Fidelity Direct API (RIA beta)** | ❌ No — registered investment advisors only | N/A | Not available to retail apps. |
| **OFX/QFX file download** | ⚠️ Proposed only | Read-only file, but no parser in this app | Potential future fallback; not currently importable here. |
| **CSV export (current)** | ✅ Yes | ✅ Trivially | Already implemented. User-initiated, local parse only. |
| **Screen scraping / reverse-engineered APIs** | ❌ No | ❌ No | Violates ToS; fragile; credentials leave user control. |

**Recommendation:** **Use Plaid** (already integrated) + keep the existing CSV importer as the manual fallback. OFX/QFX is a possible future option only; this app does not parse it. Do not pursue direct Fidelity API — none exists for this use case.

---

## Evidence: Official Fidelity Access Channels

### 1. Fidelity Developer Portal
- **URL:** https://developer.fidelity.com  
- **Status (2026-11-30):** Portal exists but documents **only** APIs for:
  - Institutional/RIA custody & trading (Fidelity Digital Assets, Fidelity Clearing & Custody)
  - Workplace/401(k) plan sponsors (record-keeping, payroll integration)
  - **No retail brokerage account aggregation OAuth/API** listed.
- **Authentication:** OAuth 2.0 client credentials / authorization code — but only for approved partners.
- **Retail access:** Not offered. Public docs explicitly target "RIAs, TAMPs, fintechs building on custody" — not consumer aggregation.
### 2. Fidelity Direct API (Beta)
- **Audience:** SEC-registered investment advisors (RIAs) with Fidelity clearing relationship.
- **Scopes:** Account positions, balances, transactions, *and* trade execution.
- **Availability:** Private beta; application required; not open to self-hosted personal tools.
- **Source:** Fidelity Institutional communications (2024-2025); no public sign-up.
### 3. OFX / Direct Connect (Quicken / Microsoft Money legacy)
- **Support:** Fidelity supports OFX/QFX download via website (Accounts → Statements → Download → OFX).
- **Protocol:** OFX 2.1.1 over HTTPS; some institutions still run Direct Connect (OFX over custom port) but Fidelity retired Direct Connect ~2021.
- **Read-only:** Yes — download is one-way; no transaction initiation possible.
- **Automation:** Requires user to log in, download file, upload to app. No unattended sync.
### 4. Fidelity API for Workplace (NetBenefits)
- **Scope:** 401(k)/HSA/ESPP via employer plan.
- **Auth:** Employer-granted API keys; not usable for personal brokerage accounts.
- **Irrelevant** to retail FIRE tracker.

---

## Evidence: Established Aggregation Providers

### Plaid (used in this repo)
- **Institution coverage:** Fidelity listed in Plaid Institution Search (2026-11-30) — supports `auth`, `balance`, `investments`, `transactions`.
- **Auth:** OAuth via Plaid Link (user credentials never touch our server).
- **Products requested by this repo:** `['investments']` only — **read-only by construction**.
- **Endpoints called (pinned in `tests/unit/plaid-read-only-boundary.test.mjs`):**
  - `/link/token/create`
  - `/item/public_token/exchange`
  - `/item/get`
  - `/accounts/balance/get`
  - `/investments/holdings/get`
  - `/transactions/sync` (optional, for categorization)
- **No transfer/payment/processor/signal endpoints** — trade/transfer **excluded server-side**.
- **Production status:** Live on hosted deploy (`netlify/functions/plaid.mjs`), sandbox-ready self-hosted.
- **Terms:** Sandbox does not prove production access. Pay-as-you-go must request Fidelity in Plaid Dashboard → OAuth institutions; Growth/Custom access follows about four weeks after production approval.
### Yodlee / Envestnet | Yodlee
- Covers Fidelity; similar OAuth flow; enterprise pricing; not free tier.

### MX (MoneyDesktop)
- Covers Fidelity; B2B only.
### Akoya (Fidelity-backed)
- **Status:** Fidelity is an investor/partner; Akoya provides API network for permissioned data sharing.
- **Access:** Requires becoming an Akoya data recipient (contract, compliance review).
- **Not viable** for self-hosted personal tool.

---

## Permission Scopes & Read-Only Enforcement

| Provider | Scopes requested | Trade/transfer possible? | Server-side exclusion |
|----------|------------------|--------------------------|----------------------|
| Plaid (this repo) | `investments` (positions, balances); optionally `transactions` | **No** — Plaid `investments` product is read-only; no `transfer` or `payment_initiation` products enabled | ✅ Code only calls 6 pinned endpoints; `products: ['investments']` hardcoded |
| Fidelity Direct (RIA) | Positions, balances, transactions, **orders/execution** | **Yes** — trading scopes exist | ❌ Would need explicit scope restriction; not available anyway |
| OFX/QFX | Statement download only | **No** — protocol is pull-only | ✅ Trivial |
| CSV export | User file upload | **No** | ✅ Trivial |
---
## Terms / Constraints / Residual Risks
| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Plaid–Fidelity agreement changes / coverage drops | Low (major partnership) | CSV fallback already implemented |
| Plaid pricing increases | Medium | Free sandbox for dev; monitor per-item cost |
| User revokes Plaid link | Normal | Current code handles `ITEM_LOGIN_REQUIRED`; revocation cleanup outcome is unverified |
| Fidelity blocks aggregator (screen-scrape fallback) | N/A — we don't scrape | N/A |
| Credential phishing via fake Plaid Link | Low | Plaid Link runs in iframe on `cdn.plaid.com`; we never see credentials |
---
## Safe CSV Fallback (Already Implemented)
- **CSV import:** `app/lib/csv-import.js` parses Fidelity `Positions.csv` export (Symbol, Quantity, Last Price, Current Value, Account Name). Multi-account aggregation supported. Runs entirely in browser — no credentials leave client.
- **OFX/QFX parsing:** Not implemented; treat as a proposed future enhancement, not an available fallback.
- **User flow:** Settings → Import CSV → file picker → local parse → preview → confirm → merges into `importedPositions`. CSV import is disabled while Plaid sync is active; disable Plaid sync in Settings to use CSV import.
---
## Go / No-Go Decision
### ✅ GO: Plaid aggregation (primary)
- Production-ready, read-only enforceable, live in repo.
- Covers Fidelity + 12,000+ other institutions.
- User credentials never touch our infrastructure.

### ✅ GO: CSV manual import (fallback)
- Zero dependency, zero risk, already works.
- OFX support requires a separately tested parser and explicit product decision; it is not part of the current fallback.

### ❌ NO-GO: Direct Fidelity API
- Does not exist for retail aggregation.
- RIA beta is not accessible and includes trading scopes we must not use.

### ❌ NO-GO: Screen scraping / reverse-engineered private APIs
- Violates Fidelity ToS; fragile; credentials leave user control; legal risk.
---
## Recommendation for This Project
1. **Keep Plaid as primary Fidelity sync** — already implemented, tested, deployed.
2. **Keep CSV as the manual fallback**; consider OFX only after verifying export compatibility and adding a tested parser.
3. **Document clearly** in UI: "Fidelity sync via Plaid (read-only). CSV import is disabled while Plaid sync is active; disable Plaid sync in Settings to import CSV."
4. **Do not pursue** direct Fidelity API — monitor Fidelity Developer Portal annually for public retail OAuth.

---

## Sources & Dates

| Source | Date accessed | Key finding |
|--------|---------------|-------------|
| https://developer.fidelity.com | 2026-11-30 | No retail brokerage aggregation API published |
| Plaid Institution Search (https://plaid.com/docs/institutions/) | 2026-11-30 | Fidelity supports `investments`, `balance`, `transactions` |
| Fidelity Institutional "Direct API" communications | 2024-2025 | RIA-only beta; includes trading |
| Fidelity.com → Accounts → Statements → Download | 2026-11-30 | OFX/QFX export available |
| This repo: `docs/integrations.md` (Plaid section) | 2026-10-08 | Read-only boundary pinned in tests |
| This repo: `tests/unit/plaid-read-only-boundary.test.mjs` | 2026-10-08 | Six endpoints; no transfer/payment |