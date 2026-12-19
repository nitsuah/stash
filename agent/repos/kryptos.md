---
kind: repo-hub
repo: kryptos
---

# kryptos

> Reviewed: 2026-12-02

## Overview

Python cryptanalysis research toolkit for solving the Kryptos CIA sculpture puzzle. K1, K2, K3 are solved; K4 remains unsolved. Implements Vigenère, Hill cipher, transposition, masking, Berlin Clock, Quagmire I–IV, Beaufort, and composite pipeline attacks with autonomous Q/OPS/SPY agent system, FastAPI dashboard, React SPA, Neon PostgreSQL persistence, and turbovec RAG semantic search.

## Current Goals / Roadmap Focus

Roadmap has advanced well past the Q1 2027 dashboard/API phases previously tracked here — those are now Phases 1–5 (all ✅) in `docs/ROADMAP.md`, superseded by a "Physical/Geometric Pivot" (Phases 6–8):

Phases 1–5 (foundational attacks, dashboard, API, validation, K1–K3 tooling): ✅ all complete.

Phase 6 — Physical/Geometric Pivot: ✅ Complete (2026-09-01). 13 of 15 code-executable research-brief items implemented and run against real K4 — 24-column geometric permutation front-end, precise WGS84 geodesy (Mengenlehreuhr→Weltzeituhr bearing), Nov 9 1989 Berlin Wall clock state, Myszkowski/Trifid ciphers, SA substitution search, P2/P5/P6 executed for real for the first time. All null (2.6M+ candidates across Phases 6–7).

Phase 7 — Shape-changing transposition + solar-geometry "shadow of the word" hypothesis: ✅ Complete (2026-09-01). World Clock city-list keyword source grown to 130/146 confirmed names; cross-vector consensus scoring built; scheduled overnight sweep runner built. All null.

