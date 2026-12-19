---
up: "[[repos/vhs]]"
title: "vhs · CHANGELOG"
source: https://github.com/nitsuah/vhs/blob/main/docs/CHANGELOG.md
kind: repo-doc
repo: vhs
---

# Changelog

> 🧭 [vhs](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · **Changelog** · [Metrics](./METRICS.md) <!-- nav -->

All notable changes to this project are documented here.

## [Unreleased]
- Fix: accented and non-ASCII letters in titles (e.g. `Amélie`, `Léon`, `Pokémon`, `臥虎藏龍`) are no longer replaced with spaces before OMDb/TMDb lookup; they normalize to their lowercase Unicode form instead.
- Refactor (no behaviour change): move the fill-proposal rendering and handlers out of `public/js/review.js` into `public/js/modules/fill-proposals.js` (lines moved unchanged); the Fill Review UI and journey suites pass locally on the split (refs #279).
- Refactor (no behaviour change): move the pure barcode image helpers out of `public/js/camera.js` into `public/js/modules/barcode-image.js` (lines moved unchanged); the Fill Review UI and journey suites pass locally on the split (refs #279).

- Revert the review.js and camera.js module splits (#329, #330); they broke the Fill Review UI and Visual docs runs on main. The splits return once those suites pass.
- Security: `/api/trailer` and `/api/streaming` stay public (read-only and shared views need them) but are hardened. They take only a public title, so no collection data is reachable. The title must be 1 to 200 characters of letters, numbers and common punctuation, otherwise 400. Each route has its own per-IP limit (trailer 30/min, streaming 10/min) that answers a JSON 429 with `Retry-After`. Results are cached in memory by normalized title (6 hours for hits, 10 minutes for no match, 1 minute for upstream failures), identical in-flight requests share one upstream call, and hits carry `Cache-Control: public, max-age`. Streaming failures answer a generic 502 instead of the raw error message. The trailer and detail views show a wait message on 429; streaming shows its own, since it has a tighter budget and Detail calls it without a trailer. An upstream outage (every streaming platform failing) answers 502 and a partial outage is served `no-store`, both cached for only a minute, so recovery shows up quickly. The views send saved titles with unsupported characters turned into spaces, so titles with brackets still find trailers. Docker Compose pins the tunnel's cloudflared to a fixed address and trusts `X-Forwarded-For` only from it (`TRUST_PROXY`), so tunnelled visitors get their own per-IP budgets instead of sharing one.
- CI: pin every GitHub Action in `.github/workflows` to a commit SHA (tag kept as a comment) and add a 7-day Dependabot cooldown for the github-actions ecosystem, clearing the weekly scan findings for those files.
- Scan hygiene: log calls in `worker.js` and `streaming.js` use constant format strings, the generic-title check in `string-utils.js` uses a fixed regex, and the three remaining static-scan findings carry a documented inline suppression. No behaviour change.
- Security: `/api/lookup` and `/api/lookup/barcode/:code` (which spend the server's OMDB/TMDB keys and Ollama compute) now have their own 20 requests/minute limit, counted per signed-in user (per client IP in open mode, `AUTH_DISABLED=1`, where there is no user). Bugbash 2026-12-13 re-verified that the auth fail-closed, Ollama proxy allowlist, tape/queue owner scoping and loopback-only compose fixes are already on main.
- Deploy: remove a stray line from `public/_headers` that made Cloudflare reject every Worker upload.
- Security: `/api/fetch-image` now checks and fetches the same parsed URL, refuses private addresses again at connect time, and answers 403 instead of crashing when an allowlisted host does not resolve.
- Pages: pin the showcase `expand.js` script to an immutable commit with a subresource integrity hash.
- Refactor (no behaviour change): split `src/server.js` so it only sets up the app and registers routes, with handlers in `src/modules/routes/` and startup in `src/modules/boot.js`; split `public/js/ui.js` into `public/js/ui/`; split `tests/server.test.js` by area. `npm run lint` now covers the new files (refs #279).

- Added a deterministic `pickRandomTape()` helper that excludes all tapes sharing the previous title and supports injected randomness for tests. — 2026-09-11 → 2026-11-19

- CI: add pull-request, weekly, and manual Semgrep and Gitleaks scans through the pinned shared security workflow.

- Added: the tape detail view shows the same streaming links as the trailer view (#297).

- Added: `GET /api/streaming?title=` looks for free copies of a title on Tubi, YouTube, Vimeo and Dailymotion. The trailer view shows them as links (#294).

- Security: override ws to ^8.23.0 (pinned older by the Cloudflare deploy tooling, GHSA-37g9-w4hg-h9qr).
- CI: nightly journeys pin moved to nitsuah/.github#472: if the report upload fails, no issues are filed or closed.

- CI: nightly journeys use the shared kit revision that runs tests and issue filing in separate jobs (nitsuah/.github#466). The bot publishing step fails on real git errors and refuses executable files.

- CI: nightly journeys call a pinned shared workflow, and pull request runs use a read-only job. Also, visual docs are generated by a read-only job; a separate job opens the bot PR with a SHA-pinned action.

### Tests

- Artwork links: browser acceptance tests for safe candidate rendering, photo preservation on use/clear, and persistence after reload (#259, #260, #261; refs #85).

### Fixed

- **Setup docs (#256):** the Pages site now gives the Google OAuth setup steps, and describes local single-user open mode and when `AUTH_DISABLED` is ignored.
- **Fixed:** unknown page addresses answer a real 404 page (the app and `/c/<id>` share links are unchanged), and the signed-out phone header shows a **Sign in** text button instead of a lock icon (#244).
- **GitHub Pages (#243):** links to the live site, adds screenshots, corrects the AI, database and hosting setup text, and on phones keeps **Run it**, wraps the command block and adds a Copy button; adds a skip link and `<main>`.
- **Live site review (#244):** the signed-out landing card is now visible and has a 3-step quick start with example entries; empty and no-match collections say so and offer **Add Manually** or **Clear filters**; exports are disabled with no tapes; signed out, the app no longer calls signed-in endpoints. Capture shows a sign-in notice, a labelled **Upload a photo** button and the active mode name. Every popup is a labelled dialog that Esc closes. Self-hosting settings collapse on hosted sites, Help leads with the capture flow on touch, phone tab labels stay visible, dim text meets 4.5:1, icon controls have names, and sound files load on first use.

### Changed

- **Local Docker Compose:** the public Cloudflare tunnel is now opt-in (`--profile tunnel`, set up sign-in first). Ports listen on `127.0.0.1` by default (`BIND_ADDR=0.0.0.0` for LAN phone access), Ollama keeps its default origins, and `POSTGRES_PASSWORD` comes from `.env`. Start with `docker compose --env-file .env -f config/docker-compose.yml up -d --build`; an existing database volume keeps its original password.

### Security

- **Changed:** `/api/ollama` now requires sign-in and forwards only the model-listing, generate and chat endpoints. Protected routes answer 503 when OAuth is not configured, unless `AUTH_DISABLED=1` opts in to open single-user mode for local use. JSON bodies default to a 1 MB limit (5 MB for tapes, 15 MB for photo uploads, authenticated before parsing). `/api/vision/backends` requires sign-in; `/api/trailer` stays public.

### Added

- **Per-user daily limits:** each signed-in user gets 20 Workers AI photo scans (`USER_DAILY_SCAN_CAP`) and 200 lookups (`USER_DAILY_LOOKUP_CAP`: title, barcode, Fill and valuation) per UTC day, so one account cannot use up the shared allowances. A photo over the scan limit is saved for manual review; a lookup over the limit answers 429 with the reset time. Local single-user mode is not limited.
- **Added:** `Deploy` workflow: every push to `main` runs the unit tests, then `wrangler deploy` and a `/api/health` smoke check, so merged changes reach vhs.nitsuah.io without a manual deploy.
- Unit tests for `GET /api/health` status codes, database failure, and optional Ollama and Workers AI reporting, with all dependencies mocked (#230).
- Unit tests for `ensureCerts` reuse and generation, with fs and openssl mocked (#225).
- Unit tests for retry behavior, ID generators, and activity-log buffering/SSE clients (#219).
- **Added:** Fill proposals now return separate candidates: provider fields (`title`, `year`, `label`, `imdb_id`) from OMDb/TMDb as `verified`, and AI-guessed fields (`format`, `value_low`, `value_high`) from Ollama as `low` confidence. Provider `year` takes precedence over AI `year` when both present. Fixes source misattribution that allowed low-confidence AI values to be bulk-accepted (#231).
- **Added:** Tests for `json-parser.js` and `http-errors.js` modules covering balanced extraction, escape handling, invalid/partial input, null/undefined safety, and first-structure-only behavior (#218).
- **Added:** Fill review now flags selected tapes that have no cover or spine art (no local photo and no saved link) and offers an on-demand **Find artwork** search on the card, reusing the licensed Commons search. **Use link** saves only the link, license and attribution; local photos are never touched, and a failed save leaves the tape unchanged (#85).
- **Added:** Settings → Scan backend selector driven by the new `GET /api/vision/backends` (Workers AI availability + free scans left today, Ollama reachability + pulled models, manual review). Unavailable options are disabled with the reason, Auto picks the best available, and the choice is stored on the job (migration `010_upload_job_backend.sql`) so the worker uses it. The header badge and System Health now show Workers AI.
- **Added:** Cloudflare Workers AI tape/cover recognition (`@cf/meta/llama-3.2-11b-vision-instruct`) as the default vision backend on vhs.nitsuah.io, with a 200-scan/day cap so usage stays inside the free 10,000 neuron allocation. Caps and Workers AI errors queue the photo for manual review, or fall back to Ollama when it is configured. Local Docker still defaults to Ollama. Migration `009_vision_daily_usage.sql`.
- **Added:** On-demand cover/spine artwork search in the tape detail modal, storing source/license/attribution metadata independently of local photos (#169).
- **Added:** Signed-out landing card shown when OAuth is enabled but no user is signed in — one-line pitch and **Sign in with Google** button (#213).

### Fixed

- **Fixed:** unknown `/api/*` paths answer JSON `404 {"error":"Not found"}`, and a known path with the wrong method answers JSON `405 {"error":"Method not allowed"}` with an `Allow` header, instead of an HTML error page (#202, #197).
- **Fixed:** `/api/health` reports Ollama as "not configured" (no model list) on deployments without OLLAMA_UPSTREAM.
- **test:** the review journey checks that confirmed tapes appear in the Collection (19 cards) again (#79).
- **Fixed:** signed-out home no longer calls the job, review and Ollama endpoints.
- **Fixed:** Server-side scans never ran: `POST /api/jobs` inserted into columns that don't exist (`image`, `barcode`, no `updated_at`), and on Cloudflare Workers nothing ever called `processJobs()`. Jobs now insert into `image_data`/`thumb`, and each `/api/jobs*` request kicks one claim-safe job pass via `ctx.waitUntil`.
- **Fixed:** Serialize tape writes per ID so concurrent artwork and photo updates cannot overwrite one another; failed artwork saves leave shared inventory unchanged.
- **Fixed:** Responses now send `Strict-Transport-Security: max-age=31536000; includeSubDomains` and `X-Content-Type-Options: nosniff` on every API and HTML response (#203).

### Changed

- **Changed:** `/api/health` now reports the active vision backend, Workers AI binding status, and today's scan count against the daily cap, while keeping the existing `ollama` fields.
- **Changed:** The scan queue (`/api/jobs*`, `/api/review*`, `/api/fill/proposals`, `/api/analytics/outcome`, `/api/system`) is scoped to the signed-in user when Google auth is enabled; migration `008_queue_ownership.sql` adds `owner_id` to the queue tables, and the worker carries it onto review items. Unchanged when auth is disabled.
- **Changed:** Protected API routes require sign-in whenever Google auth is enabled, independent of `NODE_ENV`.
- **Changed:** The `Dockerfile` is now multi-stage. The default (`prod`) image installs runtime dependencies only (`npm ci --omit=dev`) and leaves out tests and lint/test config; run the test suite with `docker build --target test -t vhs-test . && docker run --rm -e NODE_ENV=test vhs-test npx jest --coverage`.
- **Changed:** `repo-health` workflow pins the shared kit to `nitsuah/.github@a0df883` (kit lockfile now has msgpack 1.2.4, urllib3 2.8.0, certifi 2026.10.23). Adds `tests/glob-graph.test.js`, a nested `**/*.js` glob regression that also guards the minimatch >= 11.0.1 floor (#160, #153).

- **Changed:** Playwright 1.65.0: `@playwright/test`, the Journeys image and `config/Dockerfile.playwright` now use the same version (`v1.65.0-noble`), which fixes the nightly Journeys run that could not start Chromium (#161). The jest `glob` override moves to `^14.0.6` (GHSA-3g3m-2fjr-6pw4).
- **Changed:** `netlify.toml` gains a production-only `ignore` command, so a push to `main` deploys only when something outside docs, tests, CI config or promo assets changed. Each production deploy costs 15 Netlify credits, and docs/test-only merges no longer spend them. Deploy previews are unaffected, and a missing `CACHED_COMMIT_REF` makes the check fail open so the build still runs.
- Google sign-in no longer requests `access_type=offline`: the app never stores a refresh token (sign-in only, scopes `openid email profile`), so the flag was unused. `.env.example` now documents the Google auth, JWT, legacy-owner, and external API (TMDb, OMDb, eBay) variables.

- README phone-camera setup: the iOS steps now include turning on full trust (Settings → General → About → Certificate Trust Settings); installing the profile alone doesn't make iOS trust the local CA for HTTPS.
- Launch-video sources moved from `docs/brag/` to `promo/brag-20s/` (the showcase standard keeps spot sources in `promo/<spot>/`); README commands and `promo/spots.json` point at the new folder.
- Collection toolbar stays on one row on phones; the search box shrinks instead of pushing Export to a second row (#78).
- Long-press trailer and held-card Easter eggs now work on read-only shared collections; opening, selecting and editing stay blocked (#86).

### Fixed

- Removing a photo from a title now asks for confirmation first (#84).
- Collection count and value range show again; `window.quickFilter` restored (#77).
- Confirmed review tapes now show in the Collection immediately: switching tabs calls `renderInv()` (#79).

### Added

- Showcase board: `promo/spots.json` links 8 more visible features to their existing screenshots (`docs/screenshots/<feature-id>.png`) and marks 7 non-visual entries `visual: none` (TLS plumbing, the Pages site, env-var migration, the For-Sale CSV variant, Jest, Playwright and CI). Linked 6/47 → 14/40; the remaining visible gaps need captures.
- **Nightly journeys** (`tests/journeys/`, `.github/workflows/journeys.yml`): four journeys (browse and search the shelf, open a tape and the export menu, confirm AI review cards, phone menu) against a fictional demo collection (`promo/demo-seed.js`, the launch video's tapes) with every API call mocked (`promo/demo-mocks.js`), a frozen clock and a seeded `Math.random`. Soaked 36/36 runs at 0 px noise; `maxDiffPixels: 20` (one changed letter is 137 px). The one-time review pass filed #77, #78 and #79.
- **Visual docs CI** (`.github/workflows/visual-docs.yml`): the journeys write `docs/screenshots/<feature-id>.png` (11 features), `docs/diagrams/` holds architecture, capture-flow and job-lifecycle Mermaid sources, and the README's visual-docs block embeds both. Changes arrive as a `bot/visual-docs` PR.
- **Vertical short `brag-20s-vert`** (1080×1920, 20 s, narrated with burned-in captions) for Shorts/Reels/TikTok, built by `promo/brag-20s-vert/build.sh` around the locked `brag-20s` (read-only); published as `site/brag-vert.mp4` in a new "20-second short" section of the Pages site.
- The launch video `brag-20s` (also the hero reel) is **locked** in `promo/spots.json`. `/promo` never re-renders or replaces it. The new `showcase-locked` check fails any PR that changes its sources, `site/brag.mp4` or its poster.
- Visual showcase ([standard](https://github.com/nitsuah/.github/blob/main/showcase/STANDARD.md)): `promo/spots.json` lists every shipped FEATURES.md entry and links the existing launch video(s) to the features they show (screenshot links get filled in as screenshot CI lands); the Pages site loads the shared expand kit (click-to-expand images, fullscreen button on videos).
- **Launch video v2 + landing page refresh**: new 1080p 20s `site/brag.mp4` (shelf cold open that zooms into the Capture view → three five-spine snaps → AI review with ✓ All → collection table with Export menu → StacksUp outro), UI shown large enough to read, synthesized in-key soundtrack. The FBI-warning cold open and the page's FBI band are gone; the band is replaced by a shelf-of-spines strip. Video sources now live in `docs/brag/` (composition, frame capture, audio synth, rebuild steps) instead of gitignored `brag-output*/`. Supersedes #67 and #68.
- **GitHub Pages landing site** (`site/`, deployed by `.github/workflows/pages.yml` on pushes to `main` that touch `site/**`): one-page tour of VHS Box with an embedded 20s launch video (FBI-warning cold open → capture → AI review → collection), how-it-works, shipped features, easter eggs, and Docker quickstart. `brag-output*/` build output is gitignored.
- **Collection UX overhaul + local AI discovery + metadata audit tool** (#55): Collections → Stacks default view, unified multi-select, sortable/resizable columns, Add Photo + crop fixes, Ollama auto-probe and "Find Local AI" for OpenAI-compatible backends, `scripts/audit-metadata.js` (dry-run by default).
- `tmdbLookup` test coverage; coverage thresholds restored (#59). CI and Netlify deploy badges in README (#61).

### Changed

- Agent instructions (`.github/copilot-instructions.md`) now require closing tracked work in the same PR: update `docs/TASKS.md`, `docs/ROADMAP.md` and this changelog before the last push, and confirm `git diff origin/main...HEAD --stat` includes them before merge; added `.github/pull_request_template.md` with a "Closes TASKS item(s)" checklist.
- Collection middle bar reordered; sign-in moved next to the AI detection button (#57).
- METRICS: coverage baseline + Docker refreshes (#56, #58, #60).
- Planning docs reset for 2027 (`pmo-ff`): completed Phases 1 & 3 condensed into FEATURES/CHANGELOG, Phase 2 open work and the triaged CV items carried into 2027 Q1, breadcrumb navigation + README docs index added.

### Fixed

- **Fixed:** the production `ignore` command now returns 1 (build) when `CACHED_COMMIT_REF` or `COMMIT_REF` is empty, and quotes both. Unquoted, an empty `CACHED_COMMIT_REF` made the shell drop the argument, so `git diff --quiet` compared a commit to the working tree and could exit 0, skipping a production deploy instead of failing open.
- Mobile export menu and activity-log SSE endpoint dead wiring (#54).

## [Unreleased] — 2026 roadmap completion + docs refresh

### Fixed

- **`worker.js` `OLLAMA` ReferenceError** — a log line referenced an undefined `OLLAMA` variable, throwing on every pending job and silently aborting the AI scan pipeline before it ever called Ollama (caught by the outer try/catch, logged only as a generic "Worker error"). Found via new test coverage, not by manual QA — the failure mode left no obvious symptom besides scans never completing.
- **Raw `err.message` leaked to API clients** — `tapes.js`, `jobs.js`, `server.js`, and the two remaining DB paths in `valuate.js` returned PostgreSQL error text directly to callers. All now go through a shared `serverError()` helper (`src/modules/http-errors.js`) that logs server-side and returns a fixed message.
- **`/api/logs` unauthenticated** — gated with `requireAuth` (no-op in single-user mode).
- **Docker/config coverage mismatch** — Dockerfile now copies `jest.config.js`, so `docker run … npx jest --coverage` honors `collectCoverageFrom`/`coverageThreshold` instead of silently measuring the whole tree ungated.
- **`/api/logs/stream` vs `/api/logs` mismatch** (2026-09-11) — `public/js/ui.js` now opens `new EventSource('/api/logs')`, matching the server's single route, which already branches on the `Accept: text/event-stream` header `EventSource` sends automatically; the live log panel now receives real SSE events instead of silently hitting the SPA catch-all.
- **Mobile export menu wiring was dead** (2026-09-11) — added the missing "Data" section to the `#hbr-drawer` markup (add/fill/revalidate/import/export buttons and the export sub-menu) so the already-written click handlers and CSS in `public/js/ui.js` had elements to bind to; also synced the AI-availability visibility toggle and export dropdown parity for the new mobile ids.

### Removed

- **Dead code in `routes/system.js`** — `healthHandler`/`caCertHandler` were unused duplicates of `routes/health.js` and the inline `/api/ca-cert` handler in `server.js`.

### Added

- **Sell Drafts (eBay/Mercari) export** — one-command draft template generator for `for_sale` tapes; copy-ready title, condition-aware description, suggested price, tags, and notes per tape.
- `tests/worker.test.js`, `tests/auth.test.js` — previously untested modules (44%/34% line coverage) now at 100%.

### Docs

- Corrected several `docs/TASKS.md` Tech Debt items that were already fixed on `main` but never marked done (state.js setters, circular imports, crop-overlay.js ESM, list-view.js listeners/imports, wall-view.js selection styling, string-utils.js tag stripping) — re-verified against current source rather than re-implemented.
- Flagged two new findings for follow-up: orphaned `routes/jobs.js`/`routes/lookup.js` (never `require()`d — excluded from coverage scope, not yet deleted), and an `/api/logs/stream` vs. `/api/logs` client/server path mismatch.
- Added a `2027` section to `docs/ROADMAP.md` for CV/GPU-heavy work (multi-tape detection, auto-crop thumbnails, GPU performance tuning) triaged out of this pass as needing real model/hardware work.
- `docs/METRICS.md` rewritten with freshly measured numbers (85.4% whole-tree line coverage, 231 tests, 8 suites) rather than carried-forward figures.

---

## [Unreleased] — security-and-auth-hardening (PR #41)

### Added

- **Google OAuth CSRF state validation** — `randomUUID()` state cookie generated on `/auth/google`, verified in callback; mismatches redirect to `/?auth=error`
- **JWT_SECRET startup guard** — server refuses to start when auth is enabled but `JWT_SECRET` is empty
- **Migration 006** — drops the `UNIQUE` constraint on `users.email`; prevents login failure when two Google accounts share the same email address
- **Shared `flashInvRow`** — moved from duplicate per-module copies into `utils.js`
- **SSE connection close** — log panel ✕ button now closes the EventSource connection to prevent a resource leak
- **Object URL cleanup** — `dl()` in `utils.js` revokes the blob URL after 100 ms via `setTimeout`
- **Write-gate UI** — Add and Import buttons are hidden when auth is enabled but the user is not logged in; restored on sign-in
- **Drawer: backdrop click + Escape** — hamburger drawer now closes on backdrop click (exposed `closeDrawer` on `window`) and via the Escape key

### Fixed

- **`nextId()` overflow** — old regex `/^VHS-\d{4}$/` excluded IDs ≥ VHS-10000, causing `Math.max(...[])` = `-Infinity`; fixed with `/^VHS-(\d+)$/` and `ids.length ? Math.max(...ids) : 0` fallback
- **`toggle()` non-OK response** — share toggle now checks `r.ok` and reverts the optimistic UI update on server error
- **CSV formula injection** — `csvCell()` helper prefixes values starting with `=`, `+`, `-`, `@` with a tab character
- **`escHtml` single quotes** — added `&#39;` replacement so attribute injection via `'` is blocked
- **`tapesDeleteHandler` 404** — returns 404 instead of 200 when `rowCount === 0` (tape not found)
- **OAuth redirect validation** — `PUT /api/auth/share` now rejects non-boolean `collection_public` with 400
- **ESLint false positives** — added `tests_playwright/**` override with `browser: true` env and explicit globals

### Security (CodeQL)

- Added inline `// codeql[js/clear-text-storage-of-sensitive-data]` suppression on `setAuthCookie` — JWT is in an HttpOnly cookie, not plaintext
- Added inline `// codeql[js/missing-csrf-middleware]` — SameSite=lax on `vhs_token` provides CSRF protection
- Added inline `// codeql[js/missing-rate-limiting]` — all routes carry per-route limiters

---

## [Unreleased] — tech-debt/coderabbit-pr36-fixes (PR #40)

### Fixed

#### Security

- **XSS in wall-view print exports** — all inventory-derived fields (`id`, `title`, `year`, `label`, `condition`, `value_low`, `value_high`, `tags`) are now HTML-escaped before interpolation into `document.write` print windows (`exp-print`, `exp-tags`)
- **XSS in wall-view card rendering** — `data-id` and `src` attributes now pass through `esc()` before injection into `innerHTML` in all three wall modes (cover, spine, stack)
- **Ollama proxy POST body** — added `fixRequestBody` to the proxy `on.proxyReq` hook (http-proxy-middleware v2 API) so POST bodies consumed by `express.json()` are correctly forwarded to Ollama
- **SPA catch-all rate limit** — registered `app.use('/', limiter)` before the static, proxy, and SPA catch-all routes so all handlers share a single rate-limit pass with no double-counting

#### Data integrity

- **Bulk-delete count** — saved `ids.size` before `getSelectedIds().clear()` so the toast reports the actual number deleted instead of always 0
- **Long-press crop target** — `_lpStart` now calls `setSelectedId(_lpId)` before `openCropOverlay('face')` so the crop is applied to the long-pressed row
- **`isNewTape` state bypass** — Escape-key detail-close handler now calls `setIsNewTape(false)` (module setter) instead of writing `window.isNewTape = false` directly
- **Retry handler HTTP status** — retry button now checks `response.ok` before advancing card to `'processing'`; non-2xx responses fall through to the existing catch/toast path
- **JSON export/import round-trip** — JSON export now includes `value_low`, `value_high`, `imdb_id`, `photos`, `photo_thumbnail`, `photo_face`, `photo_spine`, `photo_crop`; import rec now preserves `imdb_id` and `photo_crop`

#### Tests

- **`normalizeTitleForLookup` regression suite** — added 12 Jest test cases (14 assertions) covering every `STANDALONE_EXCLUDE` term (`movie`, `film`, `title`, `video`, `tape`) for both standalone-preserve and parenthesized-strip behavior

---

## [Unreleased] — feat/vhs-scanner-v2

### Added

#### Storage & Backend

- **Neon PostgreSQL backend** — Node.js/Express server replaces nginx; REST CRUD at `/api/tapes`; Ollama proxy at `/api/ollama`; auto-creates schema on startup
- **DB health dot** — live green/red indicator next to tape count; red dot retries connection on click
- **Photo compression** — `compressImage()` resizes to max 1200px at JPEG 0.75 before storing in Neon JSONB

#### Capture & Scanning

- **Capture queue** — Space stages webcam frames as thumbnails; Enter sends all to AI at once
- **Barcode scanner** — multi-pass canvas preprocessing (grayscale/contrast, adaptive threshold, sharpen+threshold), ZXing `TRY_HARDER`, HD 1920×1080 stream request, tight horizontal targeting band
- **Torch toggle** — manual flashlight control when device supports it
- **Snap button** — single-frame decode for barcode or photo
- **UPC/barcode database lookup** — UPCitemdb.com auto-fills title on barcode scan

#### Collection Management

- **Quick-add tape** — `+ Add` button / `N` keyboard shortcut; blank form with next VHS-XXXX ID; no photo required
- **Full CRUD** — create, edit, delete with confirm dialog; multi-photo per tape
- **Batch AI metadata fill** — ⚡ Fill Data auto-fills year, label, and estimated value for incomplete tapes via Claude or Ollama
- **Bulk selection** — checkbox multi-select, bulk status change, bulk delete
- **Wanted status** — track tapes you're searching for
- **Sold price tracking** — record actual sale price alongside estimate
- **Tags / genres** — preset genre chips (Horror, SOV, Anime, etc.) plus custom tags

#### Discovery & Filtering

- **Full-text search** — searches title, label, barcode, notes, and tags simultaneously
- **Clickable stats bar** — status and condition chips filter inventory on click
- **Filter bar** — by status, condition, label, tag, year range
- **Sort** — by date, title, value (↑/↓), condition (best→worst, worst→best), ID
- **Sort persistence** — chosen sort saved to localStorage
- **Wall view** — masonry grid of tape thumbnails; clicking opens detail
- **Thumbnails in list view** — 48×34px thumbnail on every list row

#### Exports & Imports

- **CSV export** — full collection with all fields
- **For-sale CSV** — filtered export with eBay condition labels
- **JSON export/import** — full round-trip backup including photos
- **CSV import** — accepts the app's own export format or manual spreadsheets
- **Print price tags** — printable 2.4" dashed-border tags for for-sale tapes
- **Printable HTML list** — clean table sorted by ID with Print button

#### Mobile & Responsive

- **Responsive layout** — `@media (max-width:700px)` stacks panels vertically; camera fixed 280px (160px landscape)
- **Rear camera preference** — `facingMode: 'environment'` on mobile for scanning VHS tapes
- **Permission UX** — contextual `#no-cam-msg` (denied / not found / no API); "📷 Enable Camera" retry button
- **Touch events on crop box** — `touchstart/touchmove/touchend` mirrors mouse drag/resize so crop works on mobile

#### UX

- **Better empty state** — action buttons (Capture / Add Manually / Upload) on first run
- **eBay sold-listings search** — one-click search for comps on any tape
- **🔍 Lookup button** — AI-fills year, label, format, and value from title
- **Duplicate detection** — warns on similar titles when confirming a card
- **IndexedDB migration** — Settings → import any data from the old browser-local version
- **Keyboard shortcuts** — `Space` stage, `Enter` analyze, `N` add tape, `?` help, `Esc` close

#### CI

- Hadolint Dockerfile linting
- Shellcheck for shell scripts
- HTMLHint for `index.html`
- `npm ci --omit=dev` dep-install check
- Docker build smoke test

---

## [0.1.0] — Initial release (main branch)

- Initial tape registry (`data/tapes.json`) with immutable ID scheme (`VHS-XXXX`)
- Project README with data model, repo structure, and design decisions
