#!/usr/bin/env node
// daily-run.mjs: the deterministic half of agent/prompts/DAILY.md as plain code, so the
// model only runs on changed data. Default is --dry-run (reads, prints what it WOULD do,
// writes nothing tracked); --apply merges, mutates, pushes and opens the PR.
//
//   node agent/scripts/daily-run.mjs [--dry-run | --apply] [--no-model] [--root <stash>] [--date YYYY-MM-DD]
//
// Implements DAILY steps 0-1, the skip-gate, the step-3 note skeleton, the step-4 weekly
// skeleton, the vault-index/link/orphan commands and the branch/commit/push/PR tail. Model
// work (hub synthesis, Reflections, Monday goals, Saturday review) goes to
// agent/prompts/DAILY-MODEL.md via routine-run.mjs, and only when handoff.skip_model is false.
// This file is the entry point and the run order; the steps live in daily-run-lib/.
// No secrets here: VIGIL_MCP_KEY comes from the environment and is never printed.
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { NOT_AUTOMATED } from './daily-run-lib/constants.mjs';
import { localDate } from './daily-run-lib/dates.mjs';
import { changedPaths, invokeModel, openPr } from './daily-run-lib/finish.mjs';
import { activityRows, vigilTasks, weeklyChain } from './daily-run-lib/gather.mjs';
import { refreshMain, runGuard, runMergeGate } from './daily-run-lib/merge-gate.mjs';
import { GOALS_FALLBACK, GOALS_PENDING, REFLECTIONS_FALLBACK, REFLECTIONS_PENDING, activitySection, buildHandoff, renderNote, tasksSection } from './daily-run-lib/note.mjs';
import { maskPrivate, splitByVisibility } from './daily-run-lib/publish-guard.mjs';
import { appendLog, mirrorGate, proveRun, pullSweep, stamp } from './daily-run-lib/repos.mjs';
import { PY, defaultRun } from './daily-run-lib/runner.mjs';
import { parseScope, parseStaleHubs, parseSyncOutput } from './daily-run-lib/scope.mjs';
import { worktreeSummary, worktreeSweep } from './daily-run-lib/worktrees.mjs';

// The names this module has always exported, wherever they live now.
export { NOT_AUTOMATED, REPO_SLUG, VIGIL_URL } from './daily-run-lib/constants.mjs';
export { addDays, isoWeek, localDate, localTime, weekday } from './daily-run-lib/dates.mjs';
export { invokeModel, openPr } from './daily-run-lib/finish.mjs';
export { ciState, gateDecision, guardVerdict, isMergeCandidate, onlyCodeRabbitBlocks, refreshMain, runGuard, runMergeGate } from './daily-run-lib/merge-gate.mjs';
export { GOALS_FALLBACK, GOALS_PENDING, REFLECTIONS_FALLBACK, REFLECTIONS_PENDING, activitySection, buildHandoff, isFutureQuarter, openWorkItems, renderNote, renderWeekNote, tasksSection } from './daily-run-lib/note.mjs';
export { findLeaks, maskPrivate, splitByVisibility } from './daily-run-lib/publish-guard.mjs';
export { appendLog, mirrorGate, proveRun, pullSweep, stamp } from './daily-run-lib/repos.mjs';
export { defaultRun } from './daily-run-lib/runner.mjs';
export { parseScope, parseStaleHubs, parseSyncOutput, staleHubNames } from './daily-run-lib/scope.mjs';
export { IMP_WORKTREE_MAX_HOURS, impAgeHours, impSweepReason, worktreeSummary, worktreeSweep } from './daily-run-lib/worktrees.mjs';