Phase 8 — Primary-source sourcing (active, opened 2026-09-01): of the three original gaps, two are closed (sourcing the ~4 World Clock *segments* with no legible photo, and the sub-minute Berlin Wall timestamp). Still open, all P3 and all needing a person rather than code (per `docs/TASKS.md` after PR #233):
- [ ] Source the Kryptos compass rose's actual measured bearing (FOIA / Elonka Dunin outreach, drafts ready)
- [ ] Source the Weltzeituhr's pre-1997 faces and physical orientation (renamed 2026-10-09). Provisional candidate testing of Phase 9's per-letter lookup keys can now proceed on the 2017 transcription (`kryptos.k4.world_clock_faces_2017`). Validation against the 1990 clock state and its orientation stays open; kryptos#251–#253 sourced the first pre-1997 photo leads.

Multiple follow-on external-review passes (2026-09-02/03) closed a real bug (`keystream_validator.K4_CRIBS` off-by-one on EAST/NORTHEAST positions), added `plaintext_evidence`, extended known-plaintext inversion to rectangular grids, tested the CIA-confirmed "read from the back" tableau reading, and ran newly-discovered classical ciphers (Playfair/Four-Square/Bifid/Autokey) and K0 Morse-slab keywords for the first time — all null.

Phase 5 (Post-solution, standing, blocked on K4 being solved):
- [ ] Solution documentation — full attack path, key insights, narrative
- [ ] README update reflecting solution

## Open P0/P1 Tasks

None open (re-checked 2026-12-02 against `docs/TASKS.md`, updated 2026-11-18). After PR #233 (single-page "Ghost in the Shell" dashboard, docs refresh, merged 2026-10-01) and subsequent updates, `docs/TASKS.md` has two queues and no P0/P1:

- **Cryptanalysis frontier, Phase 9 (code):** P2 irregular transpositions + periodic key, P2 length-changing masking; P3 two non-periodic layers, P3 named running-key sources under transposition.
- **Primary-source sourcing, Phase 8 (needs the owner):** the compass-rose bearing request (FOIA draft + Elonka Dunin email, both written) and the CIA research-visit question are now **P3**, no longer P1. They still need a human to send.

**2026-10-09 update:** "Per-letter Weltzeituhr lookup keys" is no longer blocked. A provisional 2017 top/bottom face transcription is in `kryptos.k4.world_clock_faces_2017`, and the photograph task became "source the pre-1997 faces and physical orientation" (the clock was renovated in 1997, so the 1990 city names are not established). A long clue-derived columnar frontier (widths 15–26, exact crib-gated) was added; three new analysis docs are mirrored (`K4_KEYED_COLUMNAR_FRONTIER`, `K4_OPEN5_FRONTIER`, `K4_WORLD_CLOCK_FACE_TRANSCRIPTION`).

**2026-10-11 to 10-14 update:** kryptos#251–#253 added `docs/analysis/K4_HISTORICAL_WORLD_CLOCK_PHOTOS.md`, sourced pre-1997 Weltzeituhr photo leads (Thomas Gade, June 1990; Jörg Blobelt, 1970) toward a historically correct face model for the "BERLIN CLOCK" clue. They are research leads only: no complete 1990 transcription and no cipher result yet. Still no P0/P1.

**2026-11 updates (unreleased):** Dashboard rebuilt as single page (Ghost in the Shell style) — nine modules consolidated to five (K4, Ledger, Attacks, Lab, System); Weltzeituhr lamp clock replaces Mengenlehreuhr; teal screens gone, white/lavender panels. Cloudflare Pages edge config with HSTS, CSP headers, hashed assets, real 404 page, API 404 JSON. Security: mutating/compute-heavy API routes now require `KRYPTOS_API_TOKEN` with separate rate-limit buckets; `kryptos serve` binds 127.0.0.1 by default, refuses non-loopback without token; vault stores salted scrypt verifier, locks after 5 wrong keys, caps lengths; log stream redacted public view, `KRYPTOS_LOG_TOKEN` unlocks full view. Candidate gate added for K4 hypotheses (length, crib, reproduction checks). K4 hypothesis checker API (`POST /api/k4/hypothesis`) for keyed Vigenère/Beaufort with positional crib verdicts. Dashboard browser journeys added (Playwright E2E, `frontend-e2e` CI job). Cold-start banner for free Render instance. Frontend deps: React 19.3, TypeScript 7.0, Vite 8.3.8. Python deps: anthropic ≥2.8.0, openai ≥3.50.0, transformers ≥5.22.2, sentence-transformers ≥6.3.0, fastapi ≥0.162.5. `docs/analysis/K4_KEYSTREAM_ANALYSIS.md` section 9 heading "all resolved" → "all investigated" (Q8 still open for masking inside words; Q9 partly covered). Removed unused `.env.example` secrets. Agent instructions require closing tracked work in same PR.

`docs/K4-v2.md` moved to `docs/archive/K4-v2.md`; the mirror pruned the old path.

## Blockers

- K4 remains unsolved — every code-derivable attack vector tried across Phases 1–8 has returned null (single-layer, 2-layer, 3-layer composite, full Physical/Geometric Pivot, shape-changing transposition, classical ciphers, solar/geodesy hypotheses).
- What's left needs new source material, not new code: the Kryptos compass rose's exact measured bearing is still unknown community-wide (per elonka.com's own wishlist) — the two open Active tasks above are blocked on outreach responses (FOIA / Elonka / CIA Public Affairs), not on engineering.
- If outreach doesn't surface new material, Phase 8 is explicitly "paused" — the team does not expect more sweep variants over the same structural assumptions to move this forward (cross-vector consensus scan found zero agreement across 30 null-result artifacts).

## Recent Changes (Unreleased)

- **2026-11-18 deps:** Python requirements now `anthropic>=2.8.0`, `openai>=3.50.0`, `transformers>=5.22.2`, `sentence-transformers>=6.3.0`, `fastapi>=0.162.5`, filelock 4.2.10, build-system `setuptools>=84.2.1` (#300–#306). `config/requirements.txt` floors transitive `certifi` at >=2026.10.18 (PYSEC-2026-4320); repo-health workflow uses shared kit at `a0df883` (no stale `msgpack` advisory) (#294).
- **Dashboard rebuild (2026-09-30, second pass):** Nine modules → five (K4, Ledger, Attacks, Lab, System); every module fits viewport, long lists scroll inside panels; phones stack panels. Weltzeituhr drawing (solar-system topper turning once/minute, 24-panel drum with engraved city names, live hour ring, wind-rose mosaic) replaces Mengenlehreuhr. Content on white/lavender panels, tier/crib colors tuned. Old `#jobs`, `#vault`, `#console` links redirect.
- **Dashboard rebuild (2026-09-30):** Single page, Ghost in the Shell style. Five tabs → nine modules on a ring (Overview, Ledger, Attacks, Jobs, Runs, Console, Decoder, Vault, System). Active module fills stage, neighbours as tilted previews, navigation by dock, ring dial, arrows, swipe, URL hash. Phone to wide monitor, follows system light/dark, honours reduced motion. Only active module mounts; shared data polled once. New UI for hypothesis ledger (`GET /api/k4/ledger`) and attack-job history (`GET /api/k4/attacks/jobs`). `FRONTIER_VECTORS` statuses corrected: P1–P7/P11–P20 `Null`, P21/P22 `Complete`, P8–P10 `Deferred` with accurate descriptions. README rewritten; all planning docs updated. Unbuilt "Akira" spec archived.
- **Fixes (2026-09-30):** K4 visualizer EAST/NORTHEAST off-by-one fixed in backend and frontend `k4.ts`. README dead file references removed. TASKS score threshold corrections (pipeline pruning -560/40, hypothesis pruning -420/30, composite Eureka -1300). METRICS removed stale `executor.py` reference.
- **Frontier pass (2026-09-28):** `kryptos.k4.frontier_checks` (P22): recurrence keys, periodic key + arbitrary mixed alphabet, dial keys, routes along every compass bearing, Hill 4×4 (exhaustive) and 5×5 (11.9M matrices), running keys from English text (direct + columnar), `reconstruction_suite` tests full plaintext against every family. `wide_columnar_scan` (widths 10–14 null), `hill_beam_search` (Hill 5×5 beyond exhaustive), `vocabulary_phrase_keys`. `kryptos.k4.english_model` with English 3/4-gram tables from 8.9M public-domain letters. Ledger: 6 new eliminated, 3 new statistical entries.
- **Open5 frontier (2026-09-28):** `kryptos.k4.open5_frontier` for bounded edit-gap crib alignment, Hill 6×6–10 partial-block coverage, ordered per-letter label streams, named scalar bearing seeds. Planted functional tests and `K4_OPEN5_FRONTIER.md`. Five open families remain; global masking/transposition search and physical clock/bearing evidence still open.
- **Second negative-space pass (2026-09-28):** `crib_constraints`: error tolerance (`_min_violations`, `tolerance=`), `tolerance_study()` against shuffled controls, `double_periodic_consistency()` (any two periodic keys, GF(2)/GF(13)), `quagmire4_scan()`, `monoalphabetic_conflicts()`, structural checks. `kryptos.k4.structural_checks`: output-alphabet eliminations, nulls between crib blocks, Hill 2×2/3×3, K3-style double rotation, columnar+autokey, columnar+running key, Chaocipher (validated vs Byrne's example). Job persistence: `k4_attack_jobs` table, finished jobs saved to Neon, `GET /api/k4/attacks/jobs`. `hypothesis_ledger.latest_run()` in `GET /api/k4/ledger`. `SANBORN_QUOTES.md` with citations. `quagmire4_dictionary_scan()`: exact dictionary × dictionary Quagmire IV via difference-vector index (~5.4×10¹⁰ pairs in 13s). `kryptos.k4.run_store` + `k4_constraint_runs` table: suite runs stored in Neon; `latest_run` falls back to it. `kryptos ledger [--json]` CLI. P21 single-flight: second `POST /api/k4/attacks/run` for `p21_crib_constraints` while queued/running returns 409 with active job id. Artifact written to temp then renamed. `GOVERN.md` rules enforced by tests: every `eliminated` ledger entry needs positive control; attack registry must match dispatcher.
- **Fixes (2026-09-28 second pass):** `scoring.WORDLIST` was 18-word fallback; now loads 261k-word dictionary (4+ letters). English/random separation 1.55→1.91. `key_csp.periodic_family_consistency` positive control added (caught by new rule). Docs corrected: main scorer uses n-grams, not word list.
- **First negative-space pass (2026-09-28):** **P21 crib-constraint engine** (`kryptos.k4.crib_constraints`): tests whole cipher families against 24 crib key values. Every check has positive control. Eliminated over stated ranges: ciphertext/plaintext autokey, linear, progressive, Gronsfeld digit keys; running keys over sculpture corpus (best 7–8/24 = shuffled control); Quagmire I–III for 231,933 dictionary keyword alphabets (periods ≤25); columnar transpositions width 2–9 + 7,680 geometric mappings with periodic key (periods ≤22, both layer orders). `kryptos crib-constraints` CLI and `p21_crib_constraints` API. `kryptos.k4.hypothesis_ledger` and `GET /api/k4/ledger[?tier=]`: families tagged `eliminated`/`statistical`/`sampled_null`/`open`. `K4_NEGATIVE_SPACE.md`: ranked untried/under-tested directions. `english-words` (MIT) dependency for dictionary keyword scan.
- **Fixes (2026-09-28):** `running_key.K3_PLAINTEXT_FULL` corrected to real K3 plaintext (P6 used first 97 chars, result stands). `cli/main.py`: removed 136 lines unreachable duplicate parser code. P18 frontier description fixed: 24 crib pairs, not 22. Elonka/FOIA outreach drafts moved to `TASKS.md`.
- **K4 deep-dive audit fixes (2026-09-27):** **K4 IC figures in docs were wrong** — overall IC 0.0361 (not ≈0.062); segment ICs 0.046/0.046/0.034 (not 0.058/0.071/0.062). "Substitution → transposition confirmed" downgraded to working hypothesis. EAST crib release: Aug 2020 (not 2023). "THE COMPASS ROSE IS HERE" is solvekryptos.com reconstruction, not Sanborn. ROADMAP's 17/20 crib shifts from BERLIN/CLOCK, not EAST/NORTHEAST. `CLOCK.md`: 146 city names + date-line plate; unsourced claims flagged. `key_csp.CRIB_SHIFTS` derived from `keystream_validator.K4_CRIBS` (24 shifts, not 22). Lint: unused imports, duplicate set items.
- **Added (2026-09-27):** `kryptos.k4.ic_profile`: overall/segment IC + reshuffle significance test. `key_csp.periodic_family_consistency()`: periods 1–26 inconsistent with cribs under Vigenère, Beaufort, Variant Beaufort, KRYPTOS-keyed Quagmire III. `keystream_validator.K4_CRIB_RELEASES`: ciphertext, release month, venue. `tests/functional/test_k4_documented_facts.py`: pins every number above.
- **Phases 6–8 (2026-08-29 → 2026-09-03, all null):** Phase 6 — Physical/Geometric Pivot: 24-column geometric permutation, precise WGS84 geodesy (`kryptos.k4.geodesy`), Mengenlehreuhr→Weltzeituhr bearing, Nov 9 1989 clock state, Myszkowski/Trifid, SA substitution search; first real executions of P2/P5/P6; dashboard Pivot Status panel. Phase 7 — shape-changing transpose, `solar_geometry` (shadow hypothesis), `world_clock_cities` (130/146 names), `cross_vector_consensus`, `overnight_runner`: 2,420,928 candidates, null. Phase 8 follow-ups — `plaintext_evidence`, `known_plaintext_inversion` (incl. 3,674,160 rectangular-grid perms), mirrored tableau, `k0_morse_keywords`, `classical_cipher_sweep`, `physical_geometry`, `constraint_chain`: all null.
- **Fixes (2026-09):** `keystream_validator.K4_CRIBS` EAST/NORTHEAST off-by-one (22/26→21/25); same bug in `key_csp.py`/`clock_hill_attack.py`. Broken Docker fast-coverage command in docs (#215).
- **Changes (2026-09):** `k4_attack_routes.py` split into thin route + `k4_jobs.py` + `k4_attack_dispatch.py`; covered by characterization tests. Netlify + Render deployment documented; Netlify badge in README (#219, #220). Dependency floors raised: openai ≥3.15, anthropic ≥1.6, uvicorn ≥0.53, transformers ≥5.17, psycopg2-binary (#212–#218). Planning docs reset for 2027 (`pmo-ff`): completed ROADMAP phases (1–4, 6, 7) and TASKS Done moved to `archive/2026-completed-roadmap-and-tasks.md`, summarized in FEATURES; Phase 8 carried to 2027 Q1; breadcrumb navigation linked; README docs index added.
- **Added:** `K4_ATTACK_LANDSCAPE.md` — 3D attack fingerprint (past systematic sweeps, present working hypotheses/Eureka protocol, frontier 10 untested directions). `kryptos serve` + minimal FastAPI app (`/health`, `/api/rag/status`, `POST /api/rag/reindex`, `GET /api/rag/search`). turbovec-backed `ArtifactIndex` for semantic search over `artifacts/` with sentence-transformers embeddings and 4-bit quantized `turbovec.IdMapIndex` under `data/turbovec/`.
- **Doc refresh (2026-08-12):** `K4_KEYSTREAM_ANALYSIS.md` sections 7.5–7.7 updated to confirmed null; Open Questions 7→11. `K4_ACTIVE_RESEARCH.md`: completed-attacks table (14 null sweeps), frontier queue (7 active + 3 deferred), infrastructure status corrected to "Complete/null result" for PR-83 attacks. `ROADMAP.md`: completed-vectors table + new "Frontier K4 Attack Vectors" (10: P1–P7 active, P8–P10 deferred). `TASKS.md`: Phase 0 (Frontier K4 Attack Planning) with 10 tasks; CONTRIBUTING.md position-label fix in Phase 3. `30_YEAR_GAP_COVERAGE.md`: Beaufort ✅ Swept (null); Gronsfeld gap MEDIUM; 3-layer composite HIGH. `METRICS.md`: test count 633→829; K4 readiness 7.5→8.5/10. `GOVERN.md`: July/Aug 2026 reviews. `INDEX.md`: `K4_ATTACK_LANDSCAPE.md` added; `AUDIT_2026-06-01` added; analysis reordered.

## 2026-09-16 PMO Audit

`docs/TASKS.md`/`docs/ROADMAP.md` re-checked line-by-line — still accurate, no contradictions. Real bug found/fixed: README's "Docker Fast Coverage" command missing `geographiclib` from manual pip-install list, breaking 5 K4 geometry/geodesy test modules (`ModuleNotFoundError`) — dependency real since Phase 6 geodesy but doc snippet never updated. Fixed, then re-ran corrected command: **1658 passed, 34 skipped, 26 deselected (slow)** in 261.37s, **89.27% coverage** (was 1192/28/89.35% on 2026-08-22 — test count jumped ~40%, coverage flat). `docs/METRICS.md` refreshed. `ROADMAP.md` "Next Review: 2026-09-15" now 1 day overdue — content accurate, flagged for next cycle. PR: [nitsuah/kryptos#215](https://github.com/nitsuah/kryptos/pull/215).

## Verified Runbook (PMO 2026-09-24)

> Commands verified during the 2026-09-24 PMO audit (`agent/reports/pmo-audit-2026-09-24.md` §7). **obn-review: keep this section when refreshing the summary.**

- The backend runs on Render's free plan (`kryptos-kg8t.onrender.com`), and the first request cold-starts in about 20s. Allow for this in live checks. The frontend is on Netlify.

<!-- vault-links:start -->
## Vault links

_Generated by `scripts/build-vault-indexes.py`; edits inside this block are overwritten._

- Docs: [[repos/kryptos/README|README]] (every doc hangs off its Docs Index)
- Overview: [[projects/KB/kryptos-overview|KB overview]]
- Latest LOC report: [[reports/eng-loc-kryptos-2026-12-03|2026-12-03]] (older ones chain from it)
- Latest MINI report: [[reports/eng-mini-kryptos-2026-10-14|2026-10-14]] (older ones chain from it)
- Other mirrored docs the README doesn't link (3): [[repos/kryptos/docs/SUBMISSION_POLICY|docs/SUBMISSION_POLICY]] · [[repos/kryptos/docs/VISUAL_DOCS_HOWTO|docs/VISUAL_DOCS_HOWTO]] · [[repos/kryptos/docs/analysis/K4_HISTORICAL_WORLD_CLOCK_PHOTOS|docs/analysis/K4_HISTORICAL_WORLD_CLOCK_PHOTOS]]
<!-- vault-links:end -->
