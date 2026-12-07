---
up: "[[repos/vhs]]"
title: "vhs · TASKS"
source: https://github.com/nitsuah/vhs/blob/main/docs/TASKS.md
kind: repo-doc
repo: vhs
---

# Tasks

> 🧭 [vhs](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · **Tasks** · [Changelog](./CHANGELOG.md) · [Metrics](./METRICS.md) <!-- nav -->

Last Updated: 2026-11-26

## In Progress

- [x] **Fill proposals: separate provider and AI candidates, correct source/confidence** ([#231](https://github.com/nitsuah/vhs/issues/231)) — provider fields (`title`, `year`, `label`, `imdb_id`) from OMDb/TMDb as `verified`, AI fields (`format`, `value_low`, `value_high`) from Ollama as `low`. Provider `year` takes precedence over AI `year`. Fixes source misattribution that allowed low-confidence AI values to be bulk-accepted.

## Todo

- [x] **Metadata Fill: find missing cover/spine art from the Fill review** ([#85](https://github.com/nitsuah/vhs/issues/85)) — Fill cards list tapes missing cover/spine art and search licensed Commons candidates on demand; link-only, local photos preserved (`tests_playwright/fill-review.spec.js`)
  - Priority: P2
  - Type: Feature
- [ ] **Retire Netlify leftovers** — delete `netlify.toml` and `netlify/` once the Netlify site is cancelled, and drop the `netlify/functions/server.js` entry from `docs/FEATURES.md` (README already rewritten in #199). Source: #197.
  - Priority: P3
  - Type: Owner + code
- [x] **Confirmed review tapes don't appear in the Collection until it re-renders** ([#79](https://github.com/nitsuah/vhs/issues/79)) — ~~`setActiveTab()` never calls `renderInv()`~~ (fixed in #91); the 19-card check is back in `tests/journeys/review.spec.js`
  - Priority: P1
  - Type: Bug
- [x] **Tape count, value total and clickable stats chips are gone** ([#77](https://github.com/nitsuah/vhs/issues/77)) — `updateCount()` writes to a missing `#count` since #36; `quickFilter` was dropped
  - Priority: P2
  - Type: Bug
- [x] **Phone toolbar wraps the Export button onto its own row** ([#78](https://github.com/nitsuah/vhs/issues/78))
  - Priority: P2
  - Type: Bug
- [ ] **Review `scripts/audit-metadata.js` dry-run output against the real collection before any `--apply`** — PR #55 added the tool (dry-run by default, OMDb comparison, high-confidence-only corrections) but its own test plan left this unchecked: `--apply` was only ever dry-run against local test data because no `OMDB_API_KEY` was configured. Acceptance: a dry run over the ~500-title collection is reviewed by a human, then `--apply` is run (or specific corrections rejected with reasons).
  - Priority: P2
  - Type: Tech debt
- [x] **Finish PR #55's remaining priorities** — closed 2026-11-28: the P6 Easter eggs are on main (genre CSS eggs and title-triggered eggs in `public/js/modules/title-eggs.js`, with a touch equivalent of hover in `public/js/modules/selection.js`). P7 (polish) had no defined scope; file specific items if any come up.
  - Priority: P3 (triage)
  - Type: Tech debt

## Ideas

- [ ] Add "randomizer" that auto picks a title from the collection.
  - [x] Add the deterministic `pickRandomTape()` selection helper; UI wiring and repeat-button behavior remain open.
  - Priority: P3
  - Type: Feature
- [ ] Add "watch" options in the "trailer" view with buttons to where the movie can be watched (this is a major feature to index and search where videos might be streaming or available online free to watch, tubi or youtube, vimeo, dailymotion, etc) PARTIAL: `GET /api/streaming` and link buttons in the trailer and detail views are in (#295, #297); live result quality not yet verified.
  - Priority: P2
  - Type: Feature

### Coverage & Testing

- [ ] **True sold-price valuation (eBay Marketplace Insights)** — the shipped valuation uses the Browse API, which returns **active listings (asking prices), not realized sale prices**; asking prices skew high. The Browse API has no supported sold/completed-item filter (an earlier draft sent `soldItemsOnly:true`, which eBay does not honour). Real sold data needs the Marketplace Insights API, which requires a separate eBay application and approval. Until then the source label is `ebay-browse` / `basis: active-asking` and the UI says "asking". When Insights access lands, add a new source label rather than redefining this one. (Feature work, not a testing gap — miscategorized here historically; see `docs/ROADMAP.md` Future ideas.)
  - Priority: P2
  - Type: Feature

### Tech Debt / Cleanup

- [x] **Delete orphaned `src/modules/routes/jobs.js` and `routes/lookup.js`** (done: both files are gone) — confirmed unused: `server.js` implements `/api/jobs*` and `/api/lookup*` inline and never `require()`s either file (verified 2026-09-02: zero references anywhere in `src/` or `tests/`). Currently excluded from `jest.config.js` `collectCoverageFrom` with a comment rather than deleted, to keep the 2026-09 cleanup PR reviewable. Delete both files in a follow-up, or wire `server.js` to use them instead of the inline duplicates (bigger refactor, same net effect).
  - Priority: P3
  - Type: Tech debt

## P1

- [ ] **GPU performance optimization for AI scanning** — `config/docker-compose.yml` already has a `web-gpu` profile for pointing at a native GPU-accelerated Ollama (DirectML/CUDA) instead of the CPU container. Remaining work (model/prompt tuning, throughput benchmarking under real GPU load) needs actual GPU hardware to measure — carried into **2027 Q1** (see `docs/ROADMAP.md`).
- [ ] **Multi-tape detection** — detect and crop individual tapes from a single batch photo (OpenCV). Real computer-vision work, not tractable as part of a docs/hardening pass — carried into **2027 Q1** (see `docs/ROADMAP.md`).

## P2

- [ ] **Auto-crop tape thumbnails** — per-tape crop from a batch photo (OpenCV/ImageMagick). Real computer-vision work — carried into **2027 Q1** (see `docs/ROADMAP.md`).

## Done

Condensed into `docs/FEATURES.md` (shipped
capabilities), and `docs/CHANGELOG.md` (change-by-change history, including the
later SSE-stream and mobile export-menu fixes from 2026-09-11) — see those
files rather than a duplicated narrative here.
