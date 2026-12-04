---
kind: repo-hub
repo: farm-3j
---

# farm-3j

> Reviewed: 2026-11-30

## Overview

"PG Farms" (site rebranded from "Farm 3J RTS Prototype") — an interactive farm website (v0.dev / Vercel) built with Next.js 16, TypeScript, Tailwind CSS v4, and pnpm 9. Centerpiece is a full-featured isometric Farm RTS game (`/rtsfarm/play`, SVG-rendered, Warcraft II/AoE II-inspired) with workers, combat units, buildings, enemy waves, a hero unit, fog of war, and tech upgrades; also has an animated homepage and a legacy Farm Tycoon simulation (`/farm`, on hold). Cloud saves/high scores are backed by Neon Postgres with localStorage fallback. 440 Vitest tests across `lib/`, `components/`, and RTS domain hooks.

## Current Goals / Roadmap Focus

**2026 Q1** ✅ Completed — core Next.js architecture, Farm Tycoon Phase 1 MVP, Phase 2a–2f isometric grid.

**2026 Q2–Q3: Farm RTS MVP** ✅ Feature-complete — 25×25 map, 10+ enemy unit types, full economy/combat/building loop, fog of war, day/night cycle, hero unit, 20+ buildings, unit veterancy, tech research, save/load, procedural audio, high-score leaderboard. Modularization Phases 1, 2a, and 2b all complete (`RTSUI`, `useGameLoop`, and `RTSMap`'s SVG render tree all decomposed into focused modules/hooks).

**2026 Q3: Farm RTS — Round 2** (active)
- Technical health: [x] blacksmith upgrade costs extracted to shared constants; [ ] continued SVG component extraction (worker/enemy/building shapes); [ ] render-loop profiling at 30+ units; [ ] unit tests for `tileDist`/`tileToSvg`/A* pathfinding
- Gameplay: [x] cloud save slots (Neon-backed, 3 slots); [ ] named unit formations; [ ] enemy hero (Warlord); [ ] dropped hero items; [ ] achievement/challenge system; [ ] campaign mode Phase 1
- Content & polish: [ ] ambient audio loop; [ ] more voice lines/audio cues; [ ] minimap shows dropped items/loot crates; [ ] farmers always render in front of barn and stay selectable

**2026 Q4 (planned): Product and Content Surface**
- Product gallery/catalog, blog/news path, ecommerce phase 1, subscription evaluation, accessibility/SEO hardening — none started

**Legacy Tycoon Tasks (on hold):** animal needs loop, feeding mechanics, fence placement/terrain editing, save/load, full Docker gameplay validation

## Open P0/P1 Tasks

- [ ] **P1 (new 2026-09-30)** Save-slot picker UI on the New Game screen (the 3 cloud-backed slots already shipped). Also re-tagged P1 and now done: farmers always render in front of the barn and stay selectable.

Previously (2026-09-25): none open. The old P0 "Complete all Farm RTS MVP milestones" is gone from `docs/TASKS.md` after the 2027 Q1 planning reset. Its unfinished sub-todos now sit, untagged, under "Farm RTS — Round 2 (2027 Q1)": for example "Add buttons to train animal units from Barn", core-helper unit tests (`tileDist`, `tileToSvg`, A* pathfinding) and campaign mode Phase 1.

## Blockers

None documented. Coverage % is currently untrustworthy rather than blocking: METRICS.md notes the 2026-09-02 Docker/bind-mount coverage run produced an empty `coverage-final.json` (v8 provider attribution failure) and needs a clean re-run. **Re-confirmed still broken on 2026-09-16** (PMO audit re-ran `test:docker`/`test:coverage`): same 0%-across-the-board report despite 440/440 tests passing. Two audits in a row now without a fix attempt — worth a dedicated ticket if a real coverage number becomes a reporting requirement.

## 2026-09-16 PMO Audit

Docs (README/ROADMAP/TASKS/FEATURES/METRICS) were current and accurate — no contradictions found, nothing needed beyond a metrics refresh. `scripts/run-in-docker.js test:coverage` re-run: 440/440 tests passed in ~14s (was ~35s on 2026-09-02 — same test count, faster this run). Filled in previously-`TBD` Open Issues (0, via `gh issue list`) and reconfirmed the coverage bug above. PR: [nitsuah/farm-3j#340](https://github.com/nitsuah/farm-3j/pull/340) (initial push failed CI on `prettier --check`; fixed with a follow-up `pnpm run format` commit, all checks green after).

## Recent Changes (Unreleased)

- CI: nightly journeys use the shared kit revision that runs tests and issue filing in separate jobs (nitsuah/.github#466).
- **Fixed (site review, 2026-11):** Journeys follow the Quick Start and the named Save button; refreshed the difficulty screen baseline and README image (#465, #466).
- **Fixed:** Text is readable again: the header animation no longer recolors headings and paragraphs, and `dark:` styles follow the theme toggle (#461).
- **Fixed:** Home page says what the game is and has "Watch a demo", which leaves save slots untouched; visible 404 page, labelled mobile nav, theme toggle clear of the links, robots, sitemap and favicon (#461).
- **Fixed:** RTS: first-game Quick Start, desktop-only notice on touch devices, menu screens that scroll on phones, repaired emoji text, camera centres on the barn and on idle workers, Combat Log no longer shifts the layout, delete asks first, and the HUD says when a save is on this device only (#461).
- **CI:** CI: adopt the shared risk guard workflow (#450).
- **Added:** Unit tests for formation partial rows, even-count line centering, and far-edge target clamping (#445).
- **Added:** Unit tests for RTS local save readers, legacy slot migration, and slot metadata.
- **Added:** **Nightly journeys** — `.github/workflows/journeys.yml` runs `tests/journeys` (RTS landing → save-slot picker → difficulty → game, and save → reload → continue) nightly in the pinned Playwright image against `next start` of the production build, with DOM-screen baselines; failures become deduplicated `bot:journey` issues. `promo/spots.json` records the feature map for the showcase standard.
- **Added:** Unit tests for core helpers (`tileDist`, `tileToSvg`, A* pathfinding): exact values, grid corners, contiguous/optimal paths, no-path fallback (`components/rts/game/__tests__/coreHelpers.test.ts`).
- **Added:** **Formation offset helper** — `getFormationOffsets(kind, count)` returns distinct tile offsets for `line`, `wedge`, and `box` formations with unit tests (`components/rts/game/formations.ts`, `components/rts/game/__tests__/formations.test.ts`); not yet wired into move orders.
- **Added:** **Formation target tiles** — `getFormationTargets(kind, anchor, count, gridSize)` converts offsets to clamped in-grid TilePoint targets with edge clamping (`components/rts/game/formations.ts`, `components/rts/game/__tests__/formations.test.ts`); not yet wired into move orders.
- **Added:** Unit tests for achievements module (`ALL_ACHIEVEMENTS`, `getEarnedAchievements`, `unlockAchievement`) covering uniqueness, storage round-trip, corrupt JSON handling, and idempotent unlock (`components/rts/game/__tests__/achievements.test.ts`).
- **Security:** Bumped `sharp` to 0.35.4 to patch the libheif RCE (GHSA-rgj7-g3m4-5g8c) (#341).
- **Maintenance:** Coverage: the `app/**` exclude no longer zeroes coverage when run in Docker (#349).
- **Maintenance:** Dependency bumps: React 19.3 (#338, #344), Next 16.3.5 (#347), eslint 10.10 (#334), jsdom 30.1 (#343), prettier 3.9.8 (#348), lucide-react, Radix aspect-ratio.
- **Maintenance:** Modularization Phase 2a (PR #295: `useGameLoop.tsx` → domain hooks) and Phase 2b (2026-09-02: `RTSMap.tsx` → `MapRenderer`) completed.
- **Maintenance:** Planning docs reset for 2027 (`pmo-ff`): completed roadmap items condensed into FEATURES/CHANGELOG, open 2026 Q3/Q4 items carried into 2027 Q1, breadcrumb navigation + README docs index added.

### Added (2026-09-16 PMO audit baseline)
- **PG Farms branding** — site renamed from "Farm 3J RTS Prototype" to "PG Farms"; desktop/mobile header updated; hero button renamed "Play RTS"
- **RTS feature landing page** (`/rtsfarm`) — mechanics grid, unit roster (6 units), enemy roster (11 types), buildings grouped by Economy/Military/Defense; actual game moved to `/rtsfarm/play`
- **Privacy & Security page** (`/privacy`) — data policy covering localStorage, cloud saves, device ID, and contact; linked from desktop and mobile nav
- **Cloud save system** — anonymous device UUID (localStorage) identifies saves; Neon Postgres backend via `@neondatabase/serverless`; hybrid persistence: synchronous localStorage for game loop + fire-and-forget cloud writes; `/api/saves` (GET/POST/DELETE) and `/api/highscores` (GET/POST) edge routes; `scripts/db-init.sql` schema with migration block; `lib/db.ts` Neon client; `lib/api-types.ts` shared payload interfaces (`HighScorePostBody`, `HighScoreRow`, `isValidSaveSlot`)
- **Garrison barn HP regen** — each garrisoned unit heals barn 4 HP/tick; `GARRISON_BARN_HEAL_PER_UNIT` constant; floating `+N❤️` text

### Fixed
- **Grunt far-attack barn bug** — grunts stuck in `attacking` state after destroying a building could damage the barn from any distance; now checks `tileDist ≤ GRUNT_BARN_MELEE_RANGE` (2.0 tiles) before scheduling damage, re-paths if too far
- **Garrison regen rate** — `GARRISON_HEAL_AMOUNT` raised from 5 → 8 HP/tick
- **API slot validation** — GET and DELETE `/api/saves` handlers now reject slot values outside 0–2 (including partial-parse strings like `"1abc"`) via `Number()` + `isValidSaveSlot`; POST `/api/saves` gains try/catch for malformed JSON
- **High-score field alignment** — `HighScoreEntry` type (`result`, `gold`, `time`, `date`) now matches DB schema and API response; removed stale `player_name`/`difficulty_id` columns from `high_scores` table
- **GameOverOverlay async scores** — high scores now loaded via `useState`/`useEffect` + `loadHighScores()` with synchronous localStorage fallback; cloud scores appear after resolve
- **Privacy page accuracy** — removed "preserved across devices and browser resets" claim; clarified cloud saves require the browser-local UUID to be present

### Changed
- ROADMAP: marked the core-helper unit tests (tileDist, tileToSvg, A*) as done; they already exist.
- CI: repo-health shared kit pinned to `nitsuah/.github@a0df883` (was `7d3c243`), which no longer ships the stale `msgpack` advisory row.
- **Changed:** `.nvmrc` is now `22`, matching CI and the Dockerfile (both already Node 22). Netlify builds read `.nvmrc`, so the production server handler was still being built and run on Node 20, which is end-of-life.
- **Changed:** Dependency refresh: vitest / @vitest/* 5.1, @hookform/resolvers 7 (supersedes #419; the package isn't imported anywhere yet), next + eslint-config-next 16.4.6, jsdom 31.0.1, prettier 3.10.1, typescript-eslint 8.72.2, tailwindcss 4.3.5, plus minor bumps (geist, lucide-react, react-hook-form, react-resizable-panels, vite, @vitejs/plugin-react, user-event).
- **Changed:** Dependabot now groups minor and patch updates per ecosystem (`minor-and-patch`), so a week of bumps is one PR and one production deploy instead of one per package. Major updates stay separate PRs.
- Agent instructions (`.github/copilot-instructions.md`) now require closing tracked work in the same PR: update `docs/TASKS.md`, `docs/ROADMAP.md` and this changelog before the last push, and confirm `git diff origin/main...HEAD --stat` includes them before merge; extended `.github/pull_request_template.md` with a "Closes TASKS item(s)" checklist.
- **Feature cards** (homepage) — `<div onClick>` replaced with `<button aria-expanded aria-controls>`; content div always mounted (hidden when collapsed) so `aria-controls` target is always present; animated children still unmount inside to stop timers
- **`GRUNT_BARN_MELEE_RANGE`** extracted from inline constant to `constants.ts`; `HeroPanel` magic `3` replaced with `HERO_MAX_ITEMS`; `tome_xp` Use button disabled (no handler); `WaveTimer` prop typed as `RefObject` not `MutableRefObject`
- **Dark-mode footer** — green → black in `SiteLayout`

### Refactored
- **RTS code modularization** — broke down the largest files into focused modules:
  - `RTSUI` (2110 lines) fully decomposed into `ui/BuildMenu`, `ui/WaveTimer`, `ui/HeroPanel`, `ui/BaseTab`, `ui/BuildTab`, `ui/TrainTab`, `ui/TechTab`, `ui/buildMenuHelpers` sub-components and helpers; all type/constant re-exports preserved for backward compat
  - `HeaderCropRow` background animation extracted to `animations/AnimatedBackground.tsx`
  - Pure combat/spawn helpers extracted to `spawnHelpers.ts` and `towerHelpers.ts`; map-state queries extracted to `game/mapSelectors.ts` — all immediately unit-tested
  - Domain-specific hook shells scaffolded (`useEnemyAI`, `useResourceTick`, `useCombatResolution`, `usePathfinding`) and `MapRenderer` shell created as migration targets for `useGameLoop` and `RTSMap` in follow-on PRs
- **Unit test coverage expanded** — +55 tests (264 total, up from 209) covering all newly extracted pure functions: spawn calculations, tower damage math, range queries, map selectors; silent-failure fixes in `WaveTimer` and `BuildMenu`

### Added (Initial Phases)
- **Farm Tycoon Phase 1 MVP**: Complete interactive farm simulation game
  - State management with React Context and useReducer
  - 60 FPS game loop with requestAnimationFrame
  - 4 animal types (cow, chicken, pig, sheep) with movement AI
  - Resource production system (milk, eggs, meat, wool)
  - Economic system (buy animals, sell resources)
  - Day/night cycle with dynamic sky gradients
  - Maintenance system (fence repair, animal healing)
  - Toast notification system
  - Tutorial overlay with 5-step onboarding
  - Keyboard shortcuts (Space/P, R, H, ?)
  - Bulk selling with "Sell All" buttons
  - Performance optimizations (React.memo, useMemo, useCallback)
- **Farm Tycoon Phase 2a-f**: Isometric grid foundation
  - Isometric coordinate transformation utilities
  - Grid-based terrain system with 4 tile types (grass, pasture, dirt, pond)
  - Visible fence entities with health indicators and perimeter
  - Editor sidebar with 3 modes (Build, Animals, Select)
  - Build panel for placing structures (fences, troughs)
  - Animal panel for grid-based spawning
  - Click-to-place interaction system with snap-to-grid
  - Hover indicator for placement preview
  - Grid overlay toggle
  - Escape key to cancel placement
- Implemented basic contact form structure
- Added initial styling for a clean and responsive layout

### Changed
- Refactored form submission logic for improved reliability
- Migrated to Tailwind CSS v4 with new @import syntax
- Updated ground rendering from solid background to isometric tiles
- Replaced duplicate animal spawning buttons with unified panel system

### Fixed
- Resolved minor styling issues on mobile devices
- Fixed TypeScript strict mode errors (generic types for Partial, Array)
- Fixed useState import positioning in notifications.ts
- Fixed pre-commit hook formatting issues

## [0.1.0] - 2025-07-24

### Added
- Project initialization

---

<!-- vault-links:start -->
## Vault links

_Generated by `scripts/build-vault-indexes.py`; edits inside this block are overwritten._

- Docs: [[repos/farm-3j/README|README]] (every doc hangs off its Docs Index)
- Overview: [[projects/KB/farm-3j-overview|KB overview]]
- Latest LOC report: [[reports/eng-loc-farm-3j-2026-12-03|2026-12-03]] (older ones chain from it)
- Latest MINI report: [[reports/eng-mini-farm-3j-2026-10-02|2026-10-02]] (older ones chain from it)
<!-- vault-links:end -->
