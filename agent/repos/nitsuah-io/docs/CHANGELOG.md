---
up: "[[repos/nitsuah-io]]"
title: "nitsuah-io · CHANGELOG"
source: https://github.com/Nitsuah-Labs/nitsuah-io/blob/main/docs/CHANGELOG.md
kind: repo-doc
repo: nitsuah-io
---

# Changelog

> 🧭 [nitsuah-io](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · **Changelog** · [Metrics](./METRICS.md) <!-- nav -->

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Static export builds again with the chat route, and the test image matches Playwright 1.66.1 (#728).

### Added

- **Added:** extracted `ProjectCard` and `TagFilter` components from `PortfolioDemo.tsx` into `src/app/projects/clients/_comp/portfolio/` with unit tests (#701)

### Changed

- **Refactor:** extracted tag-filter logic (`sortFeaturedFirst`, `filterByTags`, `getAvailableTags`) from `src/app/crypto/page.tsx` into `src/app/crypto/tagFilter.ts` with unit tests (#687)
- **Changed:** blog posts data moved from `scripts/generate-articles.js` into `scripts/blog-posts.js` as a separate module, with unit tests added (#684).

### Fixed

- **Fixed:** the nightly journey run uses the Playwright v1.66.0 container so it matches `@playwright/test`; it failed before any test started on the old v1.65.1 image (#680; refs #675 #676 #677 #678 #679).

- **Fixed:** the free tool pages blocked the Cloudflare Web Analytics beacon that is injected at the edge, which failed the post-deploy check; their policy allows the beacon and its reporting endpoint again. `/sw.js` now has its own response policy.

### Security

- **Security:** every exported page now carries a Content-Security-Policy that allows only same-origin scripts, listed script hosts and the hashes of its own inline scripts, with no `'unsafe-inline'` or `'unsafe-eval'` (`scripts/inject-csp.js`, run by the static export build). `public/_headers` and the rollback `netlify.toml` match.
- **Security:** blog pages (`github-pages-blog/**` and the `scripts/generate-articles.js` template) load the showcase expand script pinned to a `nitsuah/.github` commit with an `integrity` hash, instead of the moving `@main` ref.
- **Security:** CI no longer passes API keys to a build step; `src/generated.ts` is committed and is regenerated locally with `npm run wagmi`.

### Added

- **Added:** `.github/workflows/risk-guard.yml` adopts the shared risk guard (`nitsuah/.github@b5fab82`, `pull_request_target`): a pull request fails when non-docs files change without a CHANGELOG line (unless labelled `no-changelog`), or when a `risk:high` change has no owner-added `risk-ack` (#641).

### Changed

- **Added:** CI now checks the artifact production serves (#629). A `static-export` job builds with `STATIC_EXPORT=1` and runs `tests/pages` against `wrangler pages dev out`: sitemap URLs, the real 404, the `/clients` redirect, security and cache headers, header nav by role, every blog post, `/resume` against `src/data/resume.json`, the signed-out Labs message and `/tools`. `post-deploy.yml` runs the same suite against https://nitsuah.io after Cloudflare Pages reports a successful `main` deploy (it posts a check run, not a `deployment_status`), plus the `www` 301. Journeys now build and serve the static export too; all 8 passed against it with their existing baselines.

- **Changed:** `repo-health` workflow pins the shared kit to `nitsuah/.github@a0df883` (kit lockfile: msgpack 1.2.4, urllib3 2.8.0, certifi 2026.10.23), clearing the Python rows in the repo-health advisory issue (#611).

### Fixed

- **Fixed:** the Visual docs workflow failed at "Render diagrams" on every push since mermaid-cli 12 made `puppeteer` a peer dependency, which `legacy-peer-deps` in `.npmrc` skips; the step now installs `puppeteer@^25` alongside mermaid-cli (browser download skipped, the runner's Chrome is used).
- **Fixed:** removed the `Sitemap: https://nitsuah.io/sitemap-index.xml` line from `public/robots.txt`. That URL does not exist (the app serves `/sitemap.xml`), so crawlers following robots.txt got about 95 404s a week, each one a function invocation.

### Changed

- **Changed:** Node 26.13.1 across every pin (`.nvmrc`, Dockerfiles, compose, husky hooks, `netlify.toml`) and Playwright 1.65.1 in lockstep (`@playwright/test`, `config/Dockerfile.test`, Journeys image).
- **Changed:** dependency updates: Playwright 1.65 in lockstep (`@playwright/test`, `config/Dockerfile.test` and the Journeys workflow image), Next 16.4.6, hono 4.13.18, plus the minor/patch group (wagmi, viem, x402, Spline, TanStack Query, ESLint tooling) and an in-range lockfile refresh.
- **Changed:** `netlify.toml` gains a production-only `ignore` command, so a push to `main` deploys only when something outside docs, tests, CI config or promo assets changed. Each production deploy costs 15 Netlify credits, and docs/test-only merges no longer spend them. Deploy previews are unaffected, and a missing `CACHED_COMMIT_REF` makes the check fail open so the build still runs.

### Added
- Cloudflare Web Analytics (cookieless, no consent banner needed): `src/app/layout.tsx` loads `beacon.min.js` via `next/script` (`afterInteractive`, production only, skipped when `NEXT_PUBLIC_TEST_HELPERS` is set). The token is public and can be overridden with `NEXT_PUBLIC_CF_BEACON_TOKEN`. `netlify.toml` CSP allows `https://static.cloudflareinsights.com` in `script-src` and `https://cloudflareinsights.com` in `connect-src`.
- Ten more free browser tools at `/tools` (25 in total): an HTML heading outline checker, a vague link text checker, a time zone converter, an hourly-to-salary calculator, a percentage calculator, a JSON formatter, Base64 and URL encoders/decoders, a Unix timestamp converter and a regex tester, added to the sitemap and covered by `free-tools.test.ts`; every tool was checked against known values and all pages score 100 on axe-core. Earlier: free browser tools at `/tools`: a WCAG contrast checker, freelance hourly-rate, project-quote, margin/markup and late-fee calculators, a local-business JSON-LD generator and an SRT subtitle shifter, an invoice generator (print or save as PDF), and a WCAG 2.2 AA accessibility checklist, a word counter, an aspect-ratio calculator, a HEX/RGB/HSL color converter, a text case converter, a UTM link builder and a random password generator. Static, client-side-only pages in `public/tools/` (no third-party requests), served at pretty URLs by `rewrites()` in `next.config.js`, with canonical URLs, all eight pages in the sitemap, and `src/__tests__/free-tools.test.ts` guarding the structure. Each page scored 100 on axe-core and every tool was checked against known values.
- Representative images for the storefront, restaurant, NFT, blog CMS and real-estate demos, and distinct media for all 12 crypto projects, replacing the emoji placeholders and reused images (#559).
- Journeys review fixes from 2026-10-15: blog posts fit a phone and lost the mangled `|--` punctuation, `/profile` and the Labs pages no longer scroll sideways, and the home project-card buttons no longer clip at 1440×900 (#574, closing #565–#567, #569, #572).
- `site-tour-vert`: a 29 s, 1080x1920 narrated tour of the site (home, projects, resume, about, blog, Labs) with burned-in captions, built compose-only from the committed screenshots (`promo/site-tour-vert/`, `promo/build.sh`, Kokoro narration lines committed under `vo/`), published to `github-pages-blog/brag/` and a "Site tour" slot on the Pages page, and mirrored into five features' `spots[]`.
- Showcase gaps closed (screenshots, journeys, diagrams, linked):
  - **Screenshots:** `docs/screenshots/` holds one PNG per page of the site (18 pages at 1440×900 plus 9 `-mobile` 390×844 shots, and 5 state shots: light theme, mock wallet connected on the mint portal and profile, the mint card and the chain switcher). `tests/visual` draws them with `toHaveScreenshot` (`config/playwright.screenshots.config.ts`) behind a deterministic fixture (third-party hosts blocked, mock chain RPC, frozen clock, seeded `Math.random`, GIFs reduced to their first frame, header brand timer awaited) in the `config/Dockerfile.test` Playwright image; `.github/workflows/visual-docs.yml` redraws them and the diagrams and opens a bot PR. `/blogs`, `/clients` (308 redirects), `/logout` (disconnects and redirects) and `/3d` (Spline needs the network, which the fixture blocks) are not captured.
  - **Journeys:** `tests/journeys` (8 journeys: landing page, project filter, blog post, resume, about, theme persistence, mock-wallet connect/disconnect, phone menu) with a viewport baseline per step, reusing the screenshot fixture. `.github/workflows/journeys.yml` replaces `playwright-nightly.yml`: a read-only PR job and a nightly job that files deduplicated `bot:journey` issues, both pinned to one `nitsuah/.github` commit. The one-time review pass filed #565-#569 (`bot:review`).
  - **Diagrams:** `docs/diagrams/architecture.mmd` and `deploy-flow.mmd` (rendered to SVG in CI, embedded in the README).
  - **Linked:** `promo/spots.json` maps the screenshots to 17 of the 21 user-visible features; the other 56 are marked `"visual": "none"` (stack, process, accessibility claims, stubs).
- Visual showcase ([standard](https://github.com/nitsuah/.github/blob/main/showcase/STANDARD.md)): `promo/spots.json` lists every shipped FEATURES.md entry and links the existing launch video(s) to the features they show (screenshot links get filled in as screenshot CI lands); the Pages site loads the shared expand kit (click-to-expand images, fullscreen button on videos). The GitHub Pages profile gains a "Watch" section embedding the two blog-lockstep clips served from nitsuah.io (`public/brag/`), and `generate-articles.js` emits the kit tag so regenerated posts keep it. FEATURES.md: the AI/ML & Market Trends block had been pasted into the middle of Developer Experience under a "Planned & Upcoming" heading, which made the shipped Developer Experience, Deployment & CI/CD and Security sections read as planned; it now sits under Planned Capabilities.
- `docs/API.md`: server routes (`/sw.js`, robots, sitemap, proxy middleware), page metadata via `pageMetadata()`, the wagmi config (chains, connectors, test-mode mock), generated contract hooks, Labs contract addresses and app hooks (TASKS P2).
- Per-page metadata: every route has its own title, description, canonical URL and Open Graph/Twitter card (`src/lib/seo.ts` plus a server `layout.tsx` per route); `/profile`, `/logout` and the WIP Labs pages are `noindex`. `src/__tests__/seo.test.ts` enforces it, and `tests/runtime.spec.ts` checks the rendered canonical and `og:image` against `next start`.
- `public/og-image.jpg` (1200×630) social card and a 180×180 `apple-icon.png`.
- Sitemap lists all 11 published blog posts.
- Home page redesigned as a focused landing page (`LandingHero` + `FeaturedProjects`) surfacing top projects (agent-board, overseer, bb-mcp, darkmoon) above the fold.
- Dedicated `/3d` route for the Spline experience, moved off the home page to cut critical-path bundle weight and improve LCP.
- `scripts/check-playwright-lockstep.js`, wired into `precheck:docker` and CI, fails the build if `config/Dockerfile.test`'s Playwright image tag drifts from the installed `@playwright/test` version, so Docker smoke runs can't silently break again.
- `scripts/check-node-lockstep.js` (`npm run check:node-lockstep`, CI, and a Jest test so the husky hooks catch it too) fails if any Node pin — `config/Dockerfile.unit`, the Node stage in `config/Dockerfile.test`, `config/docker-compose.yml`, the husky hooks, `netlify.toml`'s `NODE_VERSION`, or a workflow `node-version` — drifts from `.nvmrc`.
- Node runtime regression tests: `scripts/__tests__/node-runtime.test.js` (real-Node child processes: server Web Storage semantics, zustand `persist` for every installed copy, wagmi SSR config, sharp AVIF/WebP, native ws addons, esbuild, @parcel/watcher, unrs-resolver, wagmi codegen config), `src/__tests__/server-runtime.test.ts` (proxy middleware, `/sw.js` route handler, robots, sitemap under Jest's node environment), `src/contexts/__tests__/ThemeContext.test.tsx` (storage unavailable/throwing), and `tests/runtime.spec.ts` (security headers, `/sw.js`, robots/sitemap, prerendered blog posts, 404 handling and immutable static caching against `next start`).
- `Docker Images` workflow builds `config/Dockerfile.unit` and `config/Dockerfile.test` and runs Jest / Playwright inside them whenever `.nvmrc`, a Dockerfile or a compose file changes. CI Fast uses setup-node and never exercised these images.

### Fixed
- Mobile layout (390 px): blog post CSS selectors are `:global` so the image max-width and the TOC hide apply (#565); `/profile` main uses `border-box` so it no longer overflows by 32 px (#566); Labs pages use `width: 100%` instead of `100vw`, removing the 8 px sideways scroll (#567).
- `/3d` mounts the Spline runtime on its public scene again (a placeholder had replaced the mount in d8766c3), inside its framed panel (#568).
- Blog posts: the encoding pass had replaced em dashes, arrows, tree characters and check/cross marks in 7 posts with a `|--` tree prefix, a pipe followed by four spaces, and `[OK]` markers; restored from the clean copies in history, plus links unwrapped inside code samples. A unit test rejects a `|--` tree prefix followed by a space, and `[OK]`, in post content (#569).
- Home page at 1440×900: the `.home-main` grid no longer clips the project cards; short viewports scroll (#572).
- Docs: README and METRICS now reflect the Node 26.11.1 pin and the Playwright image's actual bundled Node (v24.21.0, not 24.20.0).
- Every page declared `<link rel="canonical" href="https://nitsuah.io">` (a root-layout `alternates.canonical` inherited by all routes), telling search engines each page, including every blog post, was a duplicate of the homepage.
- Site-wide `og:image`/`twitter:image` pointed at `/social-preview.svg`, which doesn't exist (404), so shared links had no preview image.
- Netlify CSP blocked Reown/WalletConnect AppKit's `api.web3modal.org` on every page; `connect-src` now allows `https://*.web3modal.org`.
- All 19 non-blog pages shared one title and description; nested pages (Labs, blog posts) dropped the site-name suffix.
- `robots.txt` advertised a nonexistent `/sitemap-index.xml`; the sitemap listed `noindex` WIP Labs pages; `/blogs` and `/clients` redirected with 307 instead of a permanent 308.
- Accessibility (axe WCAG 2.1 A/AA + best-practice, every page): resume dates/durations (2.3–2.5:1), blog and client category pills and the blog CTA button now meet 4.5:1; skip-link and main navs have distinct labels; the resume header no longer declares a second `banner`; `/about` has an `<h1>`; project/client card titles no longer skip a heading level; code blocks are keyboard-focusable; WIP Labs nav items are plain text instead of focusable `href="#"` links.
- Blog posts: about 50 relative "Code References" links (e.g. `../Dockerfile`) resolved to `https://nitsuah.io/...` 404s; they now link only files verified to exist in the real repos. Removed unfilled template text ("Summarize the main points of the article", stub "Conclusion" sections), an orphan link list, off-topic boilerplate "Further Reading" links, missing images (`monorepo.png`, `nextjs.png`) and screenshots reused from other projects. Fixed dead links to `nitsuah/ecs-patterns`, `nitsuah/motor-pool` (now `agent-board`) and `nitsuah/nitsuah-io` (now `Nitsuah-Labs/nitsuah-io`).
- zustand `persist` stores threw on the server under Node 25+ (zustand <5.0.14, pulled in by `@wagmi/core` and `@base-org/account`); a `zustand: 5.0.15` override dedupes every copy to a fixed release, which also removes the `localStorage` ExperimentalWarning from builds.
- `lighthouse-check` never audited anything: `lhci autorun` couldn't find `config/lighthouserc.json` and exited before collecting (hidden by `continue-on-error`), and lhci 0.12's Lighthouse 10 scored accessibility as null because its axe-core can't parse CSS `color(srgb …)`. The step now passes `--config` and uses lhci 0.15 (Lighthouse 12.6); a local run on Node 26 scored performance 0.75 (warn threshold 0.85), and accessibility, best-practices and SEO 1.0.
- CI's `build-files` artifact never uploaded (`upload-artifact@v4` skips the `.next` dot-directory by default), so `lighthouse-check` always rebuilt instead of auditing the tested build; `include-hidden-files: true` fixes it.
- Playwright Docker image (`config/Dockerfile.test`, `mcr.microsoft.com/playwright`) was pinned to `v1.62.1-noble` while `@playwright/test` had moved to `1.63.0`; realigned both to `1.63.0` and added Dependabot grouping (npm `@playwright/*` bumps together; Docker image auto-updates ignored) so future upgrades land in lockstep by construction, not convention.

### Changed
- CI: the ESLint step no longer fails silently under `continue-on-error`; it now posts an explicit "ESLint skipped" warning until `eslint-config-next`/`typescript-eslint` support TypeScript 7 (tracked in docs/TASKS.md).
- Agent instructions (`.github/copilot-instructions.md`) now require closing tracked work in the same PR: update `docs/TASKS.md`, `docs/ROADMAP.md` and this changelog before the last push, and confirm `git diff origin/main...HEAD --stat` includes them before merge; added `.github/pull_request_template.md` with a "Closes TASKS item(s)" checklist.
- `package.json` `engines.node` drops end-of-life Node 20 (`^22.13.0 || >=24`); `check:node-lockstep` now also fails if `.nvmrc` falls outside it.
- Whole stack moved from Node 22 to Node 26.10.0 in one step, with `.nvmrc` as the single source of truth: unit and E2E Docker images, dev compose, husky hooks, Netlify, and CI (setup-node now reads `.nvmrc`). `config/Dockerfile.test` overlays Node 26 onto the Playwright image, which otherwise ships its own Node 24. CI keeps a temporary `22.x` comparison leg while 26 soaks.
- Labs contracts' chain config migrated from the shut-down Mumbai testnet to Amoy (`polygonAmoy`, chain id 80002, explorer/OpenSea links, copy) (#519). The contracts themselves still need redeploying to Amoy — tracked in TASKS.md.
- In-app "New Blog Post" form and localStorage drafts removed; posts are file-sourced from `src/data/blogs.json` (#526).
- `@splinetool/runtime` 2.0.56 with the Dependabot ignore removed (#524, #530); dotenv 18 (#528); grouped minor/patch bumps (#512, #518, #520, #525, #529).
- Planning docs reset for 2027 (`pmo-ff`): all open 2026 Q2–Q4 items (none shipped) carried into a 2027 Q1 triage pool, `motor-pool` renamed to `agent-board`, "Planned:" placeholders removed from this changelog, breadcrumb navigation + README docs index added.
- TASKS.md updated with Q2 P1/P2 tasks for bento grid, AI chat, analytics, and design refresh.
- FEATURES.md extended with Planned Capabilities section (AI, analytics, PWA, cross-repo integrations, on-chain resume).
- Top-level docs consolidated under `docs/`, with completed handoffs and resolved trackers moved to `docs/archive/`.

### Fixed
- `npm run test:e2e:docker` (`config/docker-compose.test.yml`) was missing `--config config/playwright.config.ts` on its `playwright test` command, so it silently fell back to zero-config test discovery and crashed on the Jest files under `src/**/__tests__/` (`ReferenceError: describe is not defined`). Found while refreshing `docs/METRICS.md`.

### Verified (2026-09-01)
- Audited Q2 roadmap items against the codebase: none have shipped yet (AI chat, bento grid, Mumbai→Amoy migration, kryptos/skyview widgets, `docs/API.md`). They remain open in `docs/TASKS.md`.
- `docs/INTEGRATIONS.md` was already complete (shipped alongside 0.3.0) but still listed as an open task — removed the stale duplicate.
- Playwright Docker image and `@playwright/test` remain in lockstep (`v1.62.1`).
- Re-ran the full test suite in Docker: Jest 214/214 passing (97.21% stmt coverage, up from 213/98%); Playwright 11/20 passing with 9 intentionally skipped (wallet-connection tests, gated pending a local wallet mock). `docs/METRICS.md`'s previously published "Resume Tests" and "Visual Tests" rows no longer correspond to any spec file in the repo and were removed.

### Security
- Patched high-severity `sharp` and `js-yaml` CVEs (#522).


## [0.3.0] - 2026-04-03

### Added
- Dark mode toggle UI in header with localStorage persistence and hydration-safe rendering.
- Docker test infrastructure with production build strategy for CI/local parity.
- Split Playwright CI strategy: required `CI Fast` and scheduled `Playwright Nightly`.
- Cross-repo integration map (`docs/INTEGRATIONS.md`) documenting planned connections to bb-mcp, kryptos, skyview, motor-pool, farm, and darkmoon.

### Changed
- Playwright Docker image coordinated with npm `@playwright/test` version.
- Centralized configuration under `config/` directory.
- Comprehensive `.dockerignore` for optimized Docker context.

### Fixed
- Hydration mismatch in theme toggle prevented by mounted-state guard.
- Visual regression baselines regenerated to match production build output.

## [0.2.0] - 2025-12-15

### Added
- Web3 integration: wagmi v2, viem v2, ConnectKit wallet connector.
- Multi-chain support: Ethereum mainnet, Polygon, Sepolia.
- Labs section: ENS domain registration, NFT minting, token staking, DAO governance, AI oracle.
- Accessibility: WCAG 2.1 AA compliance with axe-core automated checks.
- Playwright E2E and visual regression test suite (59 tests).
- Resume PDF mode with print-optimized layout.

### Changed
- CSS architecture migrated to CSS custom properties design token system.
- Dark mode theme system with full token coverage.

## [0.1.0] - 2025-09-01

### Added
- Project initialization with Next.js 16 App Router and TypeScript.
- Initial portfolio structure: home, projects, crypto, resume, about pages.
- Spline 3D hero scene integration.
- Jest unit test suite (213 tests, 98% coverage).
- GitHub Actions CI pipeline (build, lint, typecheck, tests).
- Netlify deployment with deploy previews.

[Unreleased]: https://github.com/Nitsuah-Labs/nitsuah-io/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/Nitsuah-Labs/nitsuah-io/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/Nitsuah-Labs/nitsuah-io/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/Nitsuah-Labs/nitsuah-io/releases/tag/v0.1.0
- Added AI chat widget via bb-mcp [P1]
