---
up: "[[repos/stash]]"
title: "stash · TASKS"
source: https://github.com/nitsuah/stash/blob/main/docs/TASKS.md
kind: repo-doc
repo: stash
---

# Tasks

> 🧭 [stash](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · **Tasks** · [Changelog](./CHANGELOG.md) · [Metrics](./METRICS.md) <!-- nav -->

Last Updated: 2026-11-28

## In Progress

## Todo

### Security program (OAuth, API/MCP, tiered review)

Plan: [security/SECURITY-ROADMAP.md](./security/SECURITY-ROADMAP.md). Tracker: nitsuah/stash#302.

- [x] Inventory OAuth clients and consent-screen state across Google, GitHub and eBay consoles.
  - Done 2026-10-28: [security/OAUTH-INVENTORY.md](./security/OAUTH-INVENTORY.md).
- [x] Triage CodeRabbit scan output and route it: private advisories for exploitable items, small public hardening issues for the rest.
  - Done 2026-10-28.
- [ ] Per-repo endpoint authorization matrix (authn, authz, tenant checks, rate limits).
  - Priority: P0
  - Next: fill [security/ENDPOINT-ACL.md](./security/ENDPOINT-ACL.md) from the read-only per-repo passes.
- [ ] Fix-once controls: shared path-containment, capped fetch, SSRF guard, OAuth state/PKCE helper, fail-closed secret config.
  - Priority: P1
- [ ] One standard API-key system (show-once, hashed, scoped, rotate/revoke from the UI) for multi-user apps.
  - Priority: P1
- [ ] Deterministic logo/icon generation per repo and consent-screen branding updates.
  - Priority: P2

### Routines to deterministic CI (cut model-driven routines)

Done 2026-10-30: the four cloud report routines are disabled, `ops-catchup` is retired, `analyze-loc.*` removed, and the retired routines' backup notes are under `agent/routines/archive/`.

Done 2026-10-30 (untested): `pipeline-run.mjs`, `SOTU-MODEL.md` and `install-tasks.ps1` are merged. After the Nov 4 reset: dry-run each (`pipeline-run.mjs sotu|tire|pmo`, `daily-run.mjs`, `fin-checkin.mjs`), run `install-tasks.ps1 -Apply`, then disable the matching Claude-plan tasks.

Plan: move every routine that is mostly data gathering to GitHub Actions or a zero-AI script, to reduce the shared weekly quota use. Order: cloud first, then local.

- [x] `week-obn-import` to a weekly stash workflow (`.github/workflows/obn-health.yml`, `agent/scripts/obn_health.py`); it keeps one open issue while red instead of a report PR each week.
  - Priority: P1 · Owner: stash · Done 2026-10-29; first dispatch ran green and the cloud routine is disabled (2026-10-30).
  - 2026-11-24 (#402): monthly reports are aged from month end, which clears a false RED for `usage-report`/`rsi-report`. Still RED and needing the owner: no daily note since 2026-11-04, and no `pmo-audit` since 2026-10-01 (decide to restart the routine or drop it from `CADENCE`).
- [x] Slim `agent/prompts/DAILY.md` (32 KB to about 16 KB re-sent every turn): history trimmed, repo-sync prose points at the wrapper and `sync-repos.ps1`, step 2 gated on changed or stale mirrors, model tiers stated, failed-run lookup and Showcase publish made weekly.
  - Priority: P1 · Owner: stash · Done 2026-10-30.
- [x] Pre-extract the Saturday week-review Coverage and Wins by script (a `week-review` mode that lists the Mon-Fri notes present and their `## Repo Activity` lines), so the review reads script output instead of five notes. `suggest-links.py` and the other scripts don't do this today, so DAILY step 4 still reads the notes' `## Repo Activity`/`## Tasks`.
  - Priority: P2 · Owner: stash (script) + routine (DAILY.md)
  - Script done: `agent/scripts/week_review.py` (#452); DAILY step 4 now calls it.
- [x] `week-vuln`, `week-eng-loc`, `week-eng-mini`: reusable `repo-health` workflow shipped in nitsuah/.github (#123) and piloting in stash (#363).
  - Done 2026-11-24 (verified): the shared workflow is merged (nitsuah/.github#123 and follow-ups), the `Repo health` caller is on main in 15 repos (stash plus 14 others), each ran green on schedule 2026-11-19, and the cloud routines are disabled (2026-10-30). The two repos without a caller are tracked in the next item.
  - Done 2026-10-30: TIRE, SOTU, USAGE, RSI, CATCHUP and PMO specs point at `bot:repo-health` issues and the `obn-health`/`repo-health` Actions instead of the retired cloud reports.
  - Priority: P1 · Owner: routine
- [x] `repo-health` coverage for `deployer` (private) and `nitsuah-io` (outside the nitsuah org): neither has a `Repo health` caller, so TIRE and SOTU see no advisories or LOC for them. Add the caller there, or record why equivalent coverage exists.
  - Priority: P2 · Owner: routine
  - Done 2026-11-28 (verified): both Nitsuah-Labs repos have `.github/workflows/repo-health.yml`, and each ran green on schedule 2026-11-26.
- [ ] Local model-driven routines on 9router: `agent/scripts/routine-run.mjs` (lock, zero-model `--pre` skip gate, 9router probe, `claude -p` through the imps kit runner) and zero-model `agent/scripts/local-audit.mjs` shipped with tests; see [ROUTINE-RUN](https://github.com/nitsuah/stash/blob/main/agent/prompts/ROUTINE-RUN.md). Open: register Task Scheduler jobs per routine and point each at a `--pre` gate.
  - Priority: P2 · Owner: routine
  - Checked 2026-11-24: scripts and tests are on main (#367), but no Task Scheduler job is registered, so this stays open (owner's machine).
  - Checked 2026-11-28: the owner's machine has `routine-daily-run`, `routine-sotu`, `routine-tire`, `routine-pmo` and `routine-fin-checkin` registered. `daily-run` push failed 2026-11-21 to 11-27, and `sotu` on 11-23: the imps kit's push lock leaked into the main checkout (fix: nitsuah/.github#443).
- [x] `daily-repo-sync` as code: `agent/scripts/daily-run.mjs` does DAILY's deterministic steps (guard, merge gate, repo sync, logs, note skeleton, indexes, PR) and calls the model only through `routine-run.mjs` with `agent/prompts/DAILY-MODEL.md` when `skip_model` is false. Tests in CI. Open: register the Task Scheduler job (command in [ROUTINE-RUN](https://github.com/nitsuah/stash/blob/main/agent/prompts/ROUTINE-RUN.md)), run it once with `--apply`, then disable the Claude-plan task; Monday cloud-run lookup and Showcase publish stay manual (`NOT AUTOMATED`).
  - Priority: P1 · Owner: stash · Done 2026-10-30.
- [ ] `daily-brief`: move the PR search and vigil open-work call to a cron job; keep Calendar and Gmail triage in the routine and drop the daily report PR.
  - Priority: P2 · Owner: routine
- [x] SOTU pre-step: `sotu.py` builds routine health itself (`--routines auto`: local task names, `obn-health`/`repo-health` runs, `bot:repo-health` issue counts, `unknown` where unreadable), adds a `delta` block and a `## Changes since last run` section, and `--verify-hints` writes `sotu-verify.json` (merged-PR and path evidence, `skip_model`). SOTU.md steps 3 and 6 use them; a quiet week skips the model judgment. Tests: `agent/scripts/test_sotu_prestep.py`.
  - Priority: P2 · Owner: stash · Done 2026-10-30.
- [x] TIRE, PMO and USAGE pre-step scripts (`agent/scripts/tire_intake.py`, `pmo_prep.py`, `usage_gather.py`, shared `prestep_common.py`, tests run in CI): the specs start with "run the script first; read only its JSON", state model tiers, and TIRE ends without a model when `skip_model` is true. Open: run each routine once on the new path, then confirm the first `skip_model` month.
  - Priority: P2 · Owner: stash · Done 2026-10-30.
- [ ] Local tasks: ats-fill weekly review and inbox sync, week-fin-sum, daily-repo-sync git sweep and the ops-catchup jobs audit become zero-AI scripts on Task Scheduler; split imps-triage merge, PMO doc checks and TIRE health into CI.
  - Priority: P2 · Owner: routine

### Journeys rollout (low-inference "AI user" loop)

Contract: [nitsuah/.github journeys/STANDARD.md](https://github.com/nitsuah/.github/blob/main/journeys/STANDARD.md). Playbook, inventory and logs: [agent/prompts/JOURNEYS.md](https://github.com/nitsuah/stash/blob/main/agent/prompts/JOURNEYS.md). One repo per PR, in this order.

- [x] Shared harness: reporter, metrics, reusable workflow, templates, STANDARD.
  - Done 2026-10-09: nitsuah/.github#19.
- [x] Wire the loop into routines: 1FLOW takes `bot:journey` issues first (`Refs #N`, nightly closes them); RSI runs `metrics.mjs` monthly into JOURNEYS.md.
  - Done 2026-10-09: agent/prompts/1FLOW.md, RSI.md, JOURNEYS.md.
- [x] Pilot: fire. Review pass, journeys, nightly caller.
  - Done 2026-10-09: review pass filed fire#166–#175 and #178; fire#176 (7 journeys, 19 baselines) merged after nitsuah/.github#19; the first `workflow_dispatch` run passed and created `bot/journeys`. visual-docs needs "Allow GitHub Actions to create and approve pull requests" in fire's Actions settings.
- [x] Promo: a journeys page and spot on stash Pages, added next to the one-brain page without changing it.
  - Done 2026-10-09: `pages/journeys.html`, `journeys-19s`, compose-only `promo/build.sh`.
- [ ] vigil: journeys on top of the existing visual-docs mocks; fold `e2e.yml` failures into the reporter.
  - Priority: P2
  - Progress 2026-10-09: review pass filed vigil#275–#279 and #281; 6 journeys, 12 baselines, soak 54/54 in nitsuah/vigil#282. Remaining: merge it (after nitsuah/.github#21 if you want the updated rules first), one `workflow_dispatch` run, then fold `e2e.yml` failures into the reporter.
  - Checked 2026-11-28: nitsuah/vigil#282 merged 2026-10-09 and the 2026-11-28 nightly passed. Remaining: `e2e.yml` still uploads only a Playwright report.
- [x] ats-fill and nitsuah-io: replace their artifact-only `playwright-nightly.yml` with the journeys caller.
  - Priority: P2
  - Check first that Nitsuah-Labs GitHub Actions may call `nitsuah/.github`'s reusable workflow.
  - Done 2026-10-15: both run `.github/workflows/journeys.yml` (ats-fill#143, nitsuah-io#570); neither has `playwright-nightly.yml` any more.
- [x] stash itself: the Pages site (`pages/`, the only UI in this repo) gets the journeys caller and two journeys (tour and link/asset check, phone-width overflow), `tests/journeys/`, soaked 5/5.
  - Done 2026-11-24.
- [x] skyview, then vhs, darkmoon, games once each has `promo/spots.json`.
  - Progress 2026-10-16: skyview (skyview#191) and vhs (vhs#80) run the journeys caller; darkmoon and games are left.
  - Priority: P3
  - Done 2026-11-28 (verified): darkmoon and games run the journeys caller too; both nightly runs passed on 2026-11-28.
- [ ] First monthly metrics row (RSI, 2026-11-02): flaky rate, reopen rate, time-to-fix, coverage.
  - Priority: P2

### CI / Quality

- [x] Repoint SOTU and DAILY at vigil's renamed host without losing repos.
  - Priority: P1
  - Type: Routines
  - Done 2026-10-09: stash#210 moved every reference to `gh-vigil.netlify.app`. vigil's `get_open_tasks` returns only 11 of the 17 tracked repos (no avatar, bb-mcp, deployer, gcp, osrs or stash), so `sotu.py` now fills any repo vigil skips from that repo's TASKS.md, and the report's source line names the filled repos. vigil titles lose their `**` markup.

- [ ] vigil's open-task rollup should cover every repo in scope.md's Tracked table and carry line refs + acceptance criteria.
  - Priority: P2
  - Type: Integration
  - Today it skips 6 tracked repos and returns `TASKS.md` with no line number or sub-bullets, so SOTU kickoff prompts from vigil lose their acceptance criteria. Fix belongs in nitsuah/vigil; once it lands, SOTU's gap fill becomes a no-op.

- [x] Add Python linting via `ruff` in a GitHub Actions workflow.
  - Priority: P2
  - Type: CI
  - Acceptance: `.github/workflows/ci.yml` runs `ruff check .` on push; no errors on current codebase.
  - Done 2026-09-28: added `lint-python` job to `.github/workflows/ci.yml` (PR #157).

- [x] Add PowerShell linting via PSScriptAnalyzer in CI.
  - Priority: P2
  - Type: CI
  - Acceptance: All `.ps1` files pass `Invoke-ScriptAnalyzer` at `Error` severity on push.
  - Done 2026-09-28: added `lint-powershell` job to `.github/workflows/ci.yml` (PR #158).

- [x] Add `pytest` smoke tests for Jira examples using `responses` to mock HTTP.
  - Priority: P2
  - Type: Testing
  - Candidates: `atlassian/jira/examples.py` (most complex, highest-value to test).
  - Done 2026-09-28: added `test-python` job to `.github/workflows/ci.yml` with `atlassian/jira/test_examples.py` (PR #159).

- [x] Add `pytest` smoke tests for other Atlassian examples (Bitbucket, Confluence, Statuspage) using `responses` to mock HTTP.
  - Priority: P2
  - Type: Testing
  - Candidates: `atlassian/bitbucket/examples.py`, `atlassian/confluence/examples.py`, `atlassian/statuspage/examples.py`.
  - Done 2026-10-09: added `test_bitbucket_examples.py`, `test_confluence_examples.py` and `test_statuspage_examples.py` (mocked with `responses`) and listed them in the `test-python` job of `.github/workflows/ci.yml`.

- [x] Expand test coverage to Python example files (target ≥30% on example files).
  - Priority: P2
  - Type: Testing
  - Note (historical, 2026-09): example-file coverage was 84% (Jira only); Bitbucket, Confluence, Statuspage examples untested. Overall coverage 37% skewed by `validate_project.py` (0%).
  - Approach: build on `test_examples.py`, going from smoke tests to meaningful coverage.
  - Done 2026-10-09: measured with the `test-python` CI file list (65 passed) in Docker (`python:3.11`, `pytest-cov`): `atlassian/jira/examples.py` 84%, `atlassian/bitbucket/examples.py` 82%, `atlassian/confluence/examples.py` 72%, `atlassian/statuspage/examples.py` 80%. All four are above 30%; combined 505/629 statements (80%).

- [ ] Add pre-commit hooks
  - Priority: P3
  - Type: CI
  - Acceptance: Ruff, PSScriptAnalyzer, shellcheck locally
  - Source: unsourced, added by PR #160 (2026-09-29) without a request. Confirm or drop.

- [x] Add dependabot/renovate
  - Priority: P3
  - Type: CI
  - Acceptance: Auto-update GitHub Actions, Python deps
  - Done 2026-11-24: `.github/dependabot.yml` covers GitHub Actions weekly, the Express backend and the seven product actors (npm), grouped minor/patch updates; the repo has no pip manifest with dependencies.

- [x] Add CodeQL / SAST scanning
  - Priority: P3
  - Type: CI
  - Acceptance: GitHub Advanced Security or OSS equivalent
  - Done 2026-11-24: GitHub code scanning default setup is enabled on the repo (verified via the code-scanning API), and gitleaks runs in the pre-commit hook and CI.

- [ ] Add changelog automation
  - Priority: P3
  - Type: CI
  - Acceptance: conventional-changelog or similar
  - Source: unsourced, added by PR #160 (2026-09-29) without a request. Confirm or drop.

### Examples

- [ ] Frontend examples (from nitsuah.io stack).
  - Priority: P2
  - Type: Examples
  - Candidates: React/Next.js, Svelte/SvelteKit, Vue/Nuxt.js components.

- [ ] Cloud cost management examples.
  - Priority: P3
  - Type: Examples
  - Candidates: Cloudability, CloudHealth, CloudZero, Kubecost APIs.

- [ ] SaaS inventory audit examples.
  - Priority: P3
  - Type: Examples
  - Candidates: Fortify-on-Demand, ZenGRC, Zylo.

### Documentation

- [x] Add usage examples to each SaaS script header (one-liner for most common operation).
  - Priority: P2
  - Type: Docs
  - Candidates: `SAAS/okta/examples.py`, `SAAS/servicenow/examples.py`, `SAAS/pagerduty/examples.py`.
  - Note: restored 2026-09-30; PR #160 had replaced it with a garbled "SAAS quickstart" item.
  - Done 2026-10-09: added a `# Quick start` one-liner to the `Usage:` block of all six `SAAS/*/examples.py` headers (datadog, github, okta, pagerduty, servicenow, slack); comments only.

- [ ] Document the VBA source files inside Remora, Sampler, and VMT more precisely.
  - Priority: P2
  - Type: Docs
  - Note: Source `.vb` files lack inline comments explaining business logic. Add docstrings or a companion `USAGE.md` per tool. (Restored 2026-09-30; PR #160 had pointed it at a nonexistent `atlassian/jira/vba`.)

- [x] Add architecture diagrams
  - Priority: P3
  - Type: Docs
  - Mermaid/PlantUML in docs/
  - Done 2026-10-14: `docs/diagrams/{routine-pipeline,showcase-loop,vault-graph-render}.mmd`, rendered to SVG and embedded in the README by `.github/workflows/visual-docs.yml`.
  - Source: unsourced, added by PR #160 (2026-09-29) without a request. Confirm or drop.

- [ ] Add CONTRIBUTING.md
  - Priority: P3
  - Type: Docs
  - Include PR template, issue template links
  - Source: unsourced, added by PR #160 (2026-09-29) without a request. Confirm or drop.

### Decision Records

- [ ] API.md decision record review.
  - Priority: P3
  - Type: Docs
  - Note: This repo contains scripts and examples, not a hosted API. Decision record confirms no hosted API contracts exist (the repo does integrate with Jira and other SaaS APIs). Verify still accurate.

### Modernization

- [ ] Evaluate migration path for Remora from Access/VBA to a web-based alternative.
  - Priority: P3
  - Type: Modernization
  - Note: Dependency on Microsoft Access limits portability. Explore Python + PostgreSQL + minimal web UI.

- [ ] Evaluate migration path for Sampler from Access/VBA + Adobe Acrobat to a Python-native PDF tool.
  - Priority: P3
  - Type: Modernization
  - Candidates: `pypdf`, `pdfplumber`, `pymupdf` for page sampling logic.

### Vault / Obsidian (circle back; from the 2026-09-25 vault overhaul, see `agent/projects/Vault.md`)

Done 2026-09-25 (stash #139-#144): flat INDEX files retired for generated hub links, mirror enrichment, `fix-doc-links.py`, CI vault graph check, properties + Bases, link suggestions, templates, archive, aliases, topic hubs. The old items in this section (prune, stale mirrors, the agent-board hub title, orphan routine) are covered by that work.

- [ ] Decide whether a monthly rollup note is worth it (`notes/archive/YYYY-MM/` summary built from that month's weekly reviews), or whether weekly notes plus the archive are enough.
  - Priority: P3
  - Type: Vault / Automation
  - Acceptance: either a generated `YYYY-MM` rollup linked from its archive folder, or a one-line "not needed" note in `agent/projects/Vault.md`.

- [x] Diagrams and screenshots for tier I app repos (Excalidraw/Mermaid architecture diagrams, Playwright screenshots) generated by CI, committed into each repo, and auto-embedded in the README by name and path.
  - Priority: P1
  - Type: Docs / CI
  - Done 2026-10-15: the showcase board scan shows CI-regenerated screenshots and diagrams for every tier I repo (skyview, stash, fire, vhs, vigil, ats-fill, motor-pool) plus nitsuah-io and bb-mcp; vigil scores `visual_docs` and offers the recipe PR. What's left is tracked in vigil TASKS.md (diagrams-only recipe for repos with no UI) and on the showcase board (tier II/III repos).
  - Note: vigil is the planned home for this (as a best-practice check and a reusable CI recipe); see the vigil session started 2026-09-25. The vault then mirrors these via `enrich-mirror.py`, since images already link to GitHub.

- [x] Cross-repo task rollup: tracked in vigil (MCP tool / `/api/context` over each repo's TASKS.md), not in the vault. Connect vigil's MCP to Claude Code once it lands, and drop the daily note's hand-built "Tasks" section in favor of it.
  - Priority: P2
  - Type: Integration
  - Done 2026-09-26: the vigil MCP (HTTP, gh-vigil.netlify.app/api/mcp) is connected to local Claude Code and verified; DAILY `## Tasks` now reads `get_open_tasks`. Cloud routines can call the same endpoint once `VIGIL_MCP_KEY` is set in the cloud environment.

- [ ] Tune topic hubs after a few weeks: review `agent/topics/topic-*.md` matches for noise or misses, and consider seeding new topics from Smart Connections clusters (`suggest-links.py` already reads the embeddings).
  - Priority: P3
  - Type: Vault

- [ ] Richer properties: add `status` (active/archived/superseded) where it is cheap to derive (e.g. `docs/archive/` → archived), and a Bases view that hides archived docs.
  - Done: archived status from docs/archive/ (#479). Remaining: the Bases view that hides archived docs (needs a look in Obsidian).
  - Priority: P3
  - Type: Vault

- [x] Smaller, single-idea notes: when a mirrored doc or report grows past a few screens, split concept sections into their own notes (agents read less per answer).
  - Priority: P3
  - Type: Docs
  - Done 2026-09-26: covered by PMO step 7, which runs `find-orphans.py --long 300` each cycle and splits the worst one or two notes into single-idea notes.

- [x] Graph labels: evaluate the *Front Matter Title* community plugin, so graph nodes show `title:` instead of generic file names (README, ROADMAP).
  - Priority: P3
  - Type: Vault / Obsidian config
  - Owner: you, for the install (plugin code is gitignored, so it's per machine). Vault side done 2026-09-26: `enrich-mirror.py` gives every mirrored repo doc a `title: "<repo> · <file>"` (applied on the next DAILY sync); hubs and notes already have unique file names.
  - Done 2026-09-27: plugin installed and kept; the mirrors got their titles in the 9/27 sync, and graph nodes now read `<repo> · <file>`.

- [x] Review the first weekly `reports/link-suggestions-*.md` and adopt or ignore; if most suggestions are noise, raise `MIN_SCORE` in `suggest-links.py`.
  - Priority: P3
  - Type: Vault
  - Done 2026-09-26: superseded by PMO step 7, which reviews the latest link-suggestions report every cycle, records accepted/ignored counts, and proposes a higher `MIN_SCORE` if they stay noisy.

### Public-vault leak follow-ups (2026-09-30 audit, see `agent/projects/obsidian-vault-guide.md` §5)

- [ ] Decide whether to purge removed private content from git history: the `deployer` mirror (2026-09-16 to 09-30) and three personal email addresses in `agent/projects/docs/MONEY-MAKERS.md`.
  - Priority: P2
  - Type: Security / human decision
  - Acceptance: either a `git filter-repo` purge plus a force-push of `main` (coordinated, after open PRs land), or a one-line "accepted, low sensitivity" note in the guide's audit section.
  - 2026-10-01 sweep added to the same decision: `agent/projects/ARGUS/user_memory_index.csv` and `usermem2.csv` (personal memory exports), the pre-redaction personal context in `agent/projects/Career.md` / `Finance.md`, the reworded personal detail in `odysseus_ecosystem_memories.csv`, the health-adjacent lines reworded in two `reports/cloud/daily-checkin/` reports, `projects/remora/remora.accdb`, and the kryptos mirror's third-party address. Earlier versions of all of these remain in history.

- [x] Decide whether `projects/remora/remora.accdb` (16 MB Access DB from 2023, holds an employer-domain email address; binary files aren't PII-scanned) should stay public.
  - Done 2026-10-01: removed in nitsuah/stash#179 (owner decision). Still in history; covered by the history-purge item above. `sampler.accdb`, `VMT.accdb` and `sampler/setup/test.pdf` were checked for embedded addresses and are clean.
  - Priority: P2
  - Type: Security / human decision
  - Acceptance: file removed (and optionally purged), or kept with a note saying why.

- [x] Remove the third-party email address from kryptos `docs/TASKS.md` upstream (it reaches the vault through the mirror).
  - Done 2026-10-01: nitsuah/kryptos#237 upstream; vault mirror updated to match in the 2026-10-01 privacy sweep.
  - Priority: P3
  - Type: Docs (kryptos)
  - Acceptance: next sync's `pii-scan.sh agent/repos/kryptos` shows no email hit.

- [ ] Decide whether `projects/resume/source/personal.json` keeps its named `references` (family members and former colleagues, each with a quote) and whether the resume JSON keeps a city. Neither trips a scanner, but both are third-party or location details.
  - Priority: P3
  - Type: Privacy / human decision
  - Acceptance: names replaced with roles (or kept with a note that the people agreed), city kept or reduced to state/country.

- [x] Drop the stale "agent/reports/ is gitignored" line from the week-eng-mini and week-eng-loc cloud prompts (reports have been tracked since 2026-09-24), then refresh `agent/routines/routine-cloud-week-eng-*.md`. Obsolete: the week-eng routines were retired 2026-10-30 and archived under `agent/routines/archive/`; nothing live to refresh (#454).
  - Priority: P3
  - Type: Routine

### Vault scorecard follow-ups (2026-09-25 review: overall 8.3/10)

Each item names its owner. **vigil**: app feature, tracked in nitsuah/vigil. **routine**: prompt change in `agent/prompts/` or a cloud routine. **stash**: scripts or vault. Items already listed above are referenced, not repeated.

**Semantic layer (7.5 → 9)**
- [x] Embedding freshness: `suggest-links.py` reports notes missing a Smart Connections embedding, or embedded before their last edit, so suggestions aren't built on stale vectors.
  - Priority: P3 · Owner: stash
  - Done: missing embeddings (#480) and notes edited after their last embedding (#500) are reported.
- [x] Close the loop on suggestions: the PMO audit reads the latest `reports/link-suggestions-*.md`, adds the links that reflect a real dependency (in the note body), and records accepted/ignored counts in its report. See also "Review the first weekly link-suggestions" and "Tune topic hubs" above.
  - Priority: P3 · Owner: routine (PMO.md) · Done 2026-09-26: PMO step 7 adds the real-dependency links and records accepted/ignored counts.

**Content quality (6.5 → 8)**
- [x] Long-note report: `find-orphans.py` lists notes outside the mirrors over a size threshold (e.g. 300 lines), and the PMO audit splits the worst offenders into single-idea notes. See also "Smaller, single-idea notes" above.
  - Priority: P3 · Owner: stash (report) + routine (PMO.md) · Done 2026-09-26: `find-orphans.py --long N`; PMO step 7 splits the worst one or two per cycle (5 notes over 300 lines today).
- [x] Stale hub prose: the generator flags repo hubs whose `Reviewed:`/`Last Validated` date is more than 30 days old in VAULT-MAP, and DAILY step 2 refreshes those first.
  - Priority: P2 · Owner: stash + routine (DAILY.md) · Done 2026-09-26: VAULT-MAP gets a generated **Stale hubs** line (over 30 days or no date); DAILY step 2 refreshes those first. None stale today.
- [ ] KB overviews drift (`projects/KB/*-overview.md`): either fold them into the repo hubs, or regenerate them from vigil's `/api/context` so there is one source per repo.
  - Priority: P2 · Owner: vigil (context source) + stash (decision)

**Work tracking (6 → 8)**
- [x] Cross-repo task rollup in vigil (MCP tool and/or `/api/context`): shipped in vigil #241 (2026-09-26) as the `get_open_tasks` MCP tool and the `open_work` block in `/api/context`. The Claude Code connection and the DAILY switch are also done (2026-09-26), as recorded above and below.
  - Priority: P2 · Owner: vigil
- [x] Once it lands, DAILY's "## Tasks" section reads open P0/P1 items from vigil's MCP instead of re-deriving them from hub notes.
  - Priority: P2 · Owner: routine (DAILY.md) · Done 2026-09-26 (hub notes remain the fallback).
- [x] Parser-safe TASKS.md everywhere: the PMO audit checks every repo's TASKS.md against the shared format (priority, status, type), so vigil's parser sees all items.
  - Priority: P2 · Owner: routine (PMO.md) · Done 2026-09-26: `check-tasks-format.py` (vigil's parsing rules) runs at the start of each PMO cycle; first run flagged 13 of 17 repos, 47 unprioritized items.

**Visuals (3 → 7)**
- [ ] Decide whether the vault mirrors image assets from repo `docs/` (small PNG/SVG only) so they render in Obsidian, or keeps linking them to GitHub as it does today. If mirroring, extend `sync-repos.ps1` + `enrich-mirror.py` and set a size cap.
  - Priority: P3 · Owner: stash

**Operational polish (7 → 9)**
- [x] Routine failure visibility: DAILY lists yesterday's failed cloud routine runs (RemoteTrigger `list_runs`), with the reason (e.g. spend or rate limit), in `## Notes`, and retries them one at a time per the serialize-catch-up rule.
  - Priority: P2 · Owner: routine (DAILY.md) · Done 2026-09-26: DAILY `## Notes` lists failed runs from `list_runs` plus `get_run_log`; retries are queued in `## Tasks`, one at a time.
- [x] Stale CodeRabbit "changes requested" reviews: enable CodeRabbit's `request_changes_workflow` (it approves once its comments are resolved) in the org/repo config, so a fixed PR isn't blocked on a manual dismiss.
  - Priority: P2 · Owner: stash (CodeRabbit config; human applies org setting) · Closed 2026-09-27: the setting is on, but CodeRabbit's free tier still leaves stale reviews; the workaround is commenting `@coderabbitai approve` once CI and threads are clean.
- [x] No pushes to a merged PR's branch: agent PR workflows check `gh pr view --json state` before pushing follow-ups, and open a new PR if the old one merged (commits were briefly stranded after #141).
  - Priority: P3 · Owner: routine (AGENT-MAIN / HANDOFF guidance) · Done 2026-09-26: rule added to AGENT-MAIN, and the DAILY push step checks it.
- [ ] Local-only Obsidian settings: decide which `.obsidian/` files to track (e.g. the Templater `templates_folder`, currently gitignored), so a fresh clone gets the same vault behavior.
  - Priority: P3 · Owner: stash

## Audit Notes

- Docker-first execution path not available (`Dockerfile` / `docker-compose.yml` absent).
- `.github/ISSUE_TEMPLATE` and `.github/pull_request_template.md` present and usable.
- Agent pipeline branch/PR conventions: `pmo/`, `delivery/`, `qa/` prefixes per `agent/README.md`.
- `agent/REPO-README.md` is the agent directory's main doc — `agent/README.md` now created as the standard entry point.
- `projects/fps-tech/` contains only branding assets; `README.md` added in 2026-08-22 audit.
- `atlassian/jira/RUNBOOK.md` was a stub as of 2026-06-25; filled in during 2026-08-22 audit, verified complete (all 7 scripts covered: prerequisites, risk levels, mitigations, troubleshooting) in 2026-09-02 audit — removed from Todo, ROADMAP item confirmed `[x]`. Fixed one stale reference in the runbook itself (`JIRA_URL` → `JIRA_HOST`, matching the actual env var table).
- `projects/resume/README.md` expanded with last-updated date and schema note in 2026-09-02 audit — removed from Todo.
- 2026-09-02 audit: found and fixed 14 broken path references left over from repo reorganization — 6 instances of `IAS/` (docs/CHANGELOG.md x2, cloud/iac/ubuntu-userdata.sh, cloud/iac/windows-userdata.ps1, .github/copilot-instructions.md, agent/repos/stash.md) should have read `cloud/iac/`, and 8 instances of `CLOUD/` (wrong case; docs/CHANGELOG.md, agent/repos/stash.md, cloud/README.md x2, cloud/aws/examples.py x4 — including its own usage examples/docstring) should have read `cloud/aws/`. The `CLOUD/` casing bug would break on case-sensitive filesystems (Linux/Mac) even though it worked on Windows. This is partial progress on the "Naming and Consistency Cleanup" roadmap item — a full repo-wide filename normalization pass is still open and out of scope for this audit.
- `projects/README.md` added in 2026-09-02 audit (index of the 7 project subdirectories, all of which already had their own READMEs) — closes the last gap in the per-directory README audit. `docs/` intentionally has no README.md (ROADMAP/TASKS/FEATURES/METRICS already serve as its index); `flipper/` is an empty, untracked directory with no content to document.

## Later

- [ ] Render and Playwright throughput on the primary desktop (Ryzen 7 + RTX 4080). This is blocked until the desktop is set up. The plan is in `agent/prompts/PROMO.md` § "Waiting on the desktop": WSL memory, parallel renders, `RENDER_WORKERS`, NVENC/GPU raster, and CI renders. Done when both benchmarks are logged before and after: render (frames/s and wall time for `journeys-19s`) and Playwright (wall time and safe concurrency for fire's journeys).
  - Priority: P2
  - Type: Infrastructure
  - Blocked on: desktop setup (the laptop's Docker is capped at 8 GB, which serializes every render and Playwright job)

- [x] Vigil key follow-up: confirm the rotated key works locally (ask Claude to "check vigil"), and add `VIGIL_MCP_KEY` to the cloud environment so daily-brief can read vigil (the setting wasn't findable in the claude.ai UI on 2026-09-26).
  - Priority: P3
  - Type: Integration
  - Done 2026-09-29: completed separately
