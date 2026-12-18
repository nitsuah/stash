// ---------- publish guard (stash is a PUBLIC repo) ----------
import { repoSlug } from './repos.mjs';

/** Unpublished security work shows up as these branch / worktree names. `security/` is left out: doc paths use it. */
const SECURITY_REF = /(?<![\w-])(?:vuln|secfix)\/[A-Za-z0-9][\w.-]*|(?<![\w-])worktree-[\w-]*(?:codeql|vuln|secfix)[\w-]*/i;
/** Routine-written files. Mirrors under agent/repos/<repo>/ are copies of already-public docs. */
const SCANNED = /^agent\/(?:notes\/|reports\/|topics\/|repos\/[^/]+\.md$|VAULT-MAP\.md$)/;

const escapeRe = (t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** Added lines of a unified diff that must not be published: [{path, why}]. Never returns the text. */
export function findLeaks(diff, privateNames) {
    const names = privateNames.length ? `(?:${privateNames.map(escapeRe).join('|')})` : null;
    const activity = names && new RegExp(
        `\\*\\*${names}\\*\\*\\s*:|\\bP[0-3] ${names}\\s*:|(?<![\\w-])${names}(?:\\s*#\\d+|\\s+(?:(?:merged|opened|closed)\\s+)?(?:PR|issue)s?\\b|\\s+SKIPPED_|\\s+\\d+\\s+commits?\\b)`, 'i');
    const leaks = [];
    let path = '';
    for (const line of diff.split(/\r?\n/)) {
        if (line.startsWith('+++ ')) { path = line.slice(4).replace(/^"?b\//, '').replace(/"$/, ''); continue; }
        if (!line.startsWith('+') || !SCANNED.test(path)) continue;
        if (SECURITY_REF.test(line)) leaks.push({ path, why: 'security branch or worktree name' });
        else if (activity && activity.test(line)) leaks.push({ path, why: 'private repo activity' });
    }
    return leaks;
}

/** A public repo's PR or vigil title can name a private repo; mask the name so the note stays publishable. */
export function maskPrivate(text, privateNames) {
    return privateNames.reduce((t, n) => t.replace(new RegExp(`(?<![\\w-])${escapeRe(n)}(?![\\w-])`, 'gi'), '[private repo]'), String(text));
}

/**
 * Split tracked repos into publishable and private. Fails closed: a repo is publishable only when
 * scope.md does not mark it private AND GitHub says its visibility is PUBLIC right now.
 */
export function splitByVisibility(ctx, repos) {
    const open = [], closed = [];
    for (const r of repos) {
        const slug = r.private ? null : repoSlug(ctx, r);
        const v = slug ? ctx.gh(['repo', 'view', slug, '--json', 'visibility', '-q', '.visibility']) : null;
        (v && v.code === 0 && v.stdout.trim().toUpperCase() === 'PUBLIC' ? open : closed).push(r);
    }
    return { open, closed };
}
