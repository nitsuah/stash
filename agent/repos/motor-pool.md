---
kind: repo-hub
repo: motor-pool
aliases: [agent-board]
---

# motor-pool

> Reviewed: 2026-12-07

> **Renamed from `agent-board`** in 2026-10 (`nitsuah/agent-board` redirects to `nitsuah/motor-pool`). The local clone is still at `code\agent-board`; reports from before the rename keep the old name in their filenames.

## Overview

Local-first AI ops cockpit — chat surface, safety rails, and live observability for multi-model workflows running in Docker. React + Express dashboard with Ollama backend, WebSocket streaming, OpenTelemetry/Jaeger tracing, and opt-in MCP tool servers.

## Current Goals / Roadmap Focus

**2026 Q4 (active): Imps — safe async-agent runner** (`docs/IMPS-PLAN.md`, tracked in `docs/TASKS.md`):
- [ ] Principals & API tokens (PR 1): `principals`/`api_tokens` tables, bootstrap superadmin, `requireAuth` on exec/worktree/admin/imps routes, per-principal WebSocket event filtering
- [ ] Durable job queue: `jobs`/`job_events` in Postgres, claim/lease/heartbeat/reaper/cancel with fencing, `/api/imps` CRUD
- [ ] Imp runner: `imp-runner` + DinD sidecar, `claude -p` via 9router, time/cost limits, pre-push gate, runner-side push and PR
- [ ] Imps panel + `/imp` skill: list/detail/live tail/cancel; one-call dispatch from Claude Code

**Q1 2027 critical path:** Docker optimization + GPU → service lifecycle → plugin arch + BYOK → MCP container manager

**2027 Q2:** Blackboard / bb-mcp frontend layer (streaming UI, persona selector, demo mode)

**Previously tracked Q2/Q3 2026 items** now either folded into Imps or moved to 2027: persistence for agent history/logs/state snapshots (Imps job queue), agent command interface (imp runner), heartbeat/resource monitoring (job queue), conversation replay (Imps panel), multi-tenancy/RBAC (Principals), named pub/sub channels (job events), plugin architecture (plugins dir exists, Imps dispatch uses it), BYOK external LLM (custom endpoint registry exists), MCP container manager (exists, needs token auth), tmux multi-agent worktrees (exists, gated), 3D Memory Palace (archived).

## Open P0/P1 Tasks

All open P0/P1 tracked under **Imps** above (refreshed 2026-12-02 against `docs/TASKS.md`). Earlier P1s (coverage ≥80%, CI unit-test gate + lcov, Docker optimization, API docs) are complete.

## Blockers

- NemoClaw sandbox container crash-loops on Windows (CRLF in entrypoint; P3/deferred)
- OpenLLM CPU-incompatible with local workflow (P3/deferred; `OPENLLM_ENABLED=false`)
- Content-gen mounts Docker socket (security risk; P2 — MPT sidecar replacement pending)
- Event bus cross-agent behavior unproven (P3)

## Recent Changes (Unreleased)

- **Security: Principals & API tokens (Imps plan PR 1)** — New `principals` and `api_tokens` tables (additive migration with `schema_version` row). Roles: `superadmin`, `operator`, `dispatcher`, `runner`. Tokens are `mp_<id>_<secret>` (32 random bytes), stored only as SHA-256 hash, looked up by `<id>`, compared in constant time, expire (default 90 days, max 3650), revocable; disabling a principal revokes all its tokens; last active superadmin cannot be disabled. `/api/workspace/exec` and `/api/worktrees` require operator/superadmin token; `/api/admin/*` superadmin; `/api/imps*` dispatcher+; `/api/runner/*` runner. Missing/invalid token → bare 401 (503 if token store down; no in-memory fallback). Superadmin API: `GET|POST /api/admin/principals`, `DELETE /api/admin/principals/:id`, `GET|POST /api/admin/tokens`, `DELETE /api/admin/tokens/:id`; `GET /api/me` for any principal. CLI: `dashboard/scripts/mp-auth.mjs`. Bootstrap: on start with no principals, `MP_BOOTSTRAP_TOKEN` (env only, ≥32 chars, no default; shorter stops startup) becomes superadmin token. Login form accepts API token; session lasts only while token valid. WebSocket `job_*` events reach only permitted principals (owner, superadmins, same tenant when tenant-visible); sockets auth via `Authorization` on upgrade, token-bound session cookie, or `{ "type": "auth", "token": … }` message (5 failures closes socket). Clients can no longer publish `job_*` event types. `MP_AUTH_DEV_MODE=1` treats plain loopback as local superadmin for dev; off by default, ignored in production/behind proxy.

