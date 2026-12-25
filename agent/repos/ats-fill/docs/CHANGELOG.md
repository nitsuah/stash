---
up: "[[repos/ats-fill]]"
title: "ats-fill · CHANGELOG"
source: https://github.com/nitsuah/ats-fill/blob/main/docs/CHANGELOG.md
kind: repo-doc
repo: ats-fill
---

# Changelog

> 🧭 [ats-fill](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · **Changelog** · [Metrics](./METRICS.md) <!-- nav -->

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- CI: bump the Playwright image pin to v1.66.1 to match the lockfile so the journeys and crawl workflows can find their browsers.
 - Security: SAST workflow passes on main — added nosemgrep comments for three false positives: ReDoS in content/job-extract.js (company escaped), missing-integrity on site/privacy.html canonical link, raw-html-format in video/stage.mjs (all user data escaped via esc()) (#390)

 - Security: SAST workflow now passes on main — added gitleaks allowlist for false positives in test fixtures (LinkedIn client secret placeholder and test key), added 7-day cooldown to dependabot.yml for npm and github-actions, pinned all GitHub Actions in ci.yml to immutable SHAs, added non-root USER directive in Dockerfile for test and e2e stages, fixed ReDoS risk in content/job-extract.js by escaping user input in RegExp, fixed XSS risk in scripts/preview/server.mjs by using local variable for INJECT constant, and added subresource integrity attribute to the showcase expand.js script in site/index.html (#387)

 - CI: bump the Playwright container image to v1.66.0 in the journeys and live-crawl workflows to match the pinned `@playwright/test` 1.66.0 (browser revision mismatch broke the nightly run).

 - Security: the preview server resolves symlinks before serving a file, so a link inside the repo can no longer expose files outside it (GHSA-ph5h-f8cv-p3f9).

 - CI: removed the PR Annotate workflow. GitHub's default Actions policy blocks its `pull_request_target` event here, and it only added labels and a generic comment.

 - Pages: pin the showcase `expand.js` script to an immutable commit with a subresource integrity hash.

 - CI: run Semgrep against PRs and the current tree on a weekly schedule; run Gitleaks on PRs and scan full Git history weekly via the pinned shared workflow.

 - Refactor: `popup/tracker/tracker-ui.js` is split into board rendering (`tracker-ui.js`), card markup (`tracker-card.js`) and card field helpers (`tracker-card-fields.js`), with no behavior change (part of #330).

 - Fix: HN "Who is hiring" jobs take company, role and location from the first line only, so the rest of the post no longer runs into the location (#341).

 - Fix: in short forms, a field no longer picks up text belonging to other fields when it is matched for filling. Saved-draft keys are unchanged (#339).

 - Refactor: `content/content.js`, `lib/job-search.js` and `popup/tracker/tracker-handlers.js` are split into smaller files by responsibility, with no behavior change (part of #330). The content script now loads as several files listed in `manifest.json` and both injection lists in `lib/utils.js`.

 - CI: nightly journeys pin moved to nitsuah/.github#472: if the report upload fails, no issues are filed or closed.

 - CI: nightly journeys use the shared kit revision that runs tests and issue filing in separate jobs (nitsuah/.github#466). The bot publishing step fails on real git errors and refuses executable files.

 - CI: the screenshot gallery is captured by a read-only job; a separate job publishes it on pushes to main.

### Changed

 - Pages site and README: submit wording now says you submit by default and describes the opt-in Full auto submit setting; added a platform support table, install steps for Web Store users (run-from-source is collapsed), the tracker tools, and wrapped command blocks on phones. The popup tagline no longer lists Workday as fully supported, the feature tour script matches the submit setting, and `promo/spots.json` lists the newer features and the tour video.

 - Removed: dead code `content/message-listener.js` and `content/job-processor.js` (not in manifest.json; message listener lives inline in `content.js`).

 - CI: pull requests now run the shared risk guard check (`.github/workflows/risk-guard.yml`) (#306).

 - Playwright's `test-results/` folder is now fully ignored; the stray `.last-run.json` is no longer tracked.

### Refactor

 - Refactor: `lib/form-filler.js` split into `lib/form-filler/` modules (api, collect, values, helpers, resolve, unresolved, index) with no behavior change (part of #330).

### Added

 - Tests for the learned-answer memory handlers.

 - Tests for the staged learned-answer handlers.

 - Tests for popup accessible-name helper.

 - Tests for the tracker CSV export builder.

 - Dedicated test file `tests/ats-detector.test.mjs` covering `detectAts` host rules, embedded sniffing, and edge cases (#289).

 - Unit tests for ATS detection (`content/ats-detector.js`).