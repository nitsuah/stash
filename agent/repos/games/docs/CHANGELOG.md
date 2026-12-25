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

- CI: bump the Playwright image pin to v1.66.1 to match the lockfile so the journeys and crawl workflows can find their browsers.
- Fix: Flappy Bird tap-to-flap now works on mobile by adding pointer event handlers to the canvas, preventing duplicate compatibility mouse events, and adding touch-action: none (#474).
- Fix: Pong serve direction now correctly goes toward the side that conceded a point (player serves to AI, AI serves to player) (#475).
- Refactor: split `app/tests/asteroid/_comp/Game/handleTargetHit.test.js` (664 lines) into `handleTargetHit-combo.test.js`, `handleTargetHit-fragments.test.js`, `handleTargetHit-alive-time.test.js`, and `handleTargetHit-popups.test.js` to resolve repo-health LoC limit (#485).
- Refactor: split `app/_components/home/ArcadeLayout.tsx` (661 lines) into `ArcadeStyles.tsx` (styled components) and `useArcadeClickSound.ts` (hook) to resolve repo-health LoC limit (#485).

- Security: update minimatch to ^11.0.13 to address all known vulnerabilities (GHSA-g3hv-75wg-m249, GHSA-cf2h-pxjq-68xw, GHSA-c859-jr93-m5j4, GHSA-hqmv-qgp3-jx75, GHSA-3924-r96c-gp9w, GHSA-2mvf-44v5-7m6v, GHSA-49wm-jrhm-7jr8). deepmerge 4.3.1 already patched for GHSA-gcqx-w48m-w2h4.

- CI: bump the Playwright container image to v1.66.0 in the journeys and live-crawl workflows to match the pinned `@playwright/test` 1.66.0 (browser revision mismatch broke the nightly run).

- Fix: Breakout TRY AGAIN button now properly restarts the animation loop for a clean playable round by cancelling the pending animation frame before starting a new one and cancelling frames in effect cleanup.

- Feature: Asteroid now has full mobile twin-stick controls with orientation UX (landscape playable, portrait shows rotate prompt). Touch controls: left joystick for movement, right joystick for aim, FIRE button with hold-to-auto-fire, RELOAD button. Desktop pointer-lock and keyboard unchanged.

- Refactor: split `app/lib/asteroid/_comp/Game/Game.jsx` into modular hooks (`useTouchInput`, `useGameAudio`, `useKeyboardShortcuts`, `useGameEffects`, `useWaveCompletion`, `usePlayerCollision`); removed duplicate code blocks; fixed duplicate declarations; main file reduced ~760 → ~600 lines.

- Feature: Asteroid now has full mobile twin-stick controls with orientation UX (landscape playable, portrait shows rotate prompt). Touch controls: left joystick for movement, right joystick for aim, FIRE button with hold-to-auto-fire, RELOAD button. Desktop pointer-lock and keyboard unchanged.

- Refactor: move the canvas drawing helpers out of `app/lib/tank/TankGame.jsx` into `app/lib/tank/tankRenderer.js`; no behavior change.
- Docs: tick the shipped Memory Match best-score and Dodge Blocks touch-control items in ROADMAP; README no longer says the game tests are pending.
- Refactor: split `app/utils/audio/SoundManager.js` into modules by sound group (impact, power-up, weapon, celebration, heartbeat); same default export and methods, no behavior change.

- CI: add PR and weekly full-history Semgrep/Gitleaks scans through the pinned shared security workflow.
- Fix: MemoryMatch board height and card grid made responsive using split-move (#476).

- CI: add PR and weekly full-history Semgrep/Gitleaks scans through the pinned shared security workflow.
- Fix: MemoryMatch board height and card grid made responsive using split-move (#476).