- **Security: Runtime endpoint registry mutations** now require operator/superadmin principal; dispatchers and dashboard-token-only callers cannot change outbound endpoint URLs or provider credentials. Dashboard session routes scope reads/actions to session's owning principal (#275).

- **Security: content-gen & website** no longer crash-loop when `MCP_AUTH_TOKEN` missing on non-loopback bind — log refusal and idle, so `restart: unless-stopped` brings them back after Docker daemon restart.

- **Security: Dashboard HTTP & WebSocket** require token (`DASHBOARD_TOKEN` or generated at startup); sign in at `/login` or `Authorization: Bearer`. Only `/login` and `/health` open. Startup refuses non-loopback `HOST` without token. `DASHBOARD_ALLOW_LOOPBACK_NOAUTH=1` local-dev opt-out for plain loopback outside production. Tokens ≥24 chars; sessions server-side 12h expiry (`POST /auth/logout` ends one). Container healthcheck and setup scripts use `/health`.

- **Security: Postgres** published on 127.0.0.1 only; `POSTGRES_PASSWORD` required (no `agent` default); dashboard `DATABASE_URL` built from same variable.

- **Security: Background tasks** apply public-demo experience policy; availability fallback only picks endpoints session is permitted to use (otherwise keeps its endpoint).

- **Security: content-gen port 3200** published on 127.0.0.1 only; `MCP_AUTH_TOKEN` passed through Compose to both tool servers. content-gen/website refuse to start on non-loopback without `MCP_AUTH_TOKEN` (`CONTENT_GEN_HOST`/`WEBSITE_HOST` select bind).

