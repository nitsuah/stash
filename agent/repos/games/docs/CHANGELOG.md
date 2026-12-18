---
up: "[[repos/games]]"
title: "games · CHANGELOG"
source: https://github.com/nitsuah/games/blob/main/docs/CHANGELOG.md
kind: repo-doc
repo: games
---

# Changelog

> 🧭 [games](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · **Changelog** · [Metrics](./METRICS.md) <!-- nav -->

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

<<<<<<< HEAD
- CI: bump the Playwright container image to v1.66.0 in the journeys and live-crawl workflows to match the pinned `@playwright/test` 1.66.0 (browser revision mismatch broke the nightly run).

- Refactor: move the canvas drawing helpers out of `app/lib/tank/TankGame.jsx` into `app/lib/tank/tankRenderer.js`; no behavior change.
- Docs: tick the shipped Memory Match best-score and Dodge Blocks touch-control items in ROADMAP; README no longer says the game tests are pending.
- Refactor: split `app/utils/audio/SoundManager.js` into modules by sound group (impact, power-up, weapon, celebration, heartbeat); same default export and methods, no behavior change.

=======
>>>>>>> origin/main
- CI: add PR and weekly full-history Semgrep/Gitleaks scans through the pinned shared security workflow.

- CI: add PR and weekly full-history Semgrep/Gitleaks scans through the pinned shared security workflow.

- CI: nightly journeys pin moved to nitsuah/.github#472: if the report upload fails, no issues are filed or closed.

- CI: nightly journeys use the shared kit revision that runs tests and issue filing in separate jobs (nitsuah/.github#466). The live crawl tracks its own harness issue (`suite: live-crawl`).

### Fixed (Flappy and screenshots)

- Flappy Bird runs again: the animation loop was never attached, so the canvas stayed black. Its start button is clickable (#438).
- Asteroid pointer hint and the embedded games clear the pause button and marquee; README and gameplay screenshots recaptured (#439).

### Fixed (arcade review, 2026-11)

- Flappy, Memory Match and Dodge Blocks get a full-height game area, a How to Play panel and working pause menus; Space Invaders pause can resume again (#438).
- Memory Match shows the win message in the page and keeps the best score when embedded (#438).
- Branded 404 page; decorative cabinet controls are no longer in the tab order (#438).

### CI

- CI: adopt the shared risk guard workflow (#429).

### Added (2026-11)

- Emulated-phone spec for the standalone games (#426).
- Dodge Blocks on-screen move buttons (#425).
- Memory Match now displays and persists the best score (fewest moves, then time) in localStorage (#406).
- Dodge Blocks supports tap-to-steer on touch screens (#407).
- Added keyboard-focus coverage for the game selection grid (#408).
- Memory Match best-score helper (`app/public/games/memory-match/score.js`, `MemoryScore`): loads and saves the best result to localStorage (fewer moves, then lower time) and never throws on bad or blocked storage; wiring into the game follows in #406 (#405).
- Nightly journeys (`.github/workflows/journeys.yml`, `app/playwright.journeys.config.js`, `npm run test:journeys`): the Breakout, Pong and Snake start-and-play specs run against the production build in the pinned Playwright image, tagged `@feature:<id>`; failures become deduplicated `bot:journey` issues. No screenshot baselines (the canvases are not pixel-stable). `promo/spots.json` records the feature map for the showcase standard.
- Start-and-play e2e journeys for Breakout, Pong and Snake (`app/e2e/{breakout,pong,snake}.spec.js`, shared `helpers.js`): each starts the game, sends a key press, asserts an outcome (score, lives or GAME OVER, never fixed timing) with no page errors, and checks the pause menu Home control returns to `/` (#401).
- Nightly live crawl of arcade.nitsuah.io (`.github/workflows/live-crawl.yml`, `app/e2e-live/crawl.spec.js`, `app/playwright.live.config.js`): all 10 routes must return 200 with no console or page errors and an unknown path must 404; failures file deduplicated `bot:journey` issues (#399).
- Unit tests for the FPS `HealthVignette` overlay (#415).
- Unit tests for FPS `ShootingHandler` cooldown, rapid-fire, and cleanup behavior (#416).
- The Lighthouse parse scripts expose their extractors (CLI behaviour unchanged) and have unit tests (#419).
- `prebuild-check.js` exposes `collectErrors` (CLI behaviour unchanged) and has unit tests (#418).
- `contrast-check.js` exports its pure WCAG helpers (CLI behaviour unchanged) and has unit tests (#417).

### Changed (2026-11)

- Home game tiles are real `<a href>` links (`ArcadeCard` takes an `href`), so crawlers can find the games and users can open them in a new tab; added `robots.txt` and `sitemap.xml`; removed the stray `app/e2e/debug-space-invaders.js` (#394).

### Fixed (2026-11)

- Snake now renders in the fullscreen layout like Pong and Breakout: the cabinet no longer covers the pause button and the canvas no longer collapses to 150px high with the snake drawn off-canvas (#401).
- Snake and Breakout pass `paused` to the shared game controls so the pause menu (Resume, Restart, Home) actually appears; Breakout's render loop now survives a pause so Resume continues the game instead of freezing it (#401).
- FPS `HillyFloor` no longer throws a ReferenceError once its EXR heightmap loads: the lost `PlaneGeometry`/position/color setup is restored in an exported `buildHillyGeometry` helper with unit tests (#391). CI now runs `npm run lint` so `no-undef` errors like this fail the build; the remaining lint errors (unused vars, useless regex escapes) are fixed.

### Maintenance (2026-11)

- `/app` dependency refresh: next / eslint-config-next 16.4.6, prettier 3.10.1, @testing-library/user-event 14.6.10, @typescript-eslint/parser 8.72.2, baseline-browser-mapping 2.11.37. Added a `glob` 14.0.6 override for GHSA-3g3m-2fjr-6pw4 (moderate, dev-only via jest/lighthouse); `npm audit` now reports only the unpatched low-severity `deepmerge` advisory pulled in by jest-config.

### Maintenance (2026-10)

- Dependabot ignores eslint major-version bumps in `/app` until `eslint-plugin-react` supports eslint 10, so it stops opening an eslint 10 PR that fails `npm ci` with ERESOLVE (#333).
- Added Playwright E2E specs for the standalone Memory Match and Dodge Blocks games (`app/e2e/memory-match.spec.js`, `app/e2e/dodge-blocks.spec.js`): board render, matching and mismatched card flips, restart, player movement, wall clamping.
- Closed the tracked Memory Match and Dodge Blocks test-coverage task.

### Showcase (2026-10)

- README gains a screenshot gallery (home plus eight games), using the September `screenshots/` set and the existing Memory Match image in `docs/screenshots/`.
- Removed `docs/screenshots/asteroid-landscape-after-fullscreen-changes.png`, a byte-identical copy of `asteroid-landscape.png`.

### Maintenance (2026-09)

- Tank Battle logic extracted to tested `lib/tank/tankLogic.js`; coverage restored above the 75% threshold and `test:ci` now runs `--coverage` so CI enforces it (#341, #342).
- Coverage now counts TypeScript, audio and asteroid UI: 1017 tests / 98.58% statements, CI threshold raised to 85%; 5 edge-case bugs fixed along the way (#343).
- Removed the dead React Three Fiber Breakout implementation (#344).
- Security: patched `sharp` and `js-yaml` (#335). React / React DOM 19.3.0 and `@react-three/fiber` 9.8.0 (#340); Lighthouse CI action 12.6.2 (#329); grouped minor/patch bumps (#330, #334, #337).
- Planning docs reset for 2027 (`pmo-ff`): completed roadmap/TASKS items condensed into FEATURES/CHANGELOG, open 2026 Q3/Q4 items carried into 2027 Q1, breadcrumb navigation + README docs index added.

### Added

- Documentation updates for Overseer compliance (FEATURES.md, CHANGELOG.md)
- **Memory Match** (`/memory-match`) and **Dodge Blocks** (`/dodge-blocks`): two
  standalone HTML5 games embedded via sandboxed iframe, bringing the collection
  to 9 games. Documented in README.md, FEATURES.md, ARCHITECTURE.md, and API.md,
  which had not been updated when these shipped.
- Unit test suite grown to 482 passing tests (previously 218 at the 1.0.0 tag);
  README.md and FEATURES.md corrected to match.
- Press feedback (button/joystick `:active` states) and a quiet click sound on
  the arcade cabinet's decorative console buttons and joystick, plus a subtle
  cosmetic wear/scuff overlay on the cabinet frame.
- Unit coverage now counts `.ts/.tsx` files and `contexts/` (previously only
  `.js/.jsx`). 507 new tests cover the TS game components (Breakout, Flappy,
  Space Invaders), shared physics/progression/scoring/combat, the audio layer,
  asteroid weapons/collisions/power-ups/UI, shared controls and contexts:
  1017 tests, 98.58% statements / 92.2% branches. CI threshold raised to 85%.

### Fixed

- Asteroid laser hits now spawn their impact effect at the target; the hit
  test mutated the target position into a unit direction vector first.
- `ProximityWarning` no longer re-renders endlessly when rendered without
  `playerPosition`, and no longer recomputes on every parent render.
- `SettingsMenu` merges saved settings over defaults, so older partial saves
  no longer show `NaN` and a stored `"null"` no longer crashes the menu.
- `LivesManager`/`WaveManager` honour explicit `0` config values instead of
  silently replacing them with defaults.

- Arcade cabinet (`ArcadeLayout`) no longer clips its neon hood/title or its
  joystick/buttons/coin-slot console when the cabinet is taller than the
  viewport — routine on tablet and mobile portrait widths. Non-fullscreen
  pages (home, snake, flappy, memory-match, dodge-blocks) now scroll instead
  of clipping; fullscreen game pages keep their original fixed layout.
- Cabinet frame, marquee title, and the 3x3 game grid no longer overflow the
  viewport edges on tablet/mobile widths (several independent CSS bugs: a
  mobile `width: 100vw` override wider than its parent, a mobile breakpoint
  that grew the title instead of shrinking it, and a game grid with no
  breakpoint below 768px).
- Two-line game titles (e.g. "Tank Battle") no longer get clipped by a
  fixed-height card and read as overlapping the row below.
- Deduplicated a corrupted, triplicated `.github/dependabot.yml` and corrected
  its npm `directory` to `/app` (the repo has no root `package.json`).

### Changed

- CI: repo-health shared kit pinned to `nitsuah/.github@a0df883` (was `7d3c243`), which no longer ships the stale `msgpack` advisory row.
- Agent instructions (`.github/copilot-instructions.md`) now require closing tracked work in the same PR: update `docs/TASKS.md`, `docs/ROADMAP.md` and this changelog before the last push, and confirm `git diff origin/main...HEAD --stat` includes them before merge; added `.github/pull_request_template.md` with a "Closes TASKS item(s)" checklist.
- Documentation audit pass (2026-08-22): corrected game count (9, not 7), unit test count (482, not 218), coverage (95.41%), and dependency versions across README.md, FEATURES.md, ROADMAP.md, TASKS.md, METRICS.md, docs/API.md
- **Memory Match**: documented existing vanilla JS card-matching game served via iframe at `/memory-match` (existing route, not a new addition)
- **Dodge Blocks**: documented existing vanilla JS canvas dodge game served via iframe at `/dodge-blocks` (existing route, not a new addition)

## [1.0.0] - 2025-11-25

### Added

- **7 Complete Arcade Games**: Asteroid Space Shooter, FPS Tank Commander, Breakout Classic, Flappy Bird, Pong, Snake, and Space Invaders
- **Comprehensive Testing**: 218 unit tests with ~85% code coverage
- **E2E Testing**: 8 Playwright test scenarios covering complete game flows
- **CI/CD Pipeline**: GitHub Actions workflow with linting, testing, and E2E checks
- **Netlify Deployment**: Automated production deployments with preview branches
- **Lighthouse Audits**: Automated performance and accessibility monitoring
- **Shared Physics System**: Collision detection, spatial partitioning, and elastic collision calculations
- **Arcade UI Components**: Reusable ArcadeButton, ArcadeCard, ArcadeHeader, and ArcadeMenu components
- **High Score Tracking**: LocalStorage-based score persistence across all games
- **Sound System**: Comprehensive sound effects and music for all games
- **Accessibility Features**: Keyboard navigation, ARIA labels, 100/100 Lighthouse A11y score
- **Pre-commit Hooks**: Husky integration for automated linting and formatting

### Changed

- Migrated several components to TypeScript for better type safety
- Improved game loop performance across all games
- Enhanced visual feedback for power-ups and game events
- Consolidated documentation (removed outdated planning docs)

### Fixed

- TypeScript type issues in GameCarousel component
- Enhanced useEffect documentation in game components
- Extracted magic numbers to named constants for better maintainability

## [0.3.0] - 2025-11 (Phase 9-10)

### Added

- **Breakout Classic**: Complete brick-breaking game with power-ups and wave progression
- **Flappy Bird**: Procedural pipe generation with physics-based flight
- **Pong**: AI opponent with adjustable difficulty
- **Snake**: Classic snake mechanics with progressive difficulty
- **Space Invaders**: Formation enemies with wave progression and defensive shields
- Test coverage for new games
- Shared UI component library

### Changed

- Refactored shared systems for reusability across games
- Improved collision detection performance with spatial grid
- Enhanced arcade aesthetic consistency across all games

### Fixed

- Target velocity refactoring in Asteroid game
- Collision physics improvements across all games

## [0.2.0] - 2025-10 (Phase 6-8)

### Added

- **FPS Tank Commander**: First-person tank game with Tokyo drift physics
- Power-up system for FPS game (health, shield, weapon upgrades)
- Dynamic terrain and destructible targets
- E2E testing framework setup

### Changed

- Improved physics engine for more realistic behavior
- Enhanced visual effects for explosions and particle systems

### Fixed

- Performance optimizations for particle rendering
- Memory leak fixes in game cleanup

## [0.1.0] - 2025-09 (Phase 1-5)

### Added

- **Asteroid Space Shooter**: 6DOF space shooter with physics-based combat
- Multiple weapon types (Spread, Laser, Explosive)
- Six power-up types (Health, Shield, Invincibility, Rapid Fire, Slow Motion, Speed Boost)
- Wave management system with progressive difficulty
- Basic collision detection and physics
- Initial sound effects and music
- Next.js 15 project setup with Three.js and React Three Fiber
- Basic arcade UI styling with neon aesthetic

### Changed

- Initial project architecture and structure

### Fixed

- Initial bug fixes and performance improvements

---

**Legend**:

- **Added**: New features
- **Changed**: Changes to existing functionality
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security improvements
