---
kind: repo-hub
repo: ats-fill
aliases: [auto-apply-plugin]
---

# auto-apply-plugin

> Reviewed: 2026-11-30

## Overview

"Apply Workspace" — Chrome MV3 extension for local-first AI-assisted job applications. Stores profile locally, detects ATS forms, reads JDs from the page, generates tailored answers via user's own Gemini API key, and requires review before form fill. Zero server, zero subscription.

## Current Goals / Roadmap Focus

**2026 Q1–Q4: complete.** Job-workspace popup redesign, `apply-bot` → "Apply Workspace" rebrand, multi-source job search (16 sources + custom RSS), Google + LinkedIn OAuth profile import, application analytics panel, interview prep mode, and the a11y/axe audit all shipped — see FEATURES.md.

**2027 Q1 (proposed):**
- [ ] OAuth / sign-in for *personalized* job search — blocked on a partner API (LinkedIn job-search API is enterprise-partner-gated; Indeed's public API doesn't personalize per-user)
- [ ] ID.me identity import (split out from the Google/LinkedIn profile-import work; needs its own consent/design pass — KYC-style flow, not standard OIDC)
- [ ] Analytics-informed apply suggestions (surface a one-line nudge on tracker cards from existing analytics aggregation)
- [ ] Response-time accuracy follow-up (backfill or badge pre-`first_response_at` analytics entries as approximate)

## Open P0/P1 Tasks

None open (refreshed 2026-11-30 against the mirrored `docs/TASKS.md`). The CWS token re-mint and weekly token check are done (1.0.3 is the published Store version; the dispatch job passed on `main` 2026-10-15). Open below P1: P2 rework CWS releases so they stop queuing behind review; P2 (new 2026-10-16) opt-in "Full auto" mode that submits only when nothing needs review, plus multiple resume versions; P3 (new 2026-10-16) detect the ATS inside an embedded Greenhouse iframe (readiness card says "No job page" and the tracker logs split rows).


## Blockers

- OAuth job search personalization — LinkedIn's job-search API is partner-gated, Indeed's public API doesn't personalize; scraping/aggregation remains the current path (see 2027 Q1 above)
- Google OAuth redirect-URI mismatch unresolved — `launchWebAuthFlow` produces a `chromiumapp.org` redirect incompatible with the documented Desktop-app Google client type; needs a decision on client type/redirect strategy (`lib/oauth.js:55-57`, `background/service-worker.js:344-346`), flagged by CodeRabbit as a functional-correctness issue (P2, not blocking core autofill)

