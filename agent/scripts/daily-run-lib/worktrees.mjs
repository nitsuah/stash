// Step 1: the stale-worktree sweep.
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';

/** Hours since an imp branch's run started, from its `imp/<issue>-<yymmddHHMM>` (UTC) name; null if not an imp branch. */
export function impAgeHours(branch, now) {
    const m = /^imp\/\d+-(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})$/.exec(branch || '');
    if (!m) return null;
    const [, yy, mo, dd, hh, mi] = m.map(Number);
    return (now.getTime() - Date.UTC(2000 + yy, mo - 1, dd, hh, mi)) / 3600000;
}

export const IMP_WORKTREE_MAX_HOURS = 48;

/**
 * Imp worktrees are disposable: the runner commits what an imp did and the branch keeps it, so
 * leftover untracked/uncommitted files are run debris. Remove one when its PR is merged, or when
 * its run is older than IMP_WORKTREE_MAX_HOURS and no open PR still needs it (fix rounds reuse it).
 */
export function impSweepReason(ctx, r, br, merged, via) {
    const age = impAgeHours(br, ctx.now);
    if (age === null) return null;
    // Only a merged PR counts. "Ancestry" also matches a run still in progress (no commits yet).
    if (merged && via !== 'ancestry') return via;
    if (age < IMP_WORKTREE_MAX_HOURS || !r.slug) return null;
    const open = ctx.gh(['pr', 'list', '--repo', r.slug, '--head', br, '--state', 'open', '--json', 'number']);
    if (open.code !== 0) return null; // can't tell; keep it
    if (JSON.parse(open.stdout || '[]').length) return null;
    return `stale imp, ${Math.floor(age)}h, no open PR`;
}

/**
 * Stale-worktree pass: prune, delete clean merged worktrees and disposable imp worktrees (see
 * impSweepReason), flag the rest when merged-but-dirty or unmerged and older than 30 days.
 * Branches are never deleted, so removing a worktree loses no commits.
 */
export function worktreeSweep(ctx, repos) {
    const acts = [], flagged = [];
    for (const r of repos) {
        if (!r.path || !existsSync(r.path)) continue;
        if (ctx.apply) ctx.git(['worktree', 'prune'], { cwd: r.path });
        const list = ctx.git(['worktree', 'list', '--porcelain'], { cwd: r.path }).stdout.split(/\r?\n\r?\n/).filter(Boolean);
        const head = ctx.git(['symbolic-ref', '--short', 'refs/remotes/origin/HEAD'], { cwd: r.path });
        const def = head.code === 0 ? head.stdout.trim() : 'origin/main';
        for (const block of list.slice(1)) { // first entry is the main worktree
            const wt = block.match(/^worktree (.+)$/m)?.[1];
            const br = block.match(/^branch refs\/heads\/(.+)$/m)?.[1];
            if (!wt || !br || resolve(wt) === ctx.root) continue;
            let merged = ctx.git(['merge-base', '--is-ancestor', br, def], { cwd: r.path }).code === 0;
            let via = 'ancestry';
            if (!merged && r.slug) {
                const prs = ctx.gh(['pr', 'list', '--repo', r.slug, '--head', br, '--state', 'merged', '--json', 'number']);
                const arr = prs.code === 0 ? JSON.parse(prs.stdout || '[]') : [];
                if (arr.length) { merged = true; via = `merged PR #${arr[0].number}`; }
            }
            const impReason = impSweepReason(ctx, r, br, merged, via);
            if (impReason) {
                const rm = ctx.apply ? ctx.git(['worktree', 'remove', '--force', '--force', wt], { cwd: r.path }) : { code: 0 };
                acts.push(`${ctx.apply ? (rm.code === 0 ? 'REMOVED' : 'REMOVE_FAILED') : 'WOULD_REMOVE'} ${r.name} ${br} (${impReason})`);
                continue;
            }
            if (impAgeHours(br, ctx.now) !== null) continue; // a live or PR-backed imp run: the imp rule alone decides
            const clean = !ctx.git(['status', '--porcelain'], { cwd: wt }).stdout.trim();
            if (merged && clean) {
                const rm = ctx.apply ? ctx.git(['worktree', 'remove', wt], { cwd: r.path }) : { code: 0 };
                acts.push(`${ctx.apply ? (rm.code === 0 ? 'REMOVED' : 'REMOVE_FAILED') : 'WOULD_REMOVE'} ${r.name} ${br} (${via})`);
            } else if (merged) {
                flagged.push(`${r.name} ${br}: merged (${via}) but has uncommitted changes`);
            } else {
                const age = ctx.git(['log', '-1', '--format=%ct', br], { cwd: r.path }).stdout.trim();
                if (age && (ctx.now.getTime() / 1000 - Number(age)) > 30 * 86400) flagged.push(`${r.name} ${br}: unmerged, older than 30 days`);
            }
        }
    }
    return { actions: acts, flagged };
}

/** Counts for the public note; the branch names stay in stale-worktrees.log. */
export function worktreeSummary({ actions, flagged }, apply) {
    const count = (kind) => actions.filter((a) => a.startsWith(`${kind} `)).length;
    const failed = count('REMOVE_FAILED');
    const done = apply ? `${count('REMOVED')} removed${failed ? `, ${failed} failed to remove` : ''}` : `${count('WOULD_REMOVE')} would be removed`;
    return `${done}, ${flagged.length} flagged`;
}
