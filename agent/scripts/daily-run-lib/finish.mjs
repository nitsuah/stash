// ---------- finishing: model, indexes, placeholders, PR ----------
import { join } from 'node:path';
import { REPO_SLUG } from './constants.mjs';
import { pad } from './dates.mjs';
import { findLeaks } from './publish-guard.mjs';

export function invokeModel(ctx, handoffPath) {
    const args = [join('agent', 'scripts', 'routine-run.mjs'), '--prompt', 'agent/prompts/DAILY-MODEL.md', '--model', 'MAX',
        '--tools', 'Read,Write,Edit,Glob,Grep', '--cwd', ctx.root, '--budget', '4', '--max-turns', '60', '--minutes', '30'];
    if (!ctx.apply || ctx.noModel) { ctx.out(`model: WOULD run node ${args.join(' ')}`); return 'not run'; }
    const r = ctx.run(process.execPath, args, { cwd: ctx.root, timeout: 30 * 60_000 });
    return r.code === 0 ? 'ran' : `failed (exit ${r.code})`;
}

export function changedPaths(ctx) {
    const r = ctx.git(['status', '--porcelain', '-z']);
    return new Set(r.stdout.split('\0').filter((e) => e.length > 3).map((e) => e.slice(3)));
}

const COMMIT_PATHS = [/^agent\/repos\//, /^agent\/notes\/.+\.md$/, /^agent\/reports\/.+\.md$/, /^agent\/topics\/.+\.md$/, /^agent\/VAULT-MAP\.md$/];

/** Commit by exact path, run the routine-owned diff check, push, open the PR. Apply only. */
export function openPr(ctx, extraPaths, privateNames = []) {
    try { return publish(ctx, extraPaths, privateNames); } finally { ctx.git(['checkout', 'main']); }
}

function publish(ctx, extraPaths, privateNames) {
    const date = ctx.today;
    let branch = `obn/daily-note-${date}`;
    const st = ctx.gh(['pr', 'view', branch, '--repo', REPO_SLUG, '--json', 'state', '-q', '.state']);
    const state = st.code === 0 ? st.stdout.trim() : '';
    if (state === 'MERGED' || state === 'CLOSED') branch = `${branch}-${ctx.now.getHours()}${pad(ctx.now.getMinutes())}`;
    ctx.git(['checkout', '-B', branch]);
    const paths = [...new Set([...extraPaths, ...[...changedPaths(ctx)].filter((p) => COMMIT_PATHS.some((re) => re.test(p)))])];
    if (!paths.length) return { branch, pr: null, note: 'nothing to commit' };
    ctx.git(['add', '-A', '--', ...paths]);
    const msg = `obn: daily note ${date}\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\n`;
    const c = ctx.git(['commit', '-m', msg]);
    if (c.code !== 0) throw new Error(`commit failed: ${c.stderr.trim().slice(0, 200)}`);
    const chk = ctx.py('check-generated-diff.py', ['origin/main', 'HEAD']);
    if (chk.code !== 0) {
        const bad = chk.stdout.split(/\r?\n/).filter((l) => l.startsWith('  ')).map((l) => l.trim());
        for (const b of bad) ctx.git(['restore', '--source=origin/main', '--staged', '--', b]);
        ctx.git(['commit', '--amend', '--no-edit']);
    }
    // Last gate before anything leaves the machine, covering model-written text and stray local files.
    const diff = ctx.git(['diff', '-M', '-U0', '--no-color', '--no-ext-diff', 'origin/main', 'HEAD']);
    if (diff.code !== 0) throw new Error('publish blocked: cannot read the diff to scan it; nothing pushed');
    const leaks = findLeaks(diff.stdout, privateNames);
    if (leaks.length) {
        const where = [...new Set(leaks.map((l) => `${l.path} (${l.why})`))].join('; ');
        throw new Error(`publish blocked: ${leaks.length} line(s) look private in ${where}; nothing pushed, commit kept on local branch ${branch}`);
    }
    // Push to the fetch URL, not the remote name: the PMO loop's push toggle leaves
    // remote.origin.pushurl = no_push in every clone (~/.imps/pmo/bin/push.sh).
    const remote = ctx.git(['remote', 'get-url', 'origin']);
    const url = remote.code === 0 ? remote.stdout.trim() : '';
    if (!url) throw new Error(`cannot read origin URL: ${(remote.stderr || '').trim().slice(0, 200)}`);
    const push = ctx.git(['push', url, `HEAD:refs/heads/${branch}`]);
    if (push.code !== 0) throw new Error(`push failed: ${push.stderr.trim().slice(0, 200)}`);
    const body = `Daily note and mirror sync for ${date}, produced by agent/scripts/daily-run.mjs.\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)`;
    const pr = ctx.gh(['pr', 'create', '--repo', REPO_SLUG, '--base', 'main', '--head', branch, '--title', `obn: daily note ${date}`, '--body', body]);
    return { branch, pr: pr.code === 0 ? pr.stdout.trim() : null, note: pr.code === 0 ? 'opened' : `pr create failed: ${pr.stderr.trim().slice(0, 120)}` };
}
