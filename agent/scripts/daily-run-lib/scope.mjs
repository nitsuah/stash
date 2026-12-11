// Parsers for the text daily-run reads: scope.md, VAULT-MAP.md and sync-repos.ps1 output.

/** Parse the "## Tracked" table of scope.md (same semantics as obn_health.tracked_repos, plus path/url/visibility). */
export function parseScope(text) {
    const repos = [];
    let inTracked = false;
    for (const line of text.split(/\r?\n/)) {
        if (line.startsWith('## ')) { inTracked = line.startsWith('## Tracked'); continue; }
        if (!inTracked || !line.startsWith('|')) continue;
        const cells = line.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim());
        const name = cells[0].replace(/[` ]/g, '');
        if (!name || name.toLowerCase() === 'repo' || /^[-: ]+$/.test(name)) continue;
        const path = (cells[2] || '').match(/`([^`]+)`/)?.[1] || null;
        const gh = (cells[3] || '').match(/github\.com\/([^/\s)]+)\/([^/\s)]+)/);
        repos.push({
            name,
            aliases: [...line.matchAll(/formerly `([\w.-]+)`/g)].map((m) => m[1]),
            path,
            slug: gh ? `${gh[1]}/${gh[2].replace(/[.,;]+$/, '')}` : null,
            private: /private/i.test(cells[5] || ''),
        });
    }
    return repos;
}

/** Names on the "Stale hubs" line of VAULT-MAP.md. */
export function parseStaleHubs(vaultMap) {
    const line = vaultMap.split(/\r?\n/).find((l) => l.includes('**Stale hubs**'));
    if (!line) return [];
    const idx = line.indexOf('):');
    // Without '):' read the whole line, so the first character is not dropped.
    const after = idx === -1 ? line : line.slice(idx + 2);
    return [...after.matchAll(/\[\[([^\]]+)\]\]/g)].map((m) => {
        const target = m[1].split('|');
        return (target[1] || target[0].split('/').pop()).replace(/\.md$/, '').trim();
    });
}

/** Hub names with no valid Reviewed / Last Validated date in the last 30 days (same rule as build-vault-indexes.py). */
export function staleHubNames(hubs, today) {
    const day = (s) => new Date(`${s}T00:00:00Z`);
    const now = day(today).getTime();
    return hubs.filter(({ text }) => {
        const dates = [...text.matchAll(/(?:Reviewed|Last Validated)\W{0,4}(\d{4}-\d{2}-\d{2})/g)]
            .map((m) => m[1])
            .filter((s) => !Number.isNaN(day(s).getTime()) && day(s).toISOString().slice(0, 10) === s)
            .map((s) => day(s).getTime());
        return !dates.length || (now - Math.max(...dates)) / 86400000 > 30;
    }).map((h) => h.name);
}

/** Interpret `sync-repos.ps1` stdout: per-repo staged-file counts, prunes and held prunes. */
export function parseSyncOutput(stdout) {
    const repos = [];
    let cur = null;
    for (const raw of stdout.split(/\r?\n/)) {
        const line = raw.trim();
        const head = line.match(/^\[([\w.-]+)\]$/);
        if (head && !['NEW', 'upd', 'sync', 'prune', 'SKIP', 'ERROR', 'WARN', 'PRIVATE', 'prune-held'].includes(head[1])) { cur = { repo: head[1], files: 0, pruned: [], held: 0, skipped: null }; repos.push(cur); continue; }
        if (!cur) continue;
        let m;
        if ((m = line.match(/^(\d+) file\(s\)/))) cur.files = Number(m[1]);
        else if ((m = line.match(/^\[prune-held\] (\d+) stale/))) cur.held = Number(m[1]);
        else if ((m = line.match(/^\[prune\] (?:removed|would remove) (.+)$/)) || (m = line.match(/^\[prune\] (\S+)$/))) cur.pruned.push(m[1]);
        else if (line.startsWith('[SKIP]') || line.startsWith('[ERROR]') || line.startsWith('[PRIVATE]')) cur.skipped = line;
    }
    return repos;
}
