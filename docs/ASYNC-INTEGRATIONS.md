# Async integrations

> 🧭 [stash](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · [Changelog](./CHANGELOG.md) · [Metrics](./METRICS.md) <!-- nav -->

Capability-level map of how the async setup uses outside apps: what each is for, what drives it, where its state lives, and which secret **names** it needs. This repo is public, so this page stays generic: no secret values, no account topology, no schedules, and no personal workflows. Account details, lane specifics and handoffs live in the private vault and the agent-state database.

Last reviewed: 2027-01-02.

---

## Operating model

- **Lean mode.** Assume any AI platform can vanish tomorrow. Assistants are builders and coordinators, not the runtime. The work runs in tools that keep going without them.
- **GitHub is the backbone.** Recurring work becomes deterministic code: scripts in this repo, GitHub Actions in `nitsuah/.github`, and local jobs through [ROUTINE-RUN](../agent/prompts/ROUTINE-RUN.md) (model only when a zero-model pre-step sees changed data). See the "Routines to deterministic CI" section of [TASKS](./TASKS.md).
- **The calendar is the only reminder source.** Dated items go on the calendar, not in an assistant scheduler.
- **A task app holds durable checklists**; no-code automation tools run watches and nudges; a Postgres database holds agent state.
- **Drafts before anything goes out.** No send, post, publish, purchase, booking or signature without an explicit yes on the exact action.
- **Auth order:** OAuth connect, then MCP connector, then API key, then password last. Secret values are entered by the owner only. A secrets manager (Infisical) is planned.
- **Moles:** prompting a product's own built-in AI to do the work on its free tier, one small prompt at a time from a written brief, with nothing published or connected without a yes.
- **Code changes go through imps first**: one `imp:ready` issue with an `<!-- imp-brief -->` comment becomes one small PR (contract in `nitsuah/.github/imps`). Repos are PR-only.

---

## App map

"Driven by" is what makes the app act. "State" is where the durable record lives.

### Core

| App | Used for | Driven by | State | Secret names |
|---|---|---|---|---|
| Google Calendar | All dated reminders | Owner; assistants on request | Calendar | none (OAuth) |
| Gmail | Inbox pruning, decision-ready summaries, drafts | Assistants on request; automation tools | Mailboxes | none (OAuth) |
| Todoist | Durable checklists, one section per lane | Owner; assistants; automation tools | Todoist | none (OAuth) |
| Make | Scheduled digests and nudges that read mail, calendar and tasks | Make scheduler | Make data stores / email to the owner | none (Make-side OAuth) |
| IFTTT | Event-driven mail watches (phone notification, sheet row) | IFTTT triggers | Notifications; Google Sheets | none (IFTTT-side OAuth) |
| Google Drive / Sheets | Backups, handoff docs, logs written by automations | Owner; assistants; automation tools | Drive | none (OAuth) |

### State and code

| App | Used for | Driven by | State | Secret names |
|---|---|---|---|---|
| Neon | Shared agent state, plus each app's own database | Agents via connector; apps via env | Neon | `NEON_DATABASE_URL` (per app, in its host's env) |
| GitHub + Actions | Repos, PRs, imps, reusable `Repo health` workflow, `imps watchdog`, journeys, visual-docs, risk-guard | Cron and PR events; imps runners | Repos, issues, workflow summaries | `IMPS_GITHUB_TOKEN`, `RISK_GUARD_APP_PRIVATE_KEY` |
| 9router (local) | Routes imps and local routines to free models | Owner's machines | Local config | none in this repo |
| Claude | Briefs, check-ins and one-off work; cloud routines (see [routines-backup](../agent/routines/routines-backup.md)) | Schedules; owner | This repo's `agent/` tree; Neon | `VIGIL_MCP_KEY` |

### Hosting (separate lane; no deletions without the owner's yes)

| App | Used for | Secret names |
|---|---|---|
| Cloudflare | Pages, Workers and DNS for most apps | per app, in Worker/Pages env |
| Netlify | Legacy hosting, being exited | none new |
| Vercel | A few static sites | per project env |
| Render | One database host | per service env |

### Mole targets and creative (on request only)

| App | Used for | Watch out for |
|---|---|---|
| Lovable | App-builder mole | daily free-credit cap |
| Figma, Gamma, Canva, Framer | Private diagrams, decks, graphics, landing drafts | free-tier quotas; some credits don't refill; nothing published without a yes |
| Buffer | Social scheduler | drafts only while posting is on hold |
| ElevenLabs, Tavily | Voice and research | per-plan credits |

---

## State

Agent state lives in a Neon Postgres project. Shared tables hold an agent registry, per-agent handoff notes keyed by topic, tasks, an ops log, quota limits and connected-system records; each personal lane keeps its own schema. Conventions: additive changes only; back up (table copy or branch) before a drop or rename; idempotent migrations; attribute writes to an agent; no secrets in rows. Project ids, branch names and table contents stay in the private vault.

---

## Adding or changing an integration

1. Prefer a deterministic path: a script here or a GitHub Action in `nitsuah/.github`. Use Make or IFTTT when the trigger lives in a SaaS app.
2. Build the whole automation first, then authorize every step that needs auth in one pass.
3. Add a capability-level row above (used for, driven by, state, secret names). Keep account details and schedules in the private vault. If it replaces a routine, archive that routine's backup under `agent/routines/archive/`.
4. Put any reminder it needs on the calendar, not in the automation.
5. If a free tier's limit is reached, pick another free tool rather than dropping the idea.
