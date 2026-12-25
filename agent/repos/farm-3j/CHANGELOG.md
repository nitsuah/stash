---
up: "[[repos/farm-3j]]"
title: "farm-3j · CHANGELOG"
source: https://github.com/nitsuah/farm-3j/blob/main/CHANGELOG.md
kind: repo-doc
repo: farm-3j
---

# Changelog

> 🧭 [farm-3j](./README.md) · [Features](./docs/FEATURES.md) · [Roadmap](./docs/ROADMAP.md) · [Tasks](./docs/TASKS.md) · **Changelog** · [Metrics](./docs/METRICS.md) <!-- nav -->

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- CI: bump the Playwright image pin to v1.66.1 to match the lockfile so the journeys and crawl workflows can find their browsers.

### Added

- Responsive play layout (#517): a shared `useViewportMode` hook picks a desktop, narrow-landscape or portrait HUD (portrait uses tabs). Portrait shows a rotate-to-landscape prompt and pauses the simulation until the device is rotated back; the HUD respects safe-area insets and dynamic viewport height.

- Refactor: split `useWaveSpawner.tsx` (686 lines) into `useWaveSpawner.tsx` (151 lines) + `ai/spawnWaves.ts` (567 lines) with typed spawn functions for towers, walls, grunts, siege, support, magic, lurkers, and wave preview; no behavior change (#535).

- Accessibility: Quick Start dialog now has full keyboard focus management (focus placement, Tab/Shift+Tab containment, Escape handling, focus restoration) and ARIA attributes (aria-describedby, select-text instructions) (#518).

- Refactor: split building/production/upgrade cost constants out of `components/rts/game/constants.ts` into `components/rts/game/constantsBuildings.ts` with no behavior change (#513).
- Refactor: split enemy constants out of rts/game/constants.ts into constantsEnemy.ts, re-exported for no behavior change (#514).

- CI: bump the Playwright container image to v1.66.0 in the journeys and live-crawl workflows to match the pinned `@playwright/test` 1.66.0 (browser revision mismatch broke the nightly run).

- CI: add PR and weekly full-history Semgrep/Gitleaks scans through the pinned shared security workflow.

- Refactor: split the four remaining RTS files over 1,000 lines with no behaviour or visual change (#474). `RTSMap` moves its damage log, alert, save, achievement, revive, respawn, demo and minimap logic into `components/rts/hooks/` and its map and command bar wiring into `map/RTSMapCanvas` and `hud/CommandBar`; `BuildingsLayer` draws each building type from `map/buildings/`; `RTSUI` renders its three columns from `ui/panel/`; `useRTSGameState` composes domain hooks in `hooks/state/`. Import paths and exported names are unchanged. Golden-master tests recorded against the old code cover all four (`components/rts/__tests__/characterization/`).

- Fix: RTS units on hold position now fight. A holding unit damages enemies within reach and still never walks: a target that leaves reach (or an out-of-reach attack order, including one left over from before pressing H) is dropped instead of chased. Idle holding catapults and trebuchets auto-fire, and holding units get the usual repair and barn-heal ticks.

- Refactor: split the two largest RTS files with no behaviour change (#474). `tickWorkers` now delegates to per-state modules in `components/rts/hooks/ai/workers/`, and `useRTSHandlers` composes per-domain modules in `components/rts/hooks/handlers/`; import paths and exported names are unchanged. Golden-master tests recorded against the old code cover both.

- CI: nightly journeys pin moved to nitsuah/.github#472: if the report upload fails, no issues are filed or closed.

- CI: nightly journeys use the shared kit revision that runs tests and issue filing in separate jobs (nitsuah/.github#466).

### Fixed (site review, 2026-11)

- Journeys follow the Quick Start and the named Save button; refreshed the difficulty screen baseline and README image (#465, #466).
- Text is readable again: the header animation no longer recolors headings and paragraphs, and `dark:` styles follow the theme toggle (#461).
- Home page says what the game is and has "Watch a demo", which leaves save slots untouched; visible 404 page, labelled mobile nav, theme toggle clear of the links, robots, sitemap and favicon (#461).
- RTS: first-game Quick Start, desktop-only notice on touch devices, menu screens that scroll on phones, repaired emoji text, camera centres on the barn and on idle workers, Combat Log no longer shifts the layout, delete asks first, and the HUD says when a save is on this device only (#461).

### CI

- CI: adopt the shared risk guard workflow (#450).

### Added

- Unit tests for formation partial rows, even-count line centering, and far-edge target clamping (#445).
- Unit tests for RTS local save readers, legacy slot migration, and slot metadata.
- **Nightly journeys** — `.github/workflows/journeys.yml` runs `tests/journeys` (RTS landing → save-slot picker → difficulty → game, and save → reload → continue) nightly in the pinned Playwright image against `next start` of the production build, with DOM-screen baselines; failures become deduplicated `bot:journey` issues. `promo/spots.json` records the feature map for the showcase standard.
- Unit tests for core helpers (`tileDist`, `tileToSvg`, A* pathfinding): exact values, grid corners, contiguous/optimal paths, no-path fallback (`components/rts/game/__tests__/coreHelpers.test.ts`).
- **Formation offset helper** — `getFormationOffsets(kind, count)` returns distinct tile offsets for `line`, `wedge`, and `box` formations with unit tests (`components/rts/game/formations.ts`, `components/rts/game/__tests__/formations.test.ts`); not yet wired into move orders.
- **Formation target tiles** — `getFormationTargets(kind, anchor, count, gridSize)` converts offsets to clamped in-grid TilePoint targets with edge clamping (`components/rts/game/formations.ts`, `components/rts/game/__tests__/formations.test.ts`); not yet wired into move orders.
- Unit tests for achievements module (`ALL_ACHIEVEMENTS`, `getEarnedAchievements`, `unlockAchievement`) covering uniqueness, storage round-trip, corrupt JSON handling, and idempotent unlock (`components/rts/game/__tests__/achievements.test.ts`).

### Security

- Bumped `sharp` to 0.35.4 to patch the libheif RCE (GHSA-rgj7-g3m4-5g8c) (#341).

### Maintenance

- Coverage: the `app/**` exclude no longer zeroes coverage when run in Docker (#349).
- Dependency bumps: React 19.3 (#338, #344), Next 16.3.5 (#347), eslint 10.10 (#334), jsdom 30.1 (#343), prettier 3.9.8 (#348), lucide-react, Radix aspect-ratio.
- Modularization Phase 2a (PR #295: `useGameLoop.tsx` → domain hooks) and Phase 2b (2026-09-02: `RTSMap.tsx` → `MapRenderer`) completed.
- Planning docs reset for 2027 (`pmo-ff`): completed roadmap items condensed into FEATURES/CHANGELOG, open 2026 Q3/Q4 items carried into 2027 Q1, breadcrumb navigation + README docs index added.

### Added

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

### Added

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

### Deprecated

### Removed

### Security

## [0.1.0] - 2025-07-24

### Added

- Project initialization
