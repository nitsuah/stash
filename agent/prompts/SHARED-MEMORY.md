# Shared Memory Protocol (Neon)

> Lightweight cross-chat and cross-agent continuity. This protocol is opt-in by value, not a transcript logger.

## Purpose

Use the shared Neon knowledge base to preserve durable, non-obvious context that would otherwise be lost between chats, models, agents, or account changes. The database is a compact working-memory layer, not a second conversation archive.

**Preferred store:** Neon project `moneymakers`, existing table `public.agent_notes`.
**Topic namespace:** use a specific topic such as `chatgpt-continuity`, `project:<repo>`, `architecture:<system>`, or `agent-protocol`. Do not create tables for ordinary knowledge capture.

## When to write

Write only when the interaction produces something durable and useful beyond the current answer, such as:
- a decision, constraint, preference, or operating rule likely to matter again;
- a verified architectural fact, integration detail, or non-obvious debugging lesson;
- a reusable procedure, failure mode, test insight, or resolved trade-off;
- a meaningful project milestone or changed status that is not already recorded.

Do **not**** write**:
- routine answers, generic explanations, transient brainstorming, or facts easy to infer;
- a duplicate of a repo README, issue, PR, Stash note, or existing Neon note;
- speculative claims, unverified review findings, or raw conversation transcripts;
- sensitive personal information, credentials, tokens, connection strings, private keys, or secrets.

If nothing meaningfully additive emerged, do nothing. Never create a note merely to prove the protocol ran.

## Lightweight write path

1. Search the relevant topic/key in Neon before writing. If an equivalent note exists, update it only when the new information materially improves or corrects it.
2. Prefer one concise note per durable concept. Typical body: 3–10 bullets, usually under 1,200 characters. Keep details in the canonical GitHub/Stash artifact and store a short summary plus its link.
3. Use stable keys and idempotent upserts. Suggested key format: `<concept-slug>`; do not add dates to keys unless the note is intentionally a dated snapshot.
4. Set `scope='shared'` only for information appropriate for the user's connected agents. Use `private` where supported and appropriate; if scope/privacy is uncertain, do not write.
5. Add a small set of useful tags. Set `expires_at` only for genuinely time-bound facts; durable learnings should not expire.
6. Include provenance in the body when useful: source repo/path, issue/PR URL, commit SHA, observation date, and confidence (verified / inferred / unverified). Never imply a live state is current without a timestamp.
7. After writing, verify the affected row and report briefly what was saved. Do not print large note bodies back into chat.

## Retrieval path

Retrieve only when it can materially improve the current task:
1. Search the narrowest relevant topic/key or tags.
2. Read only the matching note(s); avoid loading the entire KB.
3. Treat notes as hints and historical context, not authority over current source, user instructions, live GitHub state, or current tool output.
4. Revalidate volatile details (PR state, CI, security advisories, job status, infrastructure, prices, schedules) before acting.
5. If a note conflicts with current evidence, prefer current evidence and update the note with provenance.

For a new chat/model, start with the manifest key `backup-manifest-and-limitations-2027-01` under topic `chatgpt-continuity`, then load only the relevant profile/project/governance notes.

## Data placement

- **Stash/GitHub:** durable, human-readable source of truth for architecture, decisions, procedures, and long-form project knowledge.
- **Neon `agent_notes`:** concise cross-agent memory, indexes/summaries, non-obvious learnings, and current working context.
- **Neon `ops_log` / agent state:** operational events, heartbeats, leases, and transient execution records; do not mix these into curated notes.
- **GitHub issues/PRs:** work coordination, review discussion, code history, and authoritative implementation evidence.

When a durable note already lives in Stash, Neon should normally hold only a short pointer/summary, not a full copy. Prefer a Stash path or GitHub URL as provenance.

## Tool and safety behavior

- Use an available authenticated Neon connector/API when present. Do not ask the user to paste credentials or connection strings into chat.
- Never guess project IDs, table names, columns, tool names, or schemas. Inspect existing schema first.
- Never run migrations, DDL, destructive SQL, broad deletes, or bulk rewrites as part of memory capture. Use narrowly scoped SELECT and INSERT/UPDATE upserts only.
- Never write secrets or private vault content into a shared scope.
- Do not create a scheduled routine for every chat. Run this small decision check at natural task completion or handoff; skip it when no durable learning exists.
- If Neon is unavailable, continue the task and leave a concise note in the response that memory could not be synced. Do not queue an unbounded retry loop.

## Minimal completion check

Before ending a substantial task, ask internally:
1. Did we learn or decide something durable and non-obvious?
2. Is it absent or materially incomplete in the relevant store?
3. Can one short, sourced note help a future GPT/agent?
4. Is the scope safe to share?

Only if all answers are yes, upsert and verify the note. Otherwise, do nothing.
