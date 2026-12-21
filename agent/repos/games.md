---
kind: repo-hub
repo: games
---

# games

> Reviewed: 2026-12-02

## Overview

Browser arcade collection at nitsuah-arcade (Netlify) built with Next.js 16, Three.js, and React Three Fiber. Nine live games — the original seven (Asteroid Space Shooter, FPS Tank Commander, Breakout, Flappy Bird, Pong, Snake, Space Invaders) plus two standalone sandboxed-iframe HTML5 games (Memory Match, Dodge Blocks). 482+ unit tests, Playwright E2E, deployed as a Next.js runtime build on Netlify. Current focus is release-path reliability, runtime cleanup, and CI hardening rather than new games.

## Current Goals / Roadmap Focus

**2025 Q4 – 2026 Q1** ✅ Completed — live multi-game arcade, Docker release path, CI smoke validation, Netlify hosting model, audio init fixes, architecture docs.

**2026 Q2** ✅ Completed — per `docs/ROADMAP.md`/`docs/TASKS.md` (2026-08-28). Performance/asset-loading audit, mobile responsiveness + touch input, accessibility audit, and UX verification pass all shipped.

**2026 Q3 (planned):** fix game-selection UI for keyboard/programmatic navigation; add high-score persistence to Memory Match (currently just a win alert); add mobile touch controls to Dodge Blocks (keyboard-only today); evaluate further game work only once these are closed.

**2026 Q4 (exploratory):** per-game achievement system (localStorage, no backend); federated leaderboard (Netlify Function/Cloudflare Worker, offline fallback); shared touch-control component (new idea, 2026-08-28) — a reusable on-screen d-pad/button component rather than a one-off for Dodge Blocks. Not started.