function makeCtx(opts = {}) {
    const root = resolve(opts.root || join(dirname(fileURLToPath(import.meta.url)), '..', '..'));
    const now = opts.now ? opts.now() : new Date();
    const lines = [];
    const ctx = {
        root,
        apply: Boolean(opts.apply),
        noModel: Boolean(opts.noModel),
        now,
        today: opts.date || localDate(now),
        run: opts.run || defaultRun,
        env: opts.env || process.env,
        fetch: opts.fetch || ((url, init) => fetch(url, init)),
        out: opts.out || ((l) => { lines.push(l); console.log(l); }),
        lines,
    };
    ctx.git = (args, o = {}) => ctx.run('git', args, { cwd: o.cwd || root });
    ctx.gh = (args) => ctx.run('gh', args, { cwd: root });
    ctx.py = (script, args = []) => ctx.run(PY, [join('agent', 'scripts', script), ...args], { cwd: root });
    ctx.p = (...parts) => join(root, ...parts);
    return ctx;
}

// ---------- orchestration ----------

export async function runDaily(opts = {}) {
    const ctx = makeCtx(opts);
    const { today } = ctx;
    ctx.out(`daily-run ${today} (${ctx.apply ? 'APPLY' : 'dry-run'})`);
    const summary = { today, apply: ctx.apply, exit: 0 };

    // step 0 guard: fail closed
    let guard;
    try { guard = runGuard(ctx); } catch (e) {
        ctx.out('INCOMPLETE: once-per-day guard could not run');
        appendLog(ctx, 'obn-review.log', `${today}: guard failed (${e.message}); run stopped.`);
        return { ...summary, exit: 2, incomplete: 'guard' };
    }
    summary.guard = guard;
    const self = ctx.p('agent', 'scripts', 'daily-run.mjs');
    const lib = ctx.p('agent', 'scripts', 'daily-run-lib');
    const sources = () => [self, ...(existsSync(lib) ? readdirSync(lib).sort().map((f) => join(lib, f)) : [])];
    const selfText = () => sources().map((f) => (existsSync(f) ? `${f}\n${readFileSync(f, 'utf8')}` : '')).join('\0');
    const loadedText = selfText();
    ctx.out(`guard: ${guard.ran ? `already ran (note merged: ${guard.noteMerged}, open PR: ${guard.prHit})` : 'first run today'}`);

    summary.gate = runMergeGate(ctx);
    try { summary.main = refreshMain(ctx); } catch (e) {
        ctx.out(`INCOMPLETE: ${e.message}; nothing synced, written or pushed`);
        appendLog(ctx, 'obn-review.log', `${today}: main refresh failed (${e.message}); run stopped.`);
        return { ...summary, exit: 2, incomplete: 'main' };
    }
    // This process loaded the pre-pull script and modules. If the pull changed any, hand over to the new ones.
    if (ctx.apply && selfText() !== loadedText && !ctx.env.DAILY_RUN_REEXEC) {
        ctx.out('main: daily-run.mjs changed in this pull; re-running the new version');
        const args = [self, '--apply', '--root', ctx.root, '--date', today, ...(ctx.noModel ? ['--no-model'] : [])];
        const r = ctx.run(process.execPath, args, { cwd: ctx.root, timeout: 60 * 60_000, env: { ...ctx.env, DAILY_RUN_REEXEC: '1' } });
        if (r.stdout.trim()) ctx.out(r.stdout.trim());
        if (r.code !== 0 && r.stderr.trim()) ctx.out(r.stderr.trim().slice(0, 500));
        return { ...summary, exit: r.code, reexec: true };
    }
    const scopePath = ctx.p('agent', 'projects', 'scope.md');
    const repos = parseScope(readFileSync(scopePath, 'utf8'));
    summary.repoCount = repos.length;

    // step 1: pulls + doc sync
    const pulls = pullSweep(ctx, repos);
    summary.pulls = pulls.reduce((a, r) => (a[r.result] = (a[r.result] || 0) + 1, a), {});
    const sync = ctx.run('pwsh', ['-NoProfile', '-File', ctx.p('agent', 'scripts', 'sync-repos.ps1'), '-Prune', ...(ctx.apply ? [] : ['-DryRun'])], { cwd: ctx.root });
    const synced = parseSyncOutput(sync.stdout);
    summary.sync = { exit: sync.code, repos: synced.length, files: synced.reduce((a, r) => a + r.files, 0) };
    if (sync.code !== 0) ctx.out(`sync-repos.ps1 exit ${sync.code}: ${sync.stderr.trim().slice(0, 160)}`);
    // A count only: sync-repos.ps1 goes by scope.md alone, so a held repo may be private on GitHub.
    const held = synced.filter((r) => r.held).length;

    const wt = worktreeSweep(ctx, repos);
    summary.worktrees = { actions: wt.actions.length, flagged: wt.flagged.length };
    ctx.out(`repos: ${repos.length} tracked; pulls ${JSON.stringify(summary.pulls)}; sync exit ${sync.code}, ${summary.sync.files} files across ${synced.length} repos; worktrees ${wt.actions.length} to remove, ${wt.flagged.length} flagged`);

    appendLog(ctx, 'daily-git-sync.log', `\n## daily-git-sync — ${stamp(ctx)}\n| repo | result | commits | note |\n|---|---|---|---|\n${pulls.map((r) => `| ${r.repo} | ${r.result} | ${r.commits} | ${r.note} |`).join('\n')}`);
    appendLog(ctx, 'stale-worktrees.log', `\n## stale-worktrees — ${stamp(ctx)}\nActions taken: ${wt.actions.length ? '\n' + wt.actions.map((a) => `- ${a}`).join('\n') : 'none'}\nStale live worktrees needing review: ${wt.flagged.length ? '\n' + wt.flagged.map((a) => `- ${a}`).join('\n') : 'none'}`);
    appendLog(ctx, 'obn-repo.log', `\n## obn-repo — ${stamp(ctx)}\n${synced.map((r) => [
        r.skipped ? `SKIPPED ${r.repo} — ${r.skipped}` : `OK ${r.repo} — ${r.files} .md files staged`,
        ...(r.pruned.length ? [`PRUNED ${r.repo} — ${r.pruned.join(', ')}`] : []),
        ...(r.held ? [`HELD ${r.repo} — ${r.held} stale files over -MaxPrune; nothing deleted`] : []),
    ].join('\n')).join('\n')}`);

    // Everything below can end up in the public note or reach the model, so drop private repos here.
    const visibility = splitByVisibility(ctx, repos);
    // Every unconfirmed repo is masked too: a failed lookup may be hiding one that has gone private.
    const privateNames = [...new Set(visibility.closed.flatMap((r) => [r.name, ...r.aliases]))];
    summary.privateRepos = visibility.closed.length;

    // skip-gate
    const vaultMap = existsSync(ctx.p('agent', 'VAULT-MAP.md')) ? readFileSync(ctx.p('agent', 'VAULT-MAP.md'), 'utf8') : '';
    const gate = mirrorGate(ctx, visibility.open, parseStaleHubs(vaultMap));
    summary.changed = gate.changed.length;
    summary.stale = gate.stale.length;
    ctx.out(`skip-gate: ${gate.changed.length} changed repos, ${gate.stale.length} stale hubs`);

    if (guard.ran) {
        appendLog(ctx, 'obn-review.log', `${today}: SKIPPED (guard: note/PR already exists)`);
        for (const s of NOT_AUTOMATED) ctx.out(`NOT AUTOMATED: ${s}`);
        const missing = proveRun(ctx);
        if (ctx.apply && missing.length) ctx.out(`INCOMPLETE: missing log entries: ${missing.join(', ')}`);
        ctx.out('guard hit: no note or PR created');
        return { ...summary, noteWritten: false, skip_model: true };
    }

    // step 3: note skeleton
    const masked = (list) => list.map((i) => ({ ...i, title: maskPrivate(i.title, privateNames) }));
    const rows = activityRows(ctx, visibility.open, today).map((r) => ({ ...r, prs: masked(r.prs), issues: masked(r.issues) }));
    const active = new Set(rows.filter((r) => r.prs.length || r.issues.length || r.commits).map((r) => r.repo));
    const vigil = await vigilTasks(ctx);
    // Branch and worktree names can reveal unpublished security work: the note gets counts only.
    const skipped = pulls.filter((p) => p.result.startsWith('SKIPPED_')).length;
    const counts = Object.entries(summary.pulls).map(([k, v]) => `${k} ${v}`).join(', ');
    const notes = [
        `- Repo pull sweep: ${counts || 'no repos'}.`,
        `- Worktrees: ${worktreeSummary(wt, ctx.apply)}.`,
        `- Mirror sync: ${synced.reduce((a, r) => a + r.files, 0)} files staged across ${synced.length} repos.`,
        ...(held ? [`- Mirror prune held for ${held} repo(s) (over -MaxPrune; nothing deleted); names are in the local agent/logs/obn-repo.log.`] : []),
        gate.changed.length ? `- Mirror changes: ${gate.changed.join(', ')}.` : '- No mirror changes.',
        gate.stale.length ? `- Stale hubs: ${gate.stale.join(', ')}.` : '- No stale hubs.',
        ...summary.gate.map((g) => `- Merge gate: #${g.number} ${g.outcome}.`),
    ];
    const weekly = weeklyChain(ctx, today);
    const noteFile = `agent/notes/${today}.md`;
    // Reflections are templated from counts (no model): the model runs only for hub synthesis,
    // Monday goals or the Saturday review.
    const reflectionsDue = false;
    const reflections = `${active.size} repo(s) with activity, ${gate.changed.length} mirror change(s), ${gate.stale.length} stale hub(s). No model synthesis.`;
    const tasks = tasksSection({ keySet: vigil.keySet, ctx: vigil.ctx, fetchError: vigil.fetchError, active, skips: [], today })
        .map((l) => maskPrivate(l, privateNames));
    if (skipped) tasks.push(`- Human needed: ${skipped} repo(s) skipped by the pull sweep; details are in the local agent/logs/daily-git-sync.log.`);
    const note = renderNote({ today, activity: activitySection(rows, today), tasks, notes, reflections });
    const handoff = buildHandoff({ today, changed: gate.changed, stale: gate.stale, reflectionsDue, mondayGoals: weekly.mondayGoals, saturdayReview: weekly.saturdayReview, noteFile });
    handoff.mirror_diffs = gate.detail;
    const handoffPath = ctx.p('agent', 'reports', 'daily-handoff.json');
    mkdirSync(dirname(handoffPath), { recursive: true });
    writeFileSync(handoffPath, JSON.stringify(handoff, null, 2) + '\n'); // gitignored, safe in dry-run
    summary.skip_model = handoff.skip_model;
    ctx.out(`handoff: skip_model=${handoff.skip_model} reflections=${reflectionsDue} monday_goals=${Boolean(weekly.mondayGoals?.due)} saturday_review=${Boolean(weekly.saturdayReview?.due)}`);

    if (!ctx.apply) {
        ctx.out(`dry-run: WOULD write ${noteFile}${weekly.weekNote ? ` and ${weekly.weekNote.path}` : ''}, run vault indexes/link repair/orphan check, commit and open PR obn/daily-note-${today}`);
        invokeModel(ctx, handoffPath);
        for (const s of NOT_AUTOMATED) ctx.out(`NOT AUTOMATED: ${s}`);
        return { ...summary, noteWritten: false };
    }

    writeFileSync(ctx.p(noteFile), note);
    if (weekly.weekNote) writeFileSync(ctx.p(weekly.weekNote.path), weekly.weekNote.text);
    summary.model = handoff.skip_model ? 'skipped (nothing to synthesize)' : invokeModel(ctx, handoffPath);
    if (handoff.changed_repos.length || handoff.stale_hubs.length) {
        if (summary.model === 'ran' || handoff.skip_model) {
            appendLog(ctx, 'obn-review.log', `${today}: obn-review run across ${gate.changed.length + gate.stale.length} repos (${[...gate.changed, ...gate.stale].join(', ')}). All synthesis files written to ${ctx.p('agent', 'repos')}.`);
        } else appendLog(ctx, 'obn-review.log', `${today}: obn-review model step ${summary.model}; hubs not refreshed (${[...gate.changed, ...gate.stale].join(', ')}).`);
    } else appendLog(ctx, 'obn-review.log', `${today}: obn-review run across 0 repos (none). All synthesis files written to ${ctx.p('agent', 'repos')}.`);

    // vault indexes, link repair, orphan check
    const before = changedPaths(ctx);
    ctx.py('build-vault-indexes.py');
    ctx.py('fix-doc-links.py', ['--vault', '--under=repos/', '--unlink-dead-mirrors', '--write']);
    const generated = [...changedPaths(ctx)].filter((p) => !before.has(p));
    const orph = ctx.py('find-orphans.py', ['--check']);
    const orphLines = orph.stdout.split(/\r?\n/).filter((l) => /notes|orphans|reachable|unresolved/i.test(l)).map((l) => `- ${l.trim()}`);
    const fileText = readFileSync(ctx.p(noteFile), 'utf8')
        .replace(REFLECTIONS_PENDING, REFLECTIONS_FALLBACK)
        .replace('\n\n## Reflections', `${orph.code !== 0 ? '\n- Orphan check failed: a note has no link path or two share a file name; a human must fix it.' : ''}${orphLines.length ? '\n' + orphLines.join('\n') : ''}\n\n## Reflections`);
    writeFileSync(ctx.p(noteFile), fileText);
    if (weekly.weekNote) writeFileSync(ctx.p(weekly.weekNote.path), readFileSync(ctx.p(weekly.weekNote.path), 'utf8').replace(GOALS_PENDING, GOALS_FALLBACK));
    summary.orphanExit = orph.code;

    const missing = proveRun(ctx);
    summary.pr = openPr(ctx, [noteFile, ...(weekly.weekNote ? [weekly.weekNote.path] : []), ...generated], privateNames);
    ctx.out(`pr: ${summary.pr.pr || summary.pr.note}`);
    for (const s of NOT_AUTOMATED) ctx.out(`NOT AUTOMATED: ${s}`);
    if (missing.length) { ctx.out(`INCOMPLETE: missing log entries: ${missing.join(', ')}`); summary.exit = 1; }
    ctx.out('DONE: start a new session for follow-ups.');
    return summary;
}

export function parseCli(argv) {
    const o = { apply: false, noModel: false };
    for (let i = 0; i < argv.length; i++) {
        const a = argv[i];
        if (a === '--apply') o.apply = true;
        else if (a === '--dry-run') o.apply = false;
        else if (a === '--no-model') o.noModel = true;
        else if (a === '--root' || a === '--date') {
            if (i + 1 >= argv.length) throw new Error(`missing value for ${a}`);
            o[a.slice(2)] = argv[++i];
        } else throw new Error(`unknown argument: ${a}`);
    }
    if (o.date && !/^\d{4}-\d{2}-\d{2}$/.test(o.date)) throw new Error('--date must be YYYY-MM-DD');
    return o;
}

if (process.argv[1] && resolve(process.argv[1]) === resolve(fileURLToPath(import.meta.url))) {
    let opts;
    try { opts = parseCli(process.argv.slice(2)); } catch (e) { console.error(`daily-run: ${e.message}`); process.exit(2); }
    runDaily(opts).then((s) => process.exit(s.exit), (e) => { console.error(`daily-run: ${e.message}`); process.exit(2); });
}
