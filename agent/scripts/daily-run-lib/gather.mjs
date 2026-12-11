// ---------- step 3 data ----------
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { VIGIL_URL } from './constants.mjs';
import { addDays, isoWeek, weekday } from './dates.mjs';
import { renderWeekNote } from './note.mjs';
import { repoSlug } from './repos.mjs';

export function activityRows(ctx, repos, today) {
    return repos.map((r) => {
        const slug = repoSlug(ctx, r);
        const row = { repo: r.name, prs: [], issues: [], commits: 0 };
        if (!slug) return { ...row, error: 'owner unknown' };
        const q = `updated:>=${today}`;
        const prs = ctx.gh(['pr', 'list', '--repo', slug, '--state', 'all', '--search', q, '--json', 'number,title,state', '--limit', '20']);
        const iss = ctx.gh(['issue', 'list', '--repo', slug, '--state', 'all', '--search', q, '--json', 'number,title,state', '--limit', '20']);
        if (prs.code !== 0) row.error = prs.stderr.trim().split(/\r?\n/)[0].slice(0, 80) || 'gh pr list failed';
        else row.prs = JSON.parse(prs.stdout || '[]');
        if (iss.code === 0) row.issues = JSON.parse(iss.stdout || '[]');
        if (r.path && existsSync(r.path)) row.commits = ctx.git(['log', `--since=${today} 00:00`, '--oneline'], { cwd: r.path }).stdout.split(/\r?\n/).filter(Boolean).length;
        return row;
    });
}

export async function vigilTasks(ctx) {
    const key = ctx.env.VIGIL_MCP_KEY;
    if (!key) return { keySet: false };
    try {
        const res = await ctx.fetch(VIGIL_URL, { headers: { Authorization: `Bearer ${key}` }, signal: AbortSignal.timeout(30_000) });
        if (!res.ok) return { keySet: true, fetchError: `HTTP ${res.status}` };
        return { keySet: true, ctx: await res.json() };
    } catch (e) { return { keySet: true, fetchError: String(e.message || e).slice(0, 80) }; }
}

export function weeklyChain(ctx, today) {
    const dow = weekday(today), week = isoWeek(today), file = `agent/notes/${week}.md`;
    const info = { mondayGoals: null, saturdayReview: null, weekNote: null };
    if (dow === 1 && !existsSync(ctx.p(file))) {
        const prev = isoWeek(addDays(today, -7));
        const prevPath = ctx.p('agent', 'notes', `${prev}.md`);
        const prevText = existsSync(prevPath) ? readFileSync(prevPath, 'utf8') : '';
        const hasReview = /## Week Review/.test(prevText);
        const coverage = prevText.match(/\*\*Coverage:\*\*\s*(.+)/)?.[1]?.trim();
        const projDir = ctx.p('agent', 'projects');
        const active = existsSync(projDir) ? readdirSync(projDir, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name).filter((d) =>
            ctx.git(['log', '--since=7 days ago', '-1', '--format=%ci', '--', `agent/projects/${d}`]).stdout.trim()) : [];
        let links = null;
        if (ctx.apply) {
            const s = ctx.py('suggest-links.py', ['--write']);
            const rep = ctx.p('agent', 'reports', `link-suggestions-${today}.md`);
            if (s.code === 0 && existsSync(rep)) links = readFileSync(rep, 'utf8').split(/\r?\n/).filter((l) => /^- /.test(l)).length;
        }
        info.weekNote = { path: file, text: renderWeekNote({ week, monday: today, friday: addDays(today, 4), review: { exists: hasReview, week: prev, coverage }, activeProjects: active, linkSuggestions: links }) };
        info.mondayGoals = { due: hasReview, file, last_week_file: `agent/notes/${prev}.md` };
        if (!hasReview) info.mondayGoals = { due: false, file, last_week_file: null };
    }
    if (dow === 6) {
        const present = [1, 2, 3, 4, 5].map((i) => addDays(today, i - 6)).filter((d) => existsSync(ctx.p('agent', 'notes', `${d}.md`)));
        const wkExists = existsSync(ctx.p(file));
        info.saturdayReview = { due: wkExists && present.length > 0, file, notes: present.map((d) => `agent/notes/${d}.md`), reason: !wkExists ? 'no weekly note' : present.length ? null : 'no notes this week' };
    }
    return info;
}
