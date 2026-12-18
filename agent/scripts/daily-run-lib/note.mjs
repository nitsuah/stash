// The text daily-run writes: note sections, weekly skeleton and model handoff.
import { NOT_AUTOMATED } from './constants.mjs';

/** Flatten vigil's open_work block (array or {p0:[],p1:[]}) to [{repo,title,priority}]. */
export function openWorkItems(ctx) {
    const ow = ctx?.open_work;
    let items = [];
    if (Array.isArray(ow)) items = ow;
    else if (ow && typeof ow === 'object') {
        for (const [k, v] of Object.entries(ow)) if (Array.isArray(v)) items.push(...v.map((i) => ({ priority: k.toUpperCase(), ...i })));
    }
    return items.map((i) => ({
        repo: i.repo || i.repo_name || i.repoName || '',
        title: String(i.title || i.text || '').trim(),
        priority: String(i.priority || i.p || '').toUpperCase(),
    })).filter((i) => i.repo && i.title && /^P[01]$/.test(i.priority));
}

const FUTURE_TAG = /\[(\d{4})-Q([1-4])\]/;
export function isFutureQuarter(title, today) {
    const m = title.match(FUTURE_TAG);
    if (!m) return false;
    const [y, mo] = today.split('-').map(Number);
    return Number(m[1]) * 4 + Number(m[2]) > y * 4 + Math.ceil(mo / 3);
}

/** Build the `## Tasks` lines. `active` is the set of repo names with activity today. */
export function tasksSection({ keySet, ctx, fetchError, active, skips, today }) {
    const out = [];
    if (!keySet) out.push('- Open work: vigil key not set (VIGIL_MCP_KEY); P0/P1 not listed.');
    else if (fetchError) out.push(`- Open work: vigil unavailable (${fetchError}); P0/P1 not listed.`);
    else {
        const items = openWorkItems(ctx).filter((i) => active.has(i.repo) && !isFutureQuarter(i.title, today));
        for (const i of items) out.push(`- ${i.priority} ${i.repo}: ${i.title}`);
        if (!items.length) out.push('- No P0/P1 tasks for repos active today.');
    }
    for (const s of skips) out.push(`- Human needed: ${s.repo} ${s.result} (${s.note})`);
    return out;
}

/** Repo Activity lines. `rows` = [{repo, prs:[{number,title,state}], issues:[...], commits:n}]. */
export function activitySection(rows, today) {
    const out = [];
    for (const r of rows) {
        const parts = [];
        if (r.prs.length) parts.push(r.prs.map((p) => `PR #${p.number} ${p.title} (${String(p.state).toLowerCase()})`).join(', '));
        if (r.commits) parts.push(`${r.commits} commit${r.commits === 1 ? '' : 's'}`);
        if (r.issues.length) parts.push(r.issues.map((p) => `issue #${p.number} ${p.title} (${String(p.state).toLowerCase()})`).join(', '));
        if (parts.length) out.push(`- **${r.repo}**: ${parts.join('; ')}`);
        if (r.error) out.push(`- **${r.repo}**: activity lookup failed (${r.error})`);
    }
    return out.length ? out : [`- No activity on tracked repos on ${today}.`];
}

export function renderNote({ today, activity, tasks, notes, reflections }) {
    return `# ${today}\n\n## Repo Activity\n${activity.join('\n')}\n\n## Tasks\n${tasks.join('\n')}\n\n## Notes\n${notes.join('\n')}\n\n## Reflections\n${reflections}\n`;
}

export const REFLECTIONS_PENDING = '_(pending model synthesis)_';
export const GOALS_PENDING = '- [ ] _(pending model goal seeding)_';
export const GOALS_FALLBACK = '- No goals seeded (model step did not run); set them by hand.';
export const REFLECTIONS_FALLBACK = 'Synthesis unavailable: the model step did not run today.';

/** Monday weekly-note skeleton. */
export function renderWeekNote({ week, monday, friday, review, activeProjects, linkSuggestions }) {
    const goals = review.exists ? GOALS_PENDING : '- No last review to seed goals from.';
    const links = linkSuggestions != null ? `\n- [ ] review ${linkSuggestions} link suggestions` : '';
    const lastWeek = review.exists ? `Last week (${review.week}): ${review.coverage || 'review present.'}` : 'No review last week.';
    return `# Week ${week.split('-W')[1]} — Mon ${monday} to Fri ${friday}\n\n## Goals\n${goals}${links}\n\n## Last Week Review\n${lastWeek}\n\n## Key Dates\n\n## Active Projects\n${activeProjects.length ? activeProjects.map((p) => `- ${p}`).join('\n') : 'None this week.'}\n`;
}

/** Handoff for the model step. skip_model is true when nothing needs synthesis. */
export function buildHandoff({ today, changed, stale, reflectionsDue, mondayGoals, saturdayReview, noteFile, notAutomated = NOT_AUTOMATED }) {
    const handoff = {
        date: today,
        note_file: noteFile,
        changed_repos: changed,
        stale_hubs: stale,
        reflections_due: reflectionsDue,
        monday_goals: mondayGoals,
        saturday_review: saturdayReview,
        not_automated: notAutomated,
    };
    handoff.skip_model = !(changed.length || stale.length || reflectionsDue || mondayGoals?.due || saturdayReview?.due);
    return handoff;
}
