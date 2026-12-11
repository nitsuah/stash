// Step 1: the tracked repos' clones, the four logs and the mirror skip-gate.
import { appendFileSync, existsSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { localTime } from './dates.mjs';

// ---------- step 1: repo pull sweep, sync, logs, skip-gate ----------

export function pullSweep(ctx, repos) {
    const rows = [];
    for (const r of repos) {
        if (!r.path || !existsSync(r.path)) { rows.push({ repo: r.name, result: 'SKIPPED_MISSING', commits: 0, note: 'no local clone' }); continue; }
        const st = ctx.git(['status', '--short', '--branch'], { cwd: r.path });
        const lines = st.stdout.split(/\r?\n/).filter(Boolean);
        const branch = (lines[0] || '').replace(/^## /, '').split('...')[0].trim();
        const head = ctx.git(['symbolic-ref', '--short', 'refs/remotes/origin/HEAD'], { cwd: r.path });
        const def = head.code === 0 ? head.stdout.trim().replace(/^origin\//, '') : (branch === 'master' ? 'master' : 'main');
        if (lines.length > 1) { rows.push({ repo: r.name, result: 'SKIPPED_DIRTY', commits: 0, note: 'uncommitted changes' }); continue; }
        if (branch !== def) { rows.push({ repo: r.name, result: 'SKIPPED_BRANCH', commits: 0, note: `on ${branch}, default ${def}` }); continue; }
        if (!ctx.apply) { rows.push({ repo: r.name, result: 'WOULD_PULL', commits: 0, note: 'dry-run' }); continue; }
        const before = ctx.git(['rev-parse', 'HEAD'], { cwd: r.path }).stdout.trim();
        const pull = ctx.git(['pull', '--ff-only'], { cwd: r.path });
        if (pull.code !== 0) { rows.push({ repo: r.name, result: 'SKIPPED_DIVERGED', commits: 0, note: 'pull --ff-only failed' }); continue; }
        const n = ctx.git(['rev-list', '--count', `${before}..HEAD`], { cwd: r.path }).stdout.trim();
        rows.push({ repo: r.name, result: 'PULLED', commits: Number(n) || 0, note: 'ff-only' });
    }
    return rows;
}

export function appendLog(ctx, name, text) {
    if (!ctx.apply) return;
    const file = ctx.p('agent', 'logs', name);
    mkdirSync(dirname(file), { recursive: true });
    appendFileSync(file, text.endsWith('\n') ? text : `${text}\n`);
}

export const stamp = (ctx) => `${ctx.today} ${localTime(ctx.now)}`;

/** Skip-gate: which tracked repos have a mirror diff, from `git diff --stat` + `git status --short` on agent/repos/<repo>/. */
export function mirrorGate(ctx, repos, staleHubs) {
    const changed = [], detail = {};
    for (const r of repos) {
        const rel = `agent/repos/${r.name}/`;
        const stat = ctx.git(['diff', '--stat', '--', rel]).stdout.trim();
        const status = ctx.git(['status', '--short', '--', rel]).stdout.trim();
        if (stat || status) { changed.push(r.name); detail[r.name] = { stat: stat.split(/\r?\n/).slice(-3).join(' | '), status_lines: status ? status.split(/\r?\n/).length : 0 }; }
    }
    const tracked = new Set(repos.map((r) => r.name));
    return { changed, stale: staleHubs.filter((h) => tracked.has(h)), detail };
}

// scope.md's GitHub URL beats the clone's remote: renamed repos keep an old remote URL and
// `gh ... --search` against the old name returns nothing. Owner fallback is the remote, per DAILY.
export function repoSlug(ctx, r) {
    if (r.slug || !r.path || !existsSync(r.path)) return r.slug;
    const u = ctx.git(['remote', 'get-url', 'origin'], { cwd: r.path }).stdout.match(/github\.com[/:]([^/\s]+)\/([^/\s]+?)(?:\.git)?\s*$/);
    return u ? `${u[1]}/${u[2]}` : null;
}

/** "Prove the run did something": a dated entry in each of the four logs. */
export function proveRun(ctx) {
    const missing = [];
    for (const name of ['daily-git-sync.log', 'stale-worktrees.log', 'obn-repo.log', 'obn-review.log']) {
        const f = ctx.p('agent', 'logs', name);
        if (!existsSync(f) || !readFileSync(f, 'utf8').includes(ctx.today)) missing.push(name);
    }
    return missing;
}
