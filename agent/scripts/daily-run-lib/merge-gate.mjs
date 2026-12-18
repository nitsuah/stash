// Step 0: once-per-day guard, merge gate for older obn: PRs, and refreshing main.
import { REPO_SLUG } from './constants.mjs';
import { localDate } from './dates.mjs';
import { readJson } from './runner.mjs';

/** The once-per-day guard verdict. Throws nothing; `ran` is true when a note or open PR for `today` exists. */
export function guardVerdict({ noteMerged, openPrTitles }, today) {
    const title = `obn: daily note ${today}`;
    const prHit = openPrTitles.includes(title);
    return { ran: Boolean(noteMerged) || prHit, noteMerged: Boolean(noteMerged), prHit };
}

/** Merge-gate candidate filter: exactly DAILY step 0 (title, branch, not a fork, author, opened before today). */
export function isMergeCandidate(pr, today) {
    return String(pr.title || '').startsWith('obn: ')
        && String(pr.headRefName || '').startsWith('obn/')
        && pr.isCrossRepository === false
        && pr.author?.login === 'nitsuah'
        && localDate(new Date(pr.createdAt)) < today;
}

/** Roll a statusCheckRollup into green | red | pending. No checks counts as green. */
export function ciState(rollup) {
    let pending = false;
    for (const c of rollup || []) {
        const v = String(c.conclusion || c.state || c.status || '').toUpperCase();
        if (['FAILURE', 'ERROR', 'TIMED_OUT', 'CANCELLED', 'ACTION_REQUIRED', 'STARTUP_FAILURE'].includes(v)) return 'red';
        if (!['SUCCESS', 'NEUTRAL', 'SKIPPED', 'COMPLETED'].includes(v)) pending = true;
        if (v === 'COMPLETED' && c.conclusion && !['SUCCESS', 'NEUTRAL', 'SKIPPED'].includes(String(c.conclusion).toUpperCase())) return 'red';
    }
    return pending ? 'pending' : 'green';
}

/** True when every CHANGES_REQUESTED review (latest per author) is from CodeRabbit (a stale bot block). */
export function onlyCodeRabbitBlocks(reviews) {
    const latest = new Map();
    for (const r of reviews || []) if (r.state !== 'COMMENTED') latest.set(r.author?.login || '', r.state);
    const blockers = [...latest].filter(([, s]) => s === 'CHANGES_REQUESTED').map(([a]) => a);
    return blockers.length > 0 && blockers.every((a) => /coderabbit/i.test(a));
}

/** Decide what to do with one candidate PR. Pure: input is the already-gathered facts. */
export function gateDecision({ diffOk, ci, isDraft }) {
    if (!diffOk) return { action: 'skip', reason: 'not routine-owned (check-generated-diff failed)' };
    if (ci === 'red') return { action: 'skip', reason: 'CI red' };
    if (ci === 'pending') return { action: 'skip', reason: 'CI pending' };
    return { action: 'merge', ready: Boolean(isDraft) };
}

// ---------- step 0: guard, merge gate ----------

/** Once-per-day guard. Throws if any check cannot run (caller fails closed). */
export function runGuard(ctx) {
    const f = ctx.git(['fetch', '-q', 'origin']);
    if (f.code !== 0) throw new Error('git fetch failed');
    const c = ctx.git(['cat-file', '-e', `origin/main:agent/notes/${ctx.today}.md`]);
    if (c.code !== 0 && c.code !== 128) throw new Error('cat-file failed');
    const prs = readJson(ctx.gh(['pr', 'list', '--repo', REPO_SLUG, '--state', 'open', '--limit', '100', '--json', 'title']), 'gh pr list');
    return guardVerdict({ noteMerged: c.code === 0, openPrTitles: prs.map((p) => p.title) }, ctx.today);
}

/** Merge gate for older obn: PRs. Dry-run evaluates and prints; apply merges. Returns [{number, outcome}]. */
export function runMergeGate(ctx) {
    const cands = readJson(ctx.gh(['pr', 'list', '--repo', REPO_SLUG, '--state', 'open', '--limit', '100', '--json',
        'number,title,headRefName,isCrossRepository,author,createdAt']), 'gh pr list').filter((p) => isMergeCandidate(p, ctx.today));
    const results = [];
    for (const pr of cands) {
        const n = pr.number;
        const fetch = ctx.git(['fetch', 'origin', 'main', `pull/${n}/head`]);
        if (fetch.code !== 0) {
            results.push({ number: n, outcome: `left open: git fetch failed (${(fetch.stderr || '').trim().slice(0, 120)})` });
            ctx.out(`gate: #${n} would NOT merge (git fetch failed)`);
            continue;
        }
        const diff = ctx.py('check-generated-diff.py', ['origin/main', 'FETCH_HEAD']);
        const view = readJson(ctx.gh(['pr', 'view', String(n), '--repo', REPO_SLUG, '--json', 'isDraft,statusCheckRollup,reviews']), `gh pr view ${n}`);
        const d = gateDecision({ diffOk: diff.code === 0, ci: ciState(view.statusCheckRollup), isDraft: view.isDraft });
        if (d.action === 'skip') {
            const first = diff.code !== 0 ? ` first path: ${(diff.stdout.split(/\r?\n/).find((l) => l.startsWith('  ')) || '').trim()}` : '';
            results.push({ number: n, outcome: `left open: ${d.reason}${d.reason.startsWith('not routine') ? first : ''}` });
            ctx.out(`gate: #${n} would NOT merge (${d.reason})`);
            continue;
        }
        if (!ctx.apply) { ctx.out(`gate: WOULD ${d.ready ? 'mark ready and ' : ''}merge #${n} (squash, delete branch)`); results.push({ number: n, outcome: 'would merge' }); continue; }
        if (d.ready) ctx.gh(['pr', 'ready', String(n), '--repo', REPO_SLUG]);
        let m = ctx.gh(['pr', 'merge', String(n), '--repo', REPO_SLUG, '--squash', '--delete-branch']);
        if (m.code !== 0 && onlyCodeRabbitBlocks(view.reviews)) m = ctx.gh(['pr', 'merge', String(n), '--repo', REPO_SLUG, '--squash', '--delete-branch', '--admin']);
        results.push({ number: n, outcome: m.code === 0 ? 'merged' : `merge failed: ${m.stderr.trim().slice(0, 120)}` });
        ctx.out(`gate: #${n} ${results.at(-1).outcome}`);
    }
    if (!cands.length) ctx.out('gate: no older obn: PRs to merge');
    return results;
}

/**
 * Step 3 of step 0: put the checkout on an up-to-date main, or throw. The note, the indexes and this
 * script all come from this checkout, so a stale or diverged main must stop the run. Local edits are
 * fine as long as git can switch and fast-forward over them.
 */
export function refreshMain(ctx) {
    if (!ctx.apply) { ctx.out('main: WOULD checkout main and fast-forward to origin/main'); return 'dry-run'; }
    const must = (args, what) => {
        const r = ctx.git(args);
        if (r.code !== 0) throw new Error(`${what}: ${(r.stderr || '').trim().split(/\r?\n/)[0].slice(0, 160)}`);
        return r.stdout.trim();
    };
    must(['fetch', '-q', 'origin'], 'git fetch failed');
    must(['checkout', 'main'], 'cannot check out main');
    must(['merge', '--ff-only', '-q', 'origin/main'], 'cannot fast-forward main to origin/main');
    if (must(['rev-parse', 'HEAD'], 'rev-parse failed') !== must(['rev-parse', 'origin/main'], 'rev-parse failed')) {
        throw new Error('local main has commits that are not on origin/main');
    }
    return 'up to date';
}