- **Chrome Web Store publishing (resolved 2026-10-14):** the `invalid_grant` failures from 2026-10-01 were an expired refresh token. It was re-minted with the consent screen in production, the weekly token check passes, and 1.0.3 is the published Store version ([ats-fill#124](https://github.com/nitsuah/ats-fill/pull/124)). Remaining below P1: P2 release-cadence rework so CWS releases stop queuing behind review. The "Store listing assets" `No tests found` failure (P2) was root-caused 2026-10-09 (`workflow_dispatch` re-ran on tag `v1.0.2`, which predates the spec); the job now skips when the tooling is absent, and the item closes after the first post-fix tag run.
- Check it this way: first set `RUN_ID` (from `gh run list -R nitsuah/ats-fill --workflow chrome-release.yml`) and `LISTING_URL=https://chromewebstore.google.com/detail/ats-fill/amofaeopfmaicbiijgjaojenedkkadmn`. Then run `gh run view "$RUN_ID" -R nitsuah/ats-fill --log-failed`, and for the live version `curl -sL "$LISTING_URL" | grep -o 'Version</div><div[^>]*>[^<]*'`. A green run alone doesn't prove the store updated.

## Recent Changes (Unreleased)

- CI: nightly journeys use the shared kit revision that runs tests and issue filing in separate jobs (nitsuah/.github#466). The bot publishing step fails on real git errors and refuses executable files.
- CI: the screenshot gallery is captured by a read-only job; a separate job publishes it on pushes to main.
- **Added:** Tests for the learned-answer memory handlers, staged learned-answer handlers, popup accessible-name helper, tracker CSV export builder, dedicated test files for `detectAts` host rules, `structureResume`/`resumeDisplayName`, and `TRACKER_STATUS_META`/`getTrackingStatusMeta` normalization (#287-289).
- **Added:** Analytics panel now identifies response times estimated from `updated_at` because first-response dates were not recorded yet (#280).
- **Added:** Analytics: `getSourceNudge` in `lib/analytics.js` (pure helper; not shown in the popup yet).
- **Fixed:** Nightly Greenhouse journey flakiness (105 px, Memory badge showing "Empty" instead of "6 saved") — `openPopup` now waits for first load to settle before seeding. 80/80 clean in the pinned image.
- **Fixed:** Accessibility E2E suite now settles CSS transitions before each axe scan, preventing false contrast failures from colour fades after clicks.
- **Fixed:** Journeys workflow now also runs on PRs that touch `popup/**` or `manifest.json`, so a UI change that moves a visual baseline fails on its own PR instead of the next nightly. This was the cause of the reopened `bot:journey` issue #243.

## [1.0.5] - 2026-11-22

### Security
- LinkedIn and Google sign-in use the OAuth access token once for the profile lookup and never store it; a test scans every `chrome.storage` write for both providers (#176).
- OAuth client secrets you enter for LinkedIn and Google are stored encrypted on this device (AES-GCM with a non-exportable browser key); existing values are re-encrypted the next time the popup opens (#176).
- Preview server checks path containment with `path.relative`, answers malformed URLs with 400, and binds to loopback by default (override with `HOST`).
- Answers captured from pages are staged for review and only learned after approval in the Memory section; only fields you edited yourself are captured, and learned answers no longer override profile or settings answers.
- Yes/No button groups only click explicit `type="button"` controls, never submit or untyped buttons.
- Release workflow resolves the tag once from default-branch history, passes the commit between jobs, reads inputs through env vars, and uses least-privilege permissions.
- Gemini API key is sent in the `x-goog-api-key` header instead of the request URL.
- Content-script messages are now allow-listed (was deny-list); only `GENERATE_ANSWERS`, `LOG_APPLICATION`, `SAVE_LEARNED_DEFAULTS`, `GET_FIELD_MAP`, `GET_RESUME_ATTACHMENT`, `ATS_DETECTED` accepted from content scripts; all other types refused unless from extension pages.
- Harden the LinkedIn and Google profile-import sign-in: Google uses PKCE (S256), both flows use single-use state kept in session storage, and access tokens are used once and never stored (#176).
- OAuth state records are now keyed by the state value itself (`oauth_state:${state}`), single-use per attempt, with a 10-minute prune, so overlapping sign-ins no longer invalidate each other (#176).

### Changed
- CI: repo-health shared kit pinned to `nitsuah/.github@a0df883` (was `7d3c243`), which no longer ships the stale `msgpack` advisory row.
- Dependencies: Playwright 1.65.0 (package, Journeys image and the Dockerfile e2e stage move together; Settings journey baselines refreshed for the local-network feeds toggle), jsdom 31.0.1, `@eslint/js` 10 (its new `no-useless-assignment` and `preserve-caught-error` rules are fixed in `lib/`; rethrown errors now carry `cause`).
- Custom job feeds on the local network (localhost, private and link-local IP addresses, single-label names, and `.local`, `.internal`, `.lan`, `.home`, `.corp`, `.intranet`, `.private` names) are refused unless the new **Allow local-network feeds** setting is on (default off). The setting is checked when a feed is added and on every search; with it on, only those hosts may use `http://`. Public feeds must use `https://`.
- Saving the profile or a resume keeps stored custom job sources and the local-network feed setting instead of replacing all settings. A feed whose save fails no longer keeps the site permission that was just granted.
- The local-network check also covers site-local, Teredo and local-use NAT64 IPv6 ranges, and a response with no readable body stream is read only when it declares a size within the cap.
- Feed requests omit cookies, skip the HTTP cache, refuse redirects, time out, stop reading at the size cap and require an XML content type.
- Embedded application frames on another origin now receive answers only when they are an iframe present in the page and belong to the same ATS tenant as that iframe; frames whose tenant cannot be read are skipped.
- The local tracker helper's live (`--live`) mode picks the extension by id (`ATS_FILL_EXTENSION_ID`, a manifest `key`, or an unpacked install of this repo's build), not by manifest name.
- Answer injection from the preview now targets the verified application document and is accepted only from the extension and only in frames that pass the fill guard.
- Page drafts are keyed by a normalised query string (sorted params, tracking params removed); older query-less drafts are shown only on URLs with no non-tracking query; older drafts saved for query URLs are no longer restored.
- Standalone popup navigation collapses at tablet widths (up to 860px) to prevent horizontal overflow.
- Tracker automation without a model: `scripts/tracker/weekly-review.mjs` (read-only weekly review from the CLI) and `scripts/tracker/inbox-sync.mjs` (Gmail REST API with a `gmail.readonly` refresh token, then `cli sync-email --apply`) replace the two model-driven scheduled tasks; setup and Task Scheduler examples in `scripts/tracker/README-automation.md`.
- Chrome Web Store detailed description: describe ATS and job-board support generically (no brand names) after Keyword Spam (Yellow Argon) rejection; record the rejection and listing rule in `CHROMEWEBSTORE.md`.
- GitHub Pages landing page: new `site/privacy.html` presents `docs/PRIVACY.md` (terms, privacy policy, security, data rights) on the site, linked from the footer and the Privacy nav link on that page. The Chrome Web Store listing's Privacy Policy URL is now https://nitsuah.github.io/ats-fill/privacy.html; a unit test fails if the page's document version or date drifts from `docs/PRIVACY.md`.
- GitHub Pages landing page Fill bullets: resume attach is on by default (toggle under Profile); the submit button still stays yours. Replaces the pre-1.0.4 "File uploads … stay yours" line.
- GitHub Pages landing page (`site/index.html`): complete Open Graph / Twitter Card tags (including `og:url`, `twitter:title` / `description` / `image`, and canonical), a 1200×630 `og-share.jpg` share image, and ATS copy aligned with the extension (full fill for Greenhouse, Lever, Ashby, LinkedIn Easy Apply; partial for Workday, iCIMS, Jobvite and others).
- Privacy disclosures (Chrome Web Store listing and `docs/PRIVACY.md`) now state that answers and any attached resume reach the employer's site when you submit an application yourself, including opt-in disability, salary and location answers. The in-app Help & privacy panel says the same.

### Fixed
- Settings, stored-credential and key-spending messages are accepted only from the extension's own pages, and page scripts no longer receive the saved settings. Custom RSS job feeds and the Hackajob sitemap and detail pages go through one bounded fetch: the requested URL and the final URL after redirects must be allowed https hosts (a disallowed final host is refused before its body is read), with size and time limits.
- HTML entity decoders now accept uppercase `X` in hexadecimal numeric references across job and page extraction.
- **Fixed:** CDP tracker helper no longer passes credential-named fields through
- Long unresolved-question labels in the fill report no longer push the popup into horizontal scrolling: the label truncates with an ellipsis, and the full question is still available as the button's accessible name and tooltip (#169).

### Added
- Opt-in "Full auto submit" (Settings, off by default): after Fill, submits on a known ATS only when nothing needs review, no CAPTCHA is present and the resume is attached, behind a 5-second Cancel banner; each auto-submit is recorded on the tracker entry.
- Analytics: `computeResponseTimeDistribution` now returns `estimatedTimingCount`, the number of timed responses that fall back to `updated_at` because they predate `first_response_at`.

### Changed
- Refreshed the Settings journey baselines (`open-settings-and-the-custom-sources-card`, `open-the-google-import-card`) for the "Full auto submit" card added in #269, which had made the nightly journey fail with a visual diff (#243).
- test: e2e coverage for embedded ATS forms: a Greenhouse application in a cross-origin and in a same-origin iframe on a career page (readiness card, Fill, one tracker entry) (#268).
- Refresh the Settings journey baselines after the profile-import card change (#243).

## [1.0.4] - 2026-10-16

### Fixed
- Tracker rows no longer keep a "<role> @ <company>" company name ("Staff Software Engineer - DevX @ Amplitude"): adding, editing and CSV import keep only the company.
- An application form embedded in a career page iframe (Greenhouse on databricks.com, for example) is now the frame that answers Detect ATS and job capture, so the readiness card names Greenhouse; filling it logs one tracker entry with the company and title instead of a split pair.
- Fill no longer puts profile values into long questions that merely use a field word: "...solutions to **address** recurring challenges?" got the street address, and "...located within the United **States**?" was treated as a standard field and never answered. Single words (address, state, name, available) now only match whole words in label-sized text.
- Last names no longer include a middle name or initial ("Austin J. Hardy" filled Last Name as "J. Hardy").
- The last-resort label matcher uses whole words, and a one-word saved answer only matches a label-sized prompt. "Did someone refer you? …share their name" was getting the applicant's own name, and "Do you reside in the United States?" was getting the state abbreviation.
- Required-marker labels ("…United States?*") are recognised as questions, so they get drafted answers instead of being skipped.
- A radio or checkbox group that needs review is listed once under its question instead of once per option, and react-select's hidden "required" helper inputs no longer show up as "unlabeled field".
- A type-ahead's search text is kept out of page drafts and learned memory, so a half-typed search ("United St") is never replayed on another form.
- Filled fields now get the focus-in / focus-out events a real click-in and tab-out would send. Ashby only commits a typed value to its form model on blur (React onBlur runs on focusout), so filled fields looked complete but failed "Missing entry for required field" on submit.
- Ashby Yes/No questions are answered by clicking the Yes or No button (only for an explicit yes/no answer; anything else is left for review).
- AI non-answers ("Not specified in the provided information.", "N/A") are no longer filled or remembered; the field is flagged for review instead.
- "Other: please specify" boxes are no longer filled with the group's answer (it put the race answer into the race "Other" box).
- Twitter / X fields are no longer filled with the portfolio URL.
- Job search: Remotive results now match the query. Remotive ignores its `search` parameter and returned the same listings for every search, so the query is applied to its results locally.
- Values typed by ats-fill that the user never changed are kept out of page drafts and learned memory, so one bad fill no longer comes back on reload, gets counted as "kept" by the next fill, or is reused on other applications. Radio groups are learned under their question instead of an option label.
- Standalone home masthead stacks under 640px, so the intro no longer squeezes to one word per line and the stats bar no longer overlaps it; the standalone page no longer overflows sideways by the scrollbar width (#142).
- **AI assistant access** wouldn't turn on from the toolbar popup: Chrome's Allow prompt could close along with the popup, so the permission was never granted and the helper never heard from ats-fill. The background now asks for the permission (the popup only relays the click), so the prompt stays up, and Settings says when the prompt was closed instead of looking switched on.
- **AI assistant access** setup on Windows now registers the helper through Explorer and confirms it. Run from inside a packaged app such as the Claude desktop app, the old `reg add` landed in that app's private copy of the registry, so Chrome kept reporting "Specified native messaging host not found". Settings now shows the real connection error and when ats-fill last tried, instead of a generic setup hint.

### Added
- **Type-ahead dropdowns** (Greenhouse react-select, Ashby autocomplete): Fill opens the menu, searches, and clicks the option containing every word of the answer, with US states and countries spelled out ("Sevierville, TN, US" → "Sevierville, Tennessee, United States"). Short lists also match explicit Yes/No answers, "US Citizen" for work-authorization (Yes) and sponsorship (No) questions, gender wording (Male/Man), and each form's own "prefer not to say" option. Anything else is cleared and left for review.
- **Resume attach on fill**: Fill attaches the saved resume PDF to Resume/CV upload fields (never to cover-letter or "autofill from resume" inputs, never over a file already chosen), and the fill summary says so. A checkbox under Profile → Saved local copy turns it off.
- **Remove duplicates** (Tracker toolbar): merges tracker entries for the same application. Entries match when their URLs point at the same posting (Greenhouse/Ashby/Lever/LinkedIn job IDs, ignoring apply/confirmation steps and tracking parameters), or when company and title both match and they were logged within 7 days; title and company alone are not enough. Each merge keeps the furthest-along status, the earliest date and every detail the others had, and the button lists every merge for confirmation first.
- **Nightly journeys** (`tests/journeys/`, `.github/workflows/journeys.yml`, `npm run test:journeys`): 8 journeys (home on a Greenhouse page, fill a fictional application, pipeline, analytics, interview prep, job search with filters, optional sources in Settings, phone) with 12 visual baselines, driven through the real extension on the demo state and tagged with the feature ids in `promo/spots.json`. Failures become deduplicated `bot:journey` issues through the shared `nitsuah/.github` harness with no AI. Replaces the artifact-only `playwright-nightly.yml`; `ci.yml` still runs the full e2e suite on every PR. The one-time review pass filed #142 (phone home masthead).
- Mermaid architecture and form-fill-flow diagrams in `docs/diagrams/`, embedded in the README. The `screenshot-gallery` CI job renders them (pinned `minlag/mermaid-cli`) and the rolling "docs: refresh UI screenshots" PR now carries the `.svg` renders too.
- `promo/spots.json`: existing gallery screenshots linked to the features they show, and non-visual features marked `"visual": "none"`. No spot, reel or video changed.

### Changed
- Docs: merged the duplicate 1.0.3 rows in CHROMEWEBSTORE.md's version history.

## [1.0.3] - 2026-10-14

### Added
- Tracker CLI (`npx -y github:nitsuah/ats-fill <command>` or `npm run tracker`, `scripts/tracker/`): reads the tracker straight from Chrome's on-disk LevelDB store with no setup, and syncs job emails (Gmail search output) into the tracker with a deterministic classifier. Status only moves forward, and processed emails are remembered. The skill gains `references/automation.md` covering the inbox loop and low-token daily/weekly routines.
- **AI assistant access** (Settings, off by default): a local AI assistant or the CLI can add and update tracker entries (never delete) through Chrome native messaging. `ats-fill setup` installs a per-user helper (no admin rights, no open port); ats-fill checks in about once a minute and applies queued changes through its own handlers. Without it, writes become a Tracker → Import CSV file. Remote debugging is no longer used unless `--live` is passed. Adds the `alarms` permission and an optional `nativeMessaging` permission, requested only from that setting.
- Visual showcase ([standard](https://github.com/nitsuah/.github/blob/main/showcase/STANDARD.md)): `promo/spots.json` lists every shipped FEATURES.md entry and records the existing launch video(s); feature-to-video and screenshot links are still empty and get filled in on the next `/promo` run; the Pages site loads the shared expand kit (click-to-expand images, fullscreen button on videos).
- Feature-tour video renders in native 4K (3840x2160, BT.709-tagged H.264 at YouTube's recommended GOP) so YouTube serves its higher-bitrate VP9/AV1 encodes and UI text stays sharp. Every frame is a browser render at full resolution: product screens are captured at 3x, the old whole-frame ffmpeg push-in (the main source of blur after re-encoding) is replaced by still holds plus eased zooms into each step's focus area, and steps within a chapter now flow inside one window with a cursor clicking through to the next screen, crossfading captions and a "Filled" stamp, as in the launch video. Units are encoded once and joined without re-encoding into the shorts and the combined cut. The tour is now narrated (local Kokoro TTS reading the on-screen copy, holds stretched to fit, loudness-normalised, captions and chapters as WebVTT), and a 1080p web cut plays on the landing page's new **Feature tour** section (`site/assets/feature-tour.mp4`, published with `npm run video:publish`); the workflow can attach the 4K master to a GitHub Release.
- Landing page and README link the Chrome Web Store listing ("Add to Chrome" in the hero, nav, install section and footer); the install section now leads with the store and keeps load-unpacked as the from-source option.
- Release workflow builds the Store listing set (five screenshots, both promo tiles, and a new spec-compliant 128×128 store icon with 16px transparent padding) from the release tag, validates it, and attaches `ats-fill-vX.Y.Z-store-assets.zip` to the GitHub Release with dashboard upload steps; the Store API has no listing-image endpoint, so that upload stays manual.
- Feature-tour video pipeline (`video/`, `tests/e2e/feature-video.spec.mjs`, `scripts/build-feature-video.mjs`, Docker `video` target, manual **Feature Tour Video** workflow): renders a per-feature short for each of 7 chapters plus a ~4-minute combined YouTube cut (per-short CTA slides dropped, one intro and one CTA) with chapter timestamps, upload copy and thumbnail, from the real extension and fictional data.
- Launch video (`site/assets/ats-fill.mp4`) now ends on an "Add to Chrome" Chrome Web Store button (23s, was 21s).
- Expanded the Claude skill (`skills/ats-fill-job-search`) into a router plus focused references (using ats-fill, search strategy, applications, interviews, offers, resources) with verified primary-source links, and added a Skill section with install steps to the landing page and README.
- Chrome Web Store listing assets and `.env` placeholders (#96).
- Deterministic fictional ATS product-flow fixture for E2E/screenshot runs (#80).

### Changed
- Agent instructions (`.github/copilot-instructions.md` and `CLAUDE.md`) now require closing tracked work in the same PR: update `docs/TASKS.md`, `docs/ROADMAP.md` and this changelog before the last push, and confirm `git diff origin/main...HEAD --stat` includes them before merge; added `.github/pull_request_template.md` with a "Closes TASKS item(s)" checklist.
- UI screenshot gallery is now generated in CI from fictional Playwright fixture data and published through a single rolling PR, with the README version/date metadata refreshed automatically (#77–#79, #82–#95, #97).
- `background/service-worker.js` is now a thin entry point; its message-type handlers were moved into `background/modules/handlers/*.js` (routing already lived in `background/message-router.js`), with characterization tests added in `tests/background-router.test.mjs`.

### Fixed
- Chrome Web Store publishing: `invalid_grant` and `unauthorized_client` failures now print the fix (the refresh token expires after 7 days while the OAuth consent screen is in "Testing"; set it to "In production", then re-mint the token with your own client in OAuth Playground). A weekly **Chrome Web Store token check** workflow (`--check-token`) refreshes a token without publishing, so a dead token shows up before release day. The setup doc covers both.
- Tracker entries capture the real company instead of the browser tab title. Ashby application pages had saved "Staff Software Engineer - DevX @ Amplitude" as the company; the tab title is now only parsed for "Role @ Company" / "Role at Company", after the page's company element and the posting's structured data, with the ATS board slug in the URL as a last resort. Workday on `*.myworkdayjobs.com` is recognised as Workday and its legal-entity code is dropped ("100 Everfox Holdings, LLC" → "Everfox Holdings, LLC"). Titles lose apply-flow prefixes such as "My Application –". Added `CHROMEWEBSTORE.md` with listing copy and a justification for every permission.
- Chrome release workflow is dispatched automatically after a version tag (#73).

### Security
- Hardened the Chrome Web Store permission surface (#74), made LinkedIn cookie access optional (#75), and tightened custom-RSS network boundaries (#76).

<!-- vault-links:start -->
## Vault links

_Generated by `scripts/build-vault-indexes.py`; edits inside this block are overwritten._

- Docs: [[repos/ats-fill/README|README]] (every doc hangs off its Docs Index)
- Overview: [[projects/KB/auto-apply-plugin-overview|KB overview]]
- Latest LOC report: [[reports/eng-loc-ats-fill-2026-10-29|2026-10-29]] (older ones chain from it)
- Latest MINI report: [[reports/eng-mini-ats-fill-2026-10-07|2026-10-07]] (older ones chain from it)
- Other mirrored docs the README doesn't link (3): [[repos/ats-fill/CHROMEWEBSTORE|CHROMEWEBSTORE]] · [[repos/ats-fill/scripts/tracker/README-automation|scripts/tracker/README-automation]] · [[repos/ats-fill/tests/journeys/README|tests/journeys/README]]
<!-- vault-links:end -->