- **Security: TokenEconomizer HTTP wrapper** requires `Authorization: Bearer <TOKEN>` on every route including `GET /health`. Refuses to start if `TOKEN_ECONOMIZER_TOKEN` unset or not 24–505 chars (dashboard caps `Bearer` at 512). Dashboard plugin sends header from `TOKEN_ECONOMIZER_TOKEN` server-side only; never exposed to browser. Compose passes enable flag and token; healthcheck authenticates; restart policy `on-failure` prevents restart loop when disabled (#204).

- **TokenEconomizer HTTP wrapper** redacts command output: values of secret-named keys (key, token, secret, password, auth, credential) and bearer/provider-shaped tokens masked, so `config show` cannot leak credentials over HTTP. Mutating toolprune/config actions already 403 (#168).

- **TokenEconomizer HTTP wrapper** caps concurrent child processes. New `TOKEN_ECONOMIZER_MAX_CONCURRENT` (default 2) limits in-flight `runTeCommand` calls; excess returns 503 `TE_BUSY`. Covered by `test/tokeneconomizer-concurrency.test.mjs` (#149).

- **3D home dashboard** (`three.js`) loads as separate chunk instead of initial bundle (#116).

- **Isolate workspace exec in a sidecar** — workspace shell commands (`POST /api/workspace/exec` and agent `bash` tool) now run in new `exec-worker` container (`tools/exec-worker`) when `WORKSPACE_EXEC_URL` set (base Compose does). Shell exec opt-in: off unless `WORKSPACE_EXEC=1`, demo mode always blocks it, URL only chooses where enabled commands run. Worker: minimal non-root Node image, no npm deps, read-only root fs, no published port, no outbound network (internal `exec-net`), no docker socket, none of dashboard's env/database credentials; runs each command in own process group under `/workspace` with minimal env, per-command timeout (`EXEC_TIMEOUT_MS`, default 30s), output cap (`EXEC_MAX_OUTPUT_BYTES`, default 1MiB). Dashboard calls it with shared token `exec-init` generates on first `up` (volume `exec_token`), never logs; unreachable worker returns `502`, never falls back to in-dashboard. Dashboard reads same `EXEC_TIMEOUT_MS`/`EXEC_MAX_OUTPUT_BYTES`; in-process path returns same `timedOut`/`truncated` fields, times out at same `EXEC_TIMEOUT_MS` with exit code 124, caps output at same `EXEC_MAX_OUTPUT_BYTES`. `exec-init` hands sandbox files to worker's uid; dashboard image marks `/workspace` as git `safe.directory`. Workspace overlay mounts same host folder into worker (no ownership changes). New tests: `dashboard/tests/workspace-fd-verify.js`, `dashboard/tests/workspace-artifacts-containment.js`.

- **Workspace files verified by descriptor** — new `dashboard/modules/workspace-fs.js` used by workspace routes and agent `read_file`/`write_file`/`list_files`/`write_artifact` tools. On Linux: parent dir opened first, checked against real workspace root via `/proc/self/fd`; operation runs relative to that descriptor; opened files checked same way before any byte read/written; writes no longer truncate until descriptor verified. Elsewhere (Windows, macOS): parent's real path checked before/after; opened file must match `realpath` by device/inode (symlink-free path where inode unusable). Workspace file ops refused wherever `/proc` pinning unavailable, on every platform. `WORKSPACE_REQUIRE_PINNED_FS=0` (false/no/off, trimmed, case-insensitive) opts out for local dev only; ignored under `NODE_ENV=production` or non-loopback `HOST`; logs one startup warning; re-checked on every call. Under opt-out, read/write/delete/mkdir/rename can reach/change files outside workspace during directory swap; delete/mkdir/rename can already have taken effect when request fails; directory swapped/restored during listing not detected; local dev only. Recursive deletes first run read-only descriptor pass (depth cap 64, kernel-path checks) then delete, walking through descriptors on Linux (unpinned non-empty dir delete needs explicit `WORKSPACE_REQUIRE_PINNED_FS=0`); writes through hard-linked file refused; artifacts list/download use same checks (regular files only, bounded streams, handles released on client abort).

- **Workspace, content, output routes** check resolved path at each file operation.

- **Workspace file routes** (read, write, mkdir, git add/discard of file) refuse workspace root itself with `400 Invalid path`; previously root read returned `400 Path is a directory`, root mkdir returned success, root git add/discard acted on whole tree. `/workspace/ls` still lists root.

- **Workspace shell execution** (`/workspace/exec` and agent bash tool) off unless `WORKSPACE_EXEC=1`.

- **Workspace git and script calls use argument arrays** — workspace routes (commit, add, checkout, discard, search, push, pull) and website/content-gen PowerShell runners call `execFile` with argument lists; branch names starting with `-` or containing `..` refused; workspace, content-download, session-output paths checked against resolved base directory. New tests: `dashboard/tests/workspace-argv-git.js`, `dashboard/tests/content-download-containment.js`.

- **Repo-health workflow** pinned to shared kit `nitsuah/.github@a0df883`; older `7d3c243` kit shipped own `uv.lock` with msgpack 1.2.1 reported as this repo's advisory (GHSA-j586-36cw-2gc2).

- **Journeys workflow container** bumped to `playwright:v1.65.0-jammy` to match `@playwright/test` 1.65.0.

- **Dependencies** — Express 5 everywhere (root, dashboard, `tools/content-gen`, `tools/website`, `tools/tokeneconomizer`); dotenv 18 in MCP tool servers (loaded `quiet: true` to keep startup output unchanged); `hono` lockfile fix (moderate advisory) in tool servers; Playwright 1.65, Vitest 5.1, three 0.187, Vite 8.3.6.

- **Landing page**: quick start boots from fresh clone (required settings, sign-in, separate GPU command, PowerShell variants, success checks), current roadmap and feature cards, workspace screenshots, mobile Quick start link and skip link. README quick start lists same required values; `promo/spots.json` maps launch video and current features (#264).

- **The TokenEconomizer button** is an icon so phone session tabs stay visible; journey baselines include it (#277–#281).

- **Status-only TokenEconomizer panel** in top bar: shows disabled, unreachable, or enabled plus reported status fields. Shows no savings figure ("unmeasured") and has no actions (#250).

- **Unit tests for principal-auth**: `authenticate`, dev mode, `revalidate`, `authenticateToken`, `resolve`, `requireAuth`.

- **Unit tests** for `isOn`, `isTruthyEnv`, `EXEC_ROLES`, `isBuiltinEndpointKey`.

- **Unit tests for `dashboard/modules/session-turn.js`** (`dashboard/tests/session-turn-unit.js`) — covers `preflightTurn` handled path and safe-mode toggle, `ensureTurnTool` with empty `TOOL_SERVERS`, `finalizeReply` truncation and partial flag, `recordTurnError` error counting and events.

- **Logger unit test** — `dashboard/tests/logger-unit.js` covers `logStructured` routing (info→log, warn→warn, error→error, unknown→log), JSON payload shape (timestamp, level, eventType, data), timestamp parseability, data-field override semantics while preserving first-argument routing.

- **Tracing disabled unit test** — `dashboard/tests/tracing-disabled-unit.js` covers `initTracing`, `withSpan`, `recordEvent`, `getStatus`, `shutdown` when `OTEL_ENABLED` not set.

- **TokenEconomizer client module** — `dashboard/modules/token-economizer.js` and unit tests (`dashboard/tests/token-economizer-unit.js`) for status and microskills (#248).

- **TokenEconomizer integration** — Microsoft TokenEconomizer plugin for motor-pool. Reduces coding agent costs by learning from past sessions in a repository. Three mechanisms: micro-skills (repo-specific facts from repeated failures), tool pruning (removes unused tools/capability packages), failure-loop intervention (judge model detects stuck turns and injects redirects). Runs as composable tool service (`tool-tokeneconomizer` under `--profile tools`) and exposes CLI commands via plugin system: `status`, `microskills`, `toolprune`, `config`, `repomap`, `repos`, `doctor`. Data persists in `tokeneconomizer_data` volume. See https://github.com/microsoft/TokenEconomizer.

- **Event bus unit tests** — `dashboard/tests/event-bus-unit.js` covers emit/get/subscribe/publish, channel caps, history limits.

- **CI: adopt shared risk guard workflow** (#253).

- **CI: nightly journeys** pin moved to nitsuah/.github#472: report upload failure no longer files/closes issues.

- **CI: nightly journeys** use shared kit revision that runs tests and issue filing in separate jobs (nitsuah/.github#466).

- **CI: visual docs** generated by read-only job; separate job opens bot PR with SHA-pinned action.

- **CI: enforce risk guard** from trusted base-branch workflow after bootstrap.

- **CI: runs browser tests** in Playwright image matching installed test runner.

- **Fixed:** `prepareSessionForLlmCall` no longer returns apiKey in prepared session object. Callers now fetch apiKey directly from LLM_CONFIG.

- **`detect-profile.ps1`** now lists every host GPU (NVIDIA, AMD, Intel, or other) and distinguishes host inventory from container GPU access (#117).

- **Agent workspace file tools** (`read_file`, `write_file`, `list_files`) now resolve symbolic links and refuse any path whose real location is outside workspace, including dangling links.

- **Fixed:** workspace path resolution follows links before checking the root.

- **Dashboard session snapshots** now live in dedicated persistent volume; active sessions and message history survive container recreation. Dashboard also restarts unless explicitly stopped.

- **Fixed:** CORS middleware now validates Origin header against `CORS_ALLOWED_ORIGINS` allowlist. Unauthorized origins receive 403 Forbidden instead of being allowed.

- **Ollama remains the primary LLM service** rather than being advertised as an MCP connector. Selected 8B Q4 model tag valid in Ollama library; model manifest still unconsumed portfolio draft; runtime startup selection from `PRIMARY_LLM_MODEL`.

- **Docker builds** now use dashboard lockfile; refreshed tool dependency floors/lockfiles resolve current npm audit findings. Demo-mode routing test uses isolated unreachable model URL so endpoint discovery cannot consume its timeout.

- **`/api/health` and `/api/models`** now probe independent model providers concurrently and share runner catalog request between runner-backed models, so unavailable providers do not stack timeouts.

- **Health checks** now use OpenAI-compatible `/v1/models` path for OpenLLM and custom endpoints, while Docker Model Runner keeps `/models`; pending session snapshots flush at shutdown so debounce window does not discard latest state.

- **`OLLAMA_KEEP_ALIVE`** now configurable through Compose environment, retaining 30-minute default.

- **Tool-enabled developer, research, and website turns** now stream Ollama/OpenAI-compatible model text and completed tool results during turn; disconnects abort active model stream; strict output-filter modes still send only sanitized final reply.

- **Recorded three-pair local CPU Ollama comparison** for each tool-enabled experience: median visible first-token latency fell 59.8% for Developer, 62.6% for Research, 45.6% for Website; total-loop results and methodology in `docs/METRICS.md`.

- **Current setup docs** now match safe-mode implementation, `safechat` experience key, persisted session-end behavior, Compose invocation, NVIDIA-only GPU overlay; historical machine measurements labeled as snapshots.

- **Recorded short, capped 3B and 8B Ollama CPU probes** and combined resident-model memory reading; current AMD GPU not visible to this Windows Docker Desktop Ollama runtime.

- **Visual docs now regenerate screenshots**: workflow ran Playwright step guarded on `playwright.visual-docs.config.ts` that never existed, so only rendered diagrams. New `npm run capture:screenshots` reuses journeys (steps tagged `{ docs: '<feature-id>' }`) to write `docs/screenshots/<feature-id>.png` (9 new captures); README's visual-docs block now lists screenshots, replacing hand-written Screenshots section with absolute `blob/master` links.

- **Dashboard top bar** no longer clips second row at phone width; session tabs and workspace button reachable (#96).

- **Chat header session name** styled as heading button on dark theme instead of default white button (#97).

- **Fixed:** `slugifyWorktreeName` now uses linear-time character loop instead of regex replace chains.

- **Root lint and test configs** (`eslint.config.mjs`, `vitest.config.mjs`): flat ESLint config (recommended rules plus React hooks) over `dashboard/`, `scripts/`, `tests/`; Vitest for root `test/` suite. `npm run lint` and `npm test` now work from root and run in CI. Fixed handful of errors (redundant regex escapes, dead initial assignment, literal zero-width and NUL characters in `safety.js` regexes now written as escapes); existing unused-variable findings warnings for now.

- **Imps implementation plan** (`docs/IMPS-PLAN.md`): durable Postgres job queue with leases, principals/API tokens with per-owner visibility, sandboxed `imp-runner` (headless Claude Code via 9router, DinD for tests, runner-side push behind pre-push gate, GitHub App identity), dispatchers and PR-by-PR build-day sequence. TASKS P1 and 2026 Q4 ROADMAP section track it.

- **Rust rewrite assessment** (`docs/RUST-REWRITE-ASSESSMENT.md`): where resources actually go, why Rust port not worth it (trim Node app instead), lean-profile plan in three phases, scoped `motor-pool-lite` option if Rust wanted for its own sake, graded assessment of project.

- **Nightly journeys** (`tests/journeys/`, `.github/workflows/journeys.yml`, `npm run test:journeys`): 7 backend-free journeys (hub, chat, stack health and light mode, workspace file edit, task queue, git log, phone) with 11 visual baselines, tagged with feature ids in `promo/spots.json`. Dashboard bundle runs against mocked `/api` and silent WebSocket with fictional demo data and frozen clock. Failures become deduplicated `bot:journey` issues through shared `nitsuah/.github` harness with no AI. One-time review pass filed #96 (phone top bar clips session tabs) and #97 (unstyled session-name button).

- **Visual docs**: `docs/diagrams/architecture.mmd` and `task-lifecycle.mmd` (rendered to SVG, embedded in README under Architecture), `visual-docs` workflow re-renders them and opens bot PR, `promo/spots.json` links 16 features to existing screenshots, marks 22 non-visual features `visual: none`.

- **Visual showcase** (standard): `promo/spots.json` lists every shipped FEATURES.md entry and records existing launch video(s); feature-to-video and screenshot links empty, filled on next `/promo` run; Pages site loads shared expand kit (click-to-expand images, fullscreen button on videos).

- **Agent workspace sandbox** (`modules/workspace-sandbox.js`) — agents work in own checkout: dedicated `agent_workspace` volume seeded by one-shot `workspace-seed` service from read-only repo mount (`git clone` onto branch `agent/sandbox` plus source's uncommitted working tree, or filtered copy + `git init` when repo is itself a git worktree), never copying `.env*` secrets (templates like `.env.example` kept) or `node_modules`. Seeding staged, marked complete only at end; dashboard refuses to start on unseeded sandbox; non-empty directory that isn't sandbox refused rather than wiped. Tool calls can no longer edit host repo; editing real project stays explicit opt-in via `config/docker-compose.workspace.yml` (`WORKSPACE_SANDBOX=false`).

- **Chat test matrix** — `tests/chat-matrix.js` (unit, stub LLM, 268 cases): every experience × `/message` and `/stream` × expected/unexpected inputs and model behaviour (injection variants, role framing, PII in/out, harmful output, output cap, empty/500/mid-stream/split-chunk upstreams, unoffered tools, unparseable tool args, tool calls written as text, tool server down). `tests/e2e-chat-matrix.js` (`npm run test:e2e-chat`) runs same shape against live stack; replaces never-runnable `tests/test-chat.js` (UTF-16, CommonJS in ESM package).

- **GitHub Pages landing page** (`site/`, deployed by `.github/workflows/pages.yml`) promoting motor-pool's features, with 20s launch video, live screenshots, architecture overview and quick start. Screenshots copied from `docs/screenshots/` at build time.

- **OpenLLM endpoint** (`llm_openllm`, port 8082)

- **Ollama model loading performance audit** (`docs/MODEL_LOADING_AUDIT.md`) — passive log analysis of all 8 load events, bottleneck identified (`load_tensors: mmap=false`), honest assessment vs. ≥50% acceptance criteria (~17-23% average reduction from model swap, not 50%), ranked recommendations (GPU > selective loading > warmup).

- **Opt-in `ollama-warmup` compose service** (`warmup` profile) — one-shot container that pre-loads `PRIMARY_LLM_MODEL` during `docker compose up` so cold model load cost (~15-23s) hits at stack-start rather than first user chat message. Enable with `docker compose --profile warmup up ollama-warmup`. Opt-in second OpenAI-compatible endpoint for custom/fine-tuned HuggingFace models, gated behind `openllm` compose profile and `OPENLLM_ENABLED` flag, registered alongside Ollama and Docker Model Runner. See `docs/AI_STACK_STRATEGY.md`.

- **Device profile system** — three-tier hardware profiles (`minimal`/`laptop`/`desktop`) auto-select best default Ollama model based on GPU VRAM and system RAM. Set `DEVICE_PROFILE` in `.env` to override, or run `scripts/detect-profile.ps1 -Write` to auto-detect and write value. Profile definitions in `config/device-profiles.json`; active profile (name, GPU flag, model assignments) surfaced in dashboard System panel via `GET /api/docker/status`.

- **Custom LLM endpoint registry** (`CUSTOM_LLM_ENDPOINTS`) — add any number of OpenAI-compatible endpoints (OpenRouter, vLLM, LM Studio, etc.) via JSON array in `.env`. Each entry merged into endpoint registry at startup alongside Ollama and Docker Model Runner; dashboard endpoint selector and system panel update dynamically. API keys injected as `Authorization: Bearer` headers and reported as `hasApiKey: true` (key value never sent to frontend).

- **NVIDIA GPU compose overlay** (`config/docker-compose.gpu.yml`) — opt-in overlay enabling NVIDIA runtime + `deploy.resources.reservations.devices` for Ollama service. Apply with `docker compose --env-file .env -f config/docker-compose.yml -f config/docker-compose.gpu.yml up -d`. Prerequisites (NVIDIA drivers, Container Toolkit, Docker Desktop GPU support) documented in file header.

- **Hardware detection script** (`scripts/detect-profile.ps1`) — PowerShell script queries `nvidia-smi` and WMI to detect GPU VRAM and system RAM, recommends and optionally writes `DEVICE_PROFILE` value to `.env`. Run `.\scripts\detect-profile.ps1 -Write` for one-command setup.

- **Workspace file I/O** — agents can read, write, and git-commit files in user-declared host folder. Set `WORKSPACE_PATH` in `.env` and apply `config/docker-compose.workspace.yml` to bind-mount it at `/workspace`. New `/api/workspace/*` API routes: `GET /status`, `GET /ls`, `GET /read`, `POST /write`, `GET /git/status`, `POST /git/commit`, `POST /git/push` — all sandboxed to prevent path traversal. System panel gains file browser, breadcrumb navigation, changed-file list, commit message input, Commit + Push buttons. `GIT_AUTHOR_NAME`/`GIT_AUTHOR_EMAIL` env vars control commit attribution.

- **Plugin tools in agent runtime** — enabled plugin tools now merged into model's tool list for developer/research/website experiences (exposed as `<plugin>__<tool>` function-call names), so agent can call plugin tool on its own instead of only through manual `POST /api/plugins/:name/tools/:tool/invoke` HTTP endpoint. See `docs/API.md#plugins`.

- **CI unit-test gate** — `.github/workflows/ci.yml` now runs `npm run test:unit` before image build, so failing suite fails CI.

- **MCP container manager** — declarative `config/mcp-registry.json` registry; `GET /api/mcp-registry` lists containers with live health, `POST /api/mcp-registry/:key/ensure` JIT-starts one on demand, `POST /api/mcp-registry/:key/stop` stops it.

- **bb-mcp streaming UI** — `GET /api/mcp/:id/stream` SSE endpoint; `ToolStream` React component with fade-in tokens and animated typing indicator; Stream button in ToolWorkbench for bb-mcp sessions.

- **Multi-persona Blackboard selector** — Student/Instructor/Admin/Parent persona picker in SystemPanel BLACKBOARD MCP section; switching persona reloads and filters available tool list.

- **Content-gen Docker socket removal (security fix)** — `tool-content-gen` now a `tools`-profile sidecar wrapping MoneyPrinterTurbo HTTP API (runs separately on host, not in stack) via `MPT_API_URL`, instead of mounting `/var/run/docker.sock` to spin MPT up on demand; `generate_video` reports MCP tool error when MPT unavailable.

- **tmux multi-agent worktrees + plugin architecture** (#60) — parallel agents in isolated tmux windows/worktrees (gated by `AGENT_BOARD_ENABLE_TMUX` and exact-match `AGENT_BOARD_TMUX_ALLOWED_COMMANDS` allowlist); plugins register by file placement under `dashboard/config/plugins/`.

- **Coverage artifact** (#73) — CI uploads lcov report as workflow artifact; coverage raised to ≥80% statements (see `docs/METRICS.md`).

- **Rebrand: agent-board → motor-pool** — public-facing naming (README, docs, dashboard title/onboarding/3D hub, OTEL service name `motor-pool-dashboard`, npm package scopes `@motor-pool/*`, GitHub URLs `nitsuah/motor-pool`) now motor-pool. Deliberately unchanged for compatibility: `AGENT_BOARD_*` env vars, `agent_board` Postgres DB, `agent_board_*` localStorage keys, `agentboard` tmux session.

- **3D hub shows real hierarchy**: hub → provider (service/endpoint) → model → session, each tier on own ring, children on parent's bearing. Scene's topology key now parent→child link set, so re-parent (e.g. model moving under Ollama once detected) rebuilds it.

- **Input classification** follows session's safety mode: strict blocks full list (role-play/fictional framings included); standard and research block their own list plus standard core-injection floor — previously every experience used strict list, so e.g. "act as a code reviewer" was refused in Developer mode.

- **`ollama-init`** now also loads `PRIMARY_LLM_MODEL` into memory after pulling, so cold load (measured >2 min on WSL2 disk I/O) happens during `docker compose up` instead of timing out first chat message.

- **Developer and Research system prompts**: call tools only when request needs workspace/web access; `write_artifact` only when asked to save notes.

- **Agent instructions** (`.github/copilot-instructions.md`) now require closing tracked work in same PR: update `docs/TASKS.md`, `docs/ROADMAP.md` and this changelog before last push, and confirm `git diff origin/master...HEAD --stat` includes them before merge; added `.github/pull_request_template.md` with "Closes TASKS item(s)" checklist.

- **Dashboard dependency majors** (Sept 2026 Dependabot): React/React DOM 19.2 (#65, #70), Vite 8.2 (#68), `@vitejs/plugin-react` 6.1 (#66), Express 5.2 (#69), dotenv 18 (#67, #77), c8 12 (#71), `actions/upload-artifact` v7 (#74).

- **Planning docs reset for 2027** (`pmo-ff`): completed 2026 roadmap items condensed into FEATURES, open items carried into 2027 Q1, breadcrumb navigation + README docs index added for Obsidian vault mirror.

- **Archived** `docs/QUICK_REFERENCE.md`, `docs/README-orchestration.md`, `docs/MCP_SETUP.md` to `docs/archive/` — all three predated current compose service names and MCP/plugin architecture and were superseded by `README.md` and `docs/API.md`.

- **Removed** unused `GITHUB_ID`/`GITHUB_SECRET` build args, `ARG`/`ENV` lines and compose `environment` entries from `agent-dashboard` service, and their `.env.example` placeholders. Nothing in dashboard, tools or scripts read them; build args baked secret into image layers.

- **Fixed**: README Quick Start `cd`'d into `...\code\agent-board\config`, folder that doesn't exist after cloning per `docs/DEPLOYMENT.md` (`git clone .../motor-pool.git`); now uses `motor-pool\config` relative to clone's parent.

- **Fixed**: README/DEPLOYMENT quick-start commands used `--project-directory .`, making compose look for `.env` one directory above repo; dropped it everywhere (docs, `.env.example`, overlay headers, ToolWorkbench hint) and added missing `.env` copy step. Screenshots re-captured from rebranded UI.

- **Fixed**: Quick Start commands in README updated to run compose from `config/` directory without `--project-directory`.

- **Fixed**: Hub experience chips (Developer/Researcher/Safe Chat/Content Studio/Website Agent) all created Developer session: `createSession` ignored experience key chip passed and always used previously selected one.

- **Fixed**: 3D hub: Ollama-served model nodes (e.g. `llama3.2`) linked straight to hub instead of Ollama service serving them, and sessions orbited close to hub. Models now attach to service whose resolved URL (or backend type) matches endpoint — running or not — and sessions sit outermost.

- **Fixed**: `/stream`: tokens split across TCP chunks dropped (now line-buffered); empty upstream showed blank bubble (now placeholder sent); errors preparing LLM call left stream hanging; client disconnects detected on `req` `close` (fires once body read on current Node) rather than `res` `close`.

- **Fixed**: Agent loop: unparseable tool-call arguments threw and failed whole turn — now returned to model as tool error; tool call model writes as plain JSON text (common with small Ollama models) executed when it names offered tool, instead of shown to user as reply. Every call gets one id up front, history replayed in endpoint's shape (OpenAI: `id`, `type: function`, JSON-string arguments, matching `tool_call_id`), so OpenAI-compatible backends accept follow-up request.

- **Fixed**: Site `og:image` now absolute URL so link previews render.

- **Fixed**: Metrics drawer showed `…` placeholders forever: metrics only fetched for retired `metrics` tab, never when drawer opened.

- **Fixed**: `config/docker-compose.yml` mixed two incompatible relative-path conventions (build contexts resolved from compose file's own directory; `env_file`/volume entries assumed `--project-directory .`), so README's own Quick Start command failed every build. All paths now resolve consistently from `config/`.

- **Fixed**: `scripts/setup-docker-stack.ps1` cd'd into `motor-pool` directory that doesn't exist for anyone who cloned this repo under its real name.

- **Security**: TokenEconomizer wrapper read-only and private. Removed `POST /exec` and generic per-subcommand routes; service now exposes fixed table of read-only commands (`status`, `microskills`, `toolprune` show/measure, `config` show, `repomap`, `repos` list, `doctor`) selected only by enum values, with mutating operations returning `403`. `/health` no longer reports paths or settings. Binds to `127.0.0.1` by default; in compose publishes no host port and sits on dedicated `tokeneconomizer-network` shared only with dashboard. New tests: `test/tokeneconomizer-readonly.test.mjs`.

- **Security**: `POST /api/sessions/:id/stream` bypassed safety layer. Chat UI streams by default, but stream route never ran prompt handlers, input classification/blocking, PII redaction or output sanitization — injections reached model and strict-mode output unfiltered. Both chat routes now share one pipeline (`modules/session-turn.js`); in modes with active output filters (strict) the stream buffers and sends only sanitized reply.

- **Security**: Agents' default workspace was host repo itself (`../:/workspace:rw`); 3B model truncated `README.md` from "reply with one word" prompt. Agents now default to isolated sandbox checkout (see Added).

- **Security**: Agent container no longer mounts repo (`/workspace-root`) in base stack — only trusted-dev docker-control overlay does — so model-run shell commands can't reach host repo mount or its `.env`; agents work in separate, secret-filtered `agent_workspace` checkout instead (CWE-200).

- **Security**: `bash` agent tool ran with dashboard's full environment, so `env` or `echo $GITHUB_SECRET` exposed every `.env` secret; now gets only `PATH`, `HOME`, locale and git identity variables.

- **Security**: `/stream` cancels upstream model request when client disconnects before first token, records turn as ended instead of leaving session `running`.

## Verified Runbook (PMO 2026-09-24)

> Commands verified during the 2026-09-24 PMO audit (`agent/reports/pmo-audit-2026-09-24.md` §7). **obn-review: keep this section when refreshing the summary.**

- `docker build --target test -t motor-pool-test . && docker run --rm motor-pool-test npm run test:unit`
- Image size ~2.1 GB (includes Ollama + models), build ~7 min.

<!-- vault-links:start -->
## Vault links

_Generated by `scripts/build-vault-indexes.py`; edits inside this block are overwritten._

- Docs: [[repos/motor-pool/README|README]] (every doc hangs off its Docs Index)
- Overview: [[projects/KB/motor-pool-overview|KB overview]]
- Latest High-LOC report: [[reports/eng-loc-high-LOC-agent-board-2026-06-28|2026-06-28]] (older ones chain from it)
- Latest LOC report: [[reports/eng-loc-motor-pool-2026-12-03|2026-12-03]] (older ones chain from it)
- Latest MINI report: [[reports/eng-mini-agent-board-2026-10-02|2026-10-02]] (older ones chain from it)
- Other mirrored docs the README doesn't link (3): [[repos/motor-pool/docs/SECURITY-ADVISORIES|docs/SECURITY-ADVISORIES]] · [[repos/motor-pool/docs/archive/README|docs/archive/README]] · [[repos/motor-pool/tests/journeys/README|tests/journeys/README]]
<!-- vault-links:end -->