**2026 Q4 (recent, CI hardening):**
- [x] Nightly journeys for Breakout, Pong, Snake (start-and-play specs against production build, tagged `@feature:<id>`, dedup `bot:journey` issues on failure)
- [x] Nightly live crawl of arcade.nitsuah.io (all 10 routes return 200, no console/page errors, unknown path 404s)
- [x] Shared risk guard workflow adopted (#429)
- [x] CI runs `npm run lint` (catches `no-undef` errors)
- [x] Unit tests for FPS `HealthVignette` overlay, `ShootingHandler`, Lighthouse parse scripts, `prebuild-check.js`, `contrast-check.js`

## Open P0/P1 Tasks

None open outside parked work. One P1 is parked for **[2027-Q1]** (tagged 2026-09-30): make the game selection UI keyboard- and programmatically navigable for accessibility and automated testing. The two former P1 items — performance/asset-optimization audit and mobile responsiveness/touch input — are complete per `docs/TASKS.md` (2026-08-28), along with the P2 accessibility and UX verification passes. Remaining open items are P2/P3 or untagged: fix game-selection keyboard nav, add high-score persistence to Memory Match (P3), add mobile touch controls to Dodge Blocks (P3). The Memory Match/Dodge Blocks E2E tests (P2) closed 2026-10-09.

## Blockers

None. The previously-flagged **[BLOCKED]** global client-side `ReferenceError` preventing games from loading in Docker is confirmed **[RESOLVED]** in `docs/TASKS.md` (2026-08-28). The stale repo-root `TASKS.md`/`ROADMAP.md` duplicates have since been removed (games#254); `docs/TASKS.md`/`docs/ROADMAP.md` are the only copies.

## Recent Changes (Unreleased)

- **Flappy Bird fix** — animation loop was never attached, canvas stayed black; start button now clickable (#438). Asteroid pointer hint and embedded games clear pause button/marquee; README and gameplay screenshots recaptured (#439).
- **Arcade review (2026-11)** — Flappy, Memory Match, Dodge Blocks get full-height game area, How to Play panel, working pause menus; Space Invaders pause can resume again (#438). Memory Match shows win message in page, keeps best score when embedded (#438). Branded 404 page; decorative cabinet controls removed from tab order (#438).
- **Emulated-phone spec** for standalone games (#426). Dodge Blocks on-screen move buttons (#425).
- **Memory Match** — displays and persists best score (fewest moves, then time) in localStorage (#406). Dodge Blocks tap-to-steer on touch screens (#407).
- **Keyboard-focus coverage** for game selection grid (#408).
- **Memory Match best-score helper** (`app/public/games/memory-match/score.js`, `MemoryScore`): loads/saves best result to localStorage, never throws on bad/blocked storage (#405).
- **Nightly journeys** — Breakout, Pong, Snake start-and-play specs run against production build in pinned Playwright image; failures become dedup `bot:journey` issues. No screenshot baselines (canvases not pixel-stable). `promo/spots.json` records feature map for showcase standard (#401).
- **Nightly live crawl** of arcade.nitsuah.io — all 10 routes must return 200 with no console/page errors, unknown path must 404; failures file dedup `bot:journey` issues (#399).
- **Unit tests** for FPS `HealthVignette` overlay (#415), FPS `ShootingHandler` cooldown/rapid-fire/cleanup (#416), Lighthouse parse scripts (#419), `prebuild-check.js` (#418), `contrast-check.js` (#417).
- **Home game tiles** are real `<a href>` links (`ArcadeCard` takes an `href`), so crawlers can find games and users can open in new tab; added `robots.txt` and `sitemap.xml`; removed stray `app/e2e/debug-space-invaders.js` (#394).
- **Snake/Fullscreen fixes** — Snake renders in fullscreen layout like Pong/Breakout; cabinet no longer covers pause button; canvas no longer collapses to 150px (#401). Snake and Breakout pass `paused` to shared game controls so pause menu (Resume, Restart, Home) appears; Breakout render loop survives pause (#401).
- **FPS `HillyFloor` fix** — no longer throws ReferenceError once EXR heightmap loads; lost `PlaneGeometry`/position/color setup restored in exported `buildHillyGeometry` helper with unit tests (#391).
- **Maintenance (2026-11)** — `/app` dependency refresh: next/eslint-config-next 16.4.6, prettier 3.10.1, @testing-library/user-event 14.6.10, @typescript-eslint/parser 8.72.2, baseline-browser-mapping 2.11.37. Added `glob` 14.0.6 override for GHSA-3g3m-2fjr-6pw4; `npm audit` reports only unpatched low-severity `deepmerge` advisory from jest-config.
- **Maintenance (2026-10)** — Dependabot ignores eslint major bumps in `/app` until `eslint-plugin-react` supports eslint 10 (avoids ERESOLVE failures). Added Playwright E2E specs for Memory Match and Dodge Blocks; closed tracked test-coverage task.
- **Showcase (2026-10)** — README gains screenshot gallery (home + eight games); removed byte-identical duplicate screenshot.
- **Maintenance (2026-09)** — Tank Battle logic extracted to tested `lib/tank/tankLogic.js`; coverage restored above 75% threshold; `test:ci` runs `--coverage` so CI enforces it (#341, #342). Coverage counts TypeScript, audio, asteroid UI: 1017 tests / 98.58% statements; CI threshold raised to 85%; 5 edge-case bugs fixed (#343). Removed dead React Three Fiber Breakout implementation (#344). Security patches: `sharp`, `js-yaml` (#335). React/React DOM 19.3.0, `@react-three/fiber` 9.8.0 (#340); Lighthouse CI action 12.6.2 (#329).
- **Planning docs reset** for 2027 (`pmo-ff`): completed roadmap/TASKS items condensed into FEATURES/CHANGELOG, open 2026 Q3/Q4 items carried into 2027 Q1, breadcrumb navigation + README docs index added.
- **Two new games** (Memory Match `/memory-match`, Dodge Blocks `/dodge-blocks`) — standalone HTML5 games via sandboxed iframe, collection 7→9; documented across README, FEATURES, ARCHITECTURE, API.md.
- **Arcade cabinet (`ArcadeLayout`) fixes** — no longer clips neon hood/title or console on tablet/mobile; non-fullscreen pages scroll instead of clipping; fixed mobile `width: 100vw` overflow, mobile breakpoint growing title, missing sub-768px breakpoint on 3x3 grid; two-line titles no longer clipped.
- **Press feedback** (`:active` states) and click sound on cabinet console buttons/joystick; cosmetic wear/scuff overlay.
- **Deduplicated** corrupted, triplicated `.github/dependabot.yml`; corrected npm `directory` to `/app`.
- **Documentation audit** (2026-08-22): corrected game count (9), unit test count (482), coverage (95.41%), dependency versions across all docs.

## Verified Runbook (PMO 2026-09-24)

> Commands verified during the 2026-09-24 PMO audit (`agent/reports/pmo-audit-2026-09-24.md` §7). **obn-review: keep this section when refreshing the summary.**

- `docker build --target test-unit -t games-test . && docker run --rm games-test npm run test:coverage`. Leave out `-it` for non-interactive runs.
- Right now a non-zero exit means the coverage threshold failed, not that a test failed. It's 61.09% against a 75% threshold, because `lib/tank/TankGame.jsx` (837 lines) is at 0%.

<!-- vault-links:start -->
## Vault links

_Generated by `scripts/build-vault-indexes.py`; edits inside this block are overwritten._

- Docs: [[repos/games/README|README]] (every doc hangs off its Docs Index)
- Overview: [[projects/KB/games-overview|KB overview]]
- Latest LOC report: [[reports/eng-loc-games-2026-12-03|2026-12-03]] (older ones chain from it)
- Latest MINI report: [[reports/eng-mini-games-2026-10-02|2026-10-02]] (older ones chain from it)
- Other mirrored docs the README doesn't link (3): [[repos/games/CHANGELOG|CHANGELOG]] · [[repos/games/app/AGENTS|app/AGENTS]] · [[repos/games/docs/TESTING|docs/TESTING]]
<!-- vault-links:end -->
