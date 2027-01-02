# Async integrations

> 🧭 [stash](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · [Changelog](./CHANGELOG.md) · [Metrics](./METRICS.md) <!-- nav -->

How the personal async setup uses each outside app: what it's for, what drives it, where its state lives, and which secret **names** it needs. This repo is public, so: secret names only (never values, tokens or connection strings), no email addresses, no personal finance, health or household detail. The full, private state lives in Neon (see [State](#state-and-backups)).

Last reviewed: 2027-01-02.

---

## Operating model

- **Lean mode (since 2026-11-28).** Assume any AI platform can vanish tomorrow. Assistants are builders and coordinators, not the runtime. The work runs in tools that keep going without them.
- **GitHub is the backbone.** Recurring work becomes deterministic code: scripts in this repo, GitHub Actions in `nitsuah/.github`, and local jobs through [ROUTINE-RUN](../agent/prompts/ROUTINE-RUN.md) (model only when a zero-model pre-step sees changed data). See the "Routines to deterministic CI" section of [TASKS](./TASKS.md).
- **Google Calendar is the only reminder source.** Dated items go on the calendar, not in an assistant scheduler.
- **Todoist holds durable checklists**; Make and IFTTT run watches and digests; Neon holds agent state.
- **Drafts before anything goes out.** No send, post, publish, purchase, booking or signature without an explicit yes on the exact text or action.
- **Auth order:** OAuth connect card, then MCP connector, then API key, then password last. Secret values are pasted by the owner only. Infisical (free, one project per app) is the planned secrets manager.
- **Moles:** prompting a product's own built-in AI (Lovable, Figma Make, Gamma, Canva) to do the work on its free tier. One small prompt at a time from a written brief, cost logged, nothing published or connected without a yes.
- **Code changes go through imps first**: one `imp:ready` issue with an `<!-- imp-brief -->` comment becomes one small PR (contract in `nitsuah/.github/imps`). Repos are PR-only.

---

## App map

"Driven by" is what makes the app act. "State" is where the durable record lives.

### Core (reminders, tasks, watches)

| App | Used for | Driven by | State | Secret names |
|---|---|---|---|---|
| Google Calendar (2 accounts) | Every dated reminder: bills and renewals, move dates, car dates (on the personal account's calendar), monthly maintenance session | Owner; assistants add events on request | Calendar itself | none (OAuth) |
| Gmail (3 inboxes: main, personal, school) | Inbox pruning, decision-ready summaries, drafts only | Assistant on request; Make digests; IFTTT watches | Mailboxes; drafts folder | none (OAuth) |
| Todoist | Durable checklists. Projects: `Master plan` (a section per lane), a household checklist, `Repo maintenance (Austin-only)` for steps only the owner can do | Owner; assistants via connector | Todoist | none (OAuth) |
| Make (free plan, 2 of 2 scenarios used) | `Minion - Morning digest` (weekdays 7:45 ET) and `Minion - Weekly roll-up digest` (Sun 5:45 PM ET): read the three inboxes and both calendars, write to a Make data store | Make scheduler | Make data store (nothing reads it yet; an email step was proposed) | none (Make-side Google connections) |
| IFTTT | Mail watches: C10 shipper mail in the personal inbox sends a phone notification; vendor quote replies append a row to the `Vendor replies` Google Sheet (replaced a weekday assistant routine) | IFTTT triggers (about 33 credits per run) | Phone notifications; Google Sheet | none (IFTTT-side connections) |
| Google Drive / Sheets | Backups and handoffs: `Grok Bot backups` (per-lane subfolders + the rebuild prompt), move-out folder, `Vendor replies` sheet, assistant state snapshots | Owner; assistants on request; IFTTT | Drive | none (OAuth) |

### State and code

| App | Used for | Driven by | State | Secret names |
|---|---|---|---|---|
| Neon | Shared agent state (project `moneymakers`) plus app databases (overseer/vigil, vhs, kryptos, motor-pool, skyview) | Agents via connector; apps via env | See [State](#state-and-backups) | `NEON_DATABASE_URL` (per app, in its host's env / Infisical) |
| GitHub + Actions | Repos, PRs, imps, `Repo health` reusable workflow (weekly LOC, root hygiene, osv-scanner; one `bot:repo-health` issue per repo), `imps watchdog` (hourly heartbeat check), journeys, visual-docs, risk-guard | Cron and PR events; imps on the owner's machines | Repos, issues, workflow summaries | `IMPS_GITHUB_TOKEN`, `RISK_GUARD_APP_PRIVATE_KEY`; `GIST_TOKEN` (resume gist sync) |
| 9router (local) | Routes imps and local routines to free models | Owner's machines | Local config | proxy key in local settings only |
| Claude (cloud routines / Claude Code) | Morning brief and check-ins; one-off work; `daily-brief` cloud routine (see [routines-backup](../agent/routines/routines-backup.md)) | Schedules on claude.ai; owner | This repo's `agent/` tree; Neon | `VIGIL_MCP_KEY` (vigil open-work API) |

### Hosting (separate lane: no deletions without the owner's yes)

| App | Used for | State | Secret names |
|---|---|---|---|
| Cloudflare | Pages/Workers/DNS for nitsuah.io and most apps (facts in `nitsuah/.github` `docs/ops/infra-facts.md`) | Cloudflare | per app, e.g. `GITHUB_SECRET` (gh-vigil Worker) |
| Netlify (2 teams) | Legacy hosting, exited; team on Free since about 2026-12-25; leftover sites stopped, not deleted | Netlify | none new |
| Vercel | arcade, farm site | Vercel | per project env |
| Render | kryptos database host | Render | per service env |

### Mole targets and creative

| App | Used for | Limits to respect | State |
|---|---|---|---|
| Lovable | App-builder mole (AI Usage Tracker, paused) | about 5 free credits/day, reset 8 PM ET | Neon `agent_notes` |
| Figma | FigJam diagrams, brand tokens; Make-agent prototype for merman | free MCP tier about 20 calls/month | Neon `media_assets`, `limits`; Drive `Grok Bot backups/Design` |
| Gamma | Private decks (portfolio, merman case study) | credits do **not** refill | same as Figma |
| Canva | Private graphics (launch post, banner, brand board) | free tier | same as Figma |
| Framer | merman landing page draft | don't publish without a yes | same as Figma |
| Buffer | Social scheduler, 3 channels | drafts only while the posting hold is on | Neon `social_posts` (all `draft`) |
| ElevenLabs, Tavily | Free-tier voice and research | per-plan credits | none |

### Connected, no owner yet

Sentry, HubSpot, Fathom, Apify, Calendly. Use as needed; no automation depends on them.

---

## State and backups

Neon project `moneymakers` (`divine-surf-90579532`, database `neondb`). The compute is archived while idle and wakes on connect.

| Schema | Tables | Holds |
|---|---|---|
| `public` | `agents`, `agent_notes` | Agent registry; per-agent handoffs by `topic` / `key` (e.g. topic `rebuild`, key `rebuild-prompt`) |
| `public` | `tasks`, `ops_log`, `apps`, `campaigns`, `social_posts`, `social_channels`, `media_assets`, `metrics`, `limits`, `hookups`, `monitor_targets`, `monitor_checks` | Ops and marketing state; `limits` = quotas and when to retry; `hookups` = connected systems and how to reconnect |
| `public` | `projects`, `ideas`, `experiments`, `money_events`, view `project_pnl` | MoneyMakers experiments ([MM](../agent/projects/MM/README.md)) |
| `public` | `coach_state`, `coach_daily_checkin` | Personal check-in lane |
| `finbot` | `subscriptions`, `reminders`, `snapshots`, `decisions`, `docs` | Finance lane (reminders link to Calendar and Todoist ids) |
| `garage` | `vehicles`, `shipments`, `quotes`, `tasks`, `events`, `documents`, `parts`, `repair_items`, `service_providers`, `vehicle_specs` | Vehicle logistics; column comments forbid addresses, card data and secrets |

Conventions: additive changes only; back up before a drop or rename (`<table>_bak_YYYYMMDD` or a branch); idempotent migrations; attribute writes via `agents.slug`; no secrets in rows. Branches `backup-pre-<lane>-2026-11-28` (finbot, jobot, design, marketing-state, mariam-state, garage) were taken before the lean-mode writes. Keep them unless the owner says otherwise.

Other durable copies: Drive `Grok Bot backups` (rebuild prompt v1, Design handoff and asset manifest) and the assistant state snapshot in Drive.

---

## Adding or changing an integration

1. Prefer a deterministic path: a script here or a GitHub Action in `nitsuah/.github`. Use Make or IFTTT when the trigger lives in a SaaS app (new mail, new row).
2. Build the whole automation first, then authorize every step that needs auth in one pass.
3. Record it in the table above (used for, driven by, state, secret names) and, if it replaces a routine, archive that routine's backup under `agent/routines/archive/`.
4. Put any reminder it needs on Google Calendar, not in the automation.
5. If Make's two free scenarios are used up, pick another free tool rather than dropping the idea.
