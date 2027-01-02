# Personal Agent System

Agent prompts for personal operations and a product delivery pipeline.
Each prompt defines a specific role, operating rules, and expected outputs.
Use as system prompts in Claude.ai or load via the Anthropic SDK.

---

## Personal Agents

| Agent   | File                                       | Purpose                                                          | Cadence             |
| ------- | ------------------------------------------ | ---------------------------------------------------------------- | ------------------- |
| CFO     | [projects/Finance.md](projects/Finance.md) | Track finances, runway, CDs; generate weekly financial summaries | Weekly or on-demand |
| Career  | [projects/Career.md](projects/Career.md)   | Evaluate job listings, draft outreach, track applications        | When job-hunting    |
| Builder | [projects/Builder.md](projects/Builder.md) | Find leads, close web design clients, manage project pipeline    | When building       |

---

## Delivery Pipeline Agents

| Agent             | Prompt                                     | Purpose                                                                                     |
| ----------------- | ------------------------------------------ | ------------------------------------------------------------------------------------------- |
| PMO               | [prompts/PMO.md](prompts/PMO.md)           | Audit products, maintain ROADMAP/TASKS, enforce governance                                  |
| Intake            | [projects/Intake.md](projects/Intake.md)   | Convert findings into prioritized, acceptance-ready tasks                                   |
| Software Engineer | [prompts/ENG.md](prompts/ENG.md)           | Implement features, refactor, fix bugs                                                      |
| DevOps            | [prompts/OPS.md](prompts/OPS.md)           | Validate infra, CI/CD, ship via branch + PR                                                 |
| QA                | [prompts/QA.md](prompts/QA.md)             | Verify quality, prevent regressions                                                         |
| Security          | [prompts/SECURITY.md](prompts/SECURITY.md) | Reconcile security PRs/advisories against current upstream, prove fixes, disclose privately |
| Oncall            | [prompts/Oncall.md](prompts/Oncall.md)     | Incident response, user feedback triage                                                     |
| Automation        | [prompts/AUTO.md](prompts/AUTO.md)         | Internal tooling and workflow automation                                                    |
| Growth            | [prompts/Growth.md](prompts/Growth.md)     | Monetization, adoption, growth experiments                                                  |

**Recommended flow:** PMO → Intake → ENG → OPS → QA → Oncall → loop

---

## Reusable Prompt Modules

| Module   | File                                     | Purpose                                                           |
| -------- | ---------------------------------------- | ----------------------------------------------------------------- |
| DAILY    | [prompts/DAILY.md](prompts/DAILY.md)     | Daily standup and planning prompt                                 |
| HANDOFF  | [prompts/HANDOFF.md](prompts/HANDOFF.md) | Structured handoff template between agents                        |
| CLEANUP  | [prompts/CLEANUP.md](prompts/CLEANUP.md) | Codebase cleanup and housekeeping prompt                          |
| MINI     | [prompts/MINI.md](prompts/MINI.md)       | Lightweight engineering task runner for low-cost model delegation |
| TEST     | [prompts/TEST.md](prompts/TEST.md)       | Test strategy and coverage prompt                                 |
| LOC      | [prompts/LOC.md](prompts/LOC.md)         | LOC analysis automation for the delivery pipeline                 |
| TIRE     | [prompts/TIRE.md](prompts/TIRE.md)       | Tire-kick evaluation prompt for new tools/libraries               |
| PROMO    | [prompts/PROMO.md](prompts/PROMO.md)     | /promo skill RSI log: per-run findings and the rules they became  |
| JOURNEYS | [prompts/JOURNEYS.md](prompts/JOURNEYS.md) | Nightly no-AI "AI user" journeys: inventory, prompts, run + metrics log |
| IMPS     | [prompts/IMPS.md](prompts/IMPS.md)         | Headless issue→PR workers: inventory, triage/RSI prompts, kit wiring (code stays in nitsuah/.github/imps) |

---

## Per-Repo Context Files

The `repos/` directory contains per-repository context files loaded alongside agent prompts. Each `.md` file gives an agent background on a specific repo's architecture, conventions, and current state.

Each tracked repo has a hub at `repos/<repo>.md` (a synthesis kept current by the daily routine) plus a mirror of its docs under `repos/<repo>/`. The full, generated list is the Repos line in [[VAULT-MAP]]; the registry behind it is the Tracked table in [projects/scope.md](projects/scope.md).

---

## How To Use

**In Claude.ai:**
1. Start a new conversation.
2. Paste the contents of the relevant `.md` prompt as your first message, or set it as a Project Instruction.
3. If you need repo-specific context, also paste the relevant `repos/<repo>.md`.

**Via Anthropic SDK:**
```python
import anthropic

with open("agent/prompts/PMO.md") as f:
    system_prompt = f.read()

client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-opus-4-5",
    max_tokens=8096,
    system=system_prompt,
    messages=[{"role": "user", "content": "Audit the stash repo and update ROADMAP.md."}]
)
```

---

## Additional Documentation

See [REPO-README.md](REPO-README.md) for the repo overview.
See [projects/scope.md](projects/scope.md) for the full project scope definition.

## Vault Linking Conventions

The vault has no flat INDEX files. Every note hangs off the hub it belongs to, a few hops from [VAULT-MAP.md](VAULT-MAP.md), the vault home. `scripts/build-vault-indexes.py` derives all of these links from file names, so anything that writes a note only has to name it right:

| Write to | Linked from |
|---|---|
| `reports/<kind>-<repo>-<date>.md` (`eng-loc`, `eng-mini`) | `repos/<repo>.md` hub (latest) + prev/next chain |
| `reports/<kind>-<date>.md`, `reports/cloud/<routine>/<routine>-<date>.md` | VAULT-MAP (latest) + prev/next chain |
| `notes/<YYYY-MM-DD>.md`, `notes/<YYYY>-W<ww>.md` | VAULT-MAP (latest) + prev/next/week chain |
| `projects/<Folder>/<doc>.md` | folder hub: `projects/<Folder>.md` if it exists, else `projects/<Folder>-hub.md` (stub created) |
| `projects/KB/<repo>-overview.md` | `repos/<repo>.md` hub |
| `projects/<doc>.md`, `repos/<repo>.md` | VAULT-MAP |

Rules for agents and routines:

- **Names must be unique and say what the note is.** The graph labels each node with its file name, and a bare `[[name]]` picks one of several notes that share a name. Prefix generic names: `daily-email-2026-09-25`, not `2026-09-25`; `LOC-hub`, not a second `LOC`. The one exception is the upstream `README`/`ROADMAP`/... mirrored under `repos/<repo>/`, which keep their GitHub names; link to them by full path.
- Never hand-edit a `<!-- nav -->` line or a `<!-- vault-links:start/end -->` block. They're regenerated.
- Scripts in `scripts/` are listed in VAULT-MAP with their own one-line description, so start every new script with one: a Python docstring, a PowerShell `.SYNOPSIS` or `<#` block, or a shell comment. Only runtime output (`logs/`, plugin data, scratch `*.txt`) is hidden from the vault, in `.obsidian/app.json`.
- **Properties.** The generator owns `kind`, `repo` and `date` in frontmatter (for example `kind: eng-loc`, `repo: kryptos`). The views in `vault-views.base` are built on them, so don't hand-edit those three keys.
- **Renames and aliases.** Record a repo rename once, as "formerly `old-name`" in `projects/scope.md`'s Tracked table. The generator maps old report names to the current hub and writes the old name into the hub's `aliases:`, so searches and links for the old name still resolve.
- **Topics.** `topics/topic-<name>.md` are cross-repo maps by subject (deployment, auth, MCP, testing, ...). Each defines its own `match:` pattern in frontmatter, and the generator lists matching notes grouped by repo. To add a topic, add a note; to tune one, edit its pattern.
- **Hand-written notes** start from a template in `templates/` (Templater: *Create new note from template*), which asks for the parent hub and writes `up:`.
- **Archive.** Daily and weekly notes older than last month move to `notes/archive/YYYY-MM/` on the next generator run. Link dated notes by bare name (`[[2026-09-16]]`), not by path, so the link survives the move.
- A note that fits no row above gets `up: "[[parent]]"` frontmatter. Obsidian counts that as a link.
- Link to what the content actually depends on, in the body. Don't add "see also" lists to reach coverage.
- Links inside mirrored repo docs are fixed **upstream** with `scripts/fix-doc-links.py <repo>` (the PMO audit runs it). Links in vault notes are fixed with `scripts/fix-doc-links.py --vault --write`.
- `python scripts/find-orphans.py --check` fails when a note outside the `repos/<repo>/` mirrors can't be reached from VAULT-MAP, or when two such notes share a name. It also counts unresolved links (ghost nodes).


## Cross-Chat Shared Memory

Use [prompts/SHARED-MEMORY.md](prompts/SHARED-MEMORY.md) as a lightweight, model-agnostic protocol for storing durable, non-duplicative learnings in the existing Neon `moneymakers.public.agent_notes` table. It is a completion-time decision check, not a transcript logger or per-chat scheduled routine. Load it when an agent has access to Neon or is doing work likely to create durable cross-agent context.
