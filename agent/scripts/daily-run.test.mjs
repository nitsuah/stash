import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import {
    localDate, isoWeek, parseScope, guardVerdict, isMergeCandidate, ciState, gateDecision, onlyCodeRabbitBlocks,
    parseStaleHubs, staleHubNames, openWorkItems, isFutureQuarter, tasksSection, activitySection, buildHandoff, parseSyncOutput,
    parseCli, runDaily, NOT_AUTOMATED, findLeaks, splitByVisibility, openPr, maskPrivate, worktreeSummary,
    impAgeHours, worktreeSweep,
} from './daily-run.mjs';

test('impAgeHours reads the UTC run stamp from imp branch names only', () => {
    const now = new Date(Date.UTC(2026, 10, 29, 18, 43));
    assert.equal(impAgeHours('imp/670-2611271843', now), 48);
    assert.equal(impAgeHours('imp/5-2611291843', now), 0);
    assert.equal(impAgeHours('fix/tool-server-restart', now), null);
    assert.equal(impAgeHours('imp/670', now), null);
    assert.equal(impAgeHours(undefined, now), null);
});

test('worktreeSweep removes disposable imp worktrees and keeps ones a PR or a person still needs', () => {
    const repoPath = mkdtempSync(join(tmpdir(), 'wts-'));
    const wt = (n) => join(repoPath, '..', n);
    const trees = {
        [wt('merged-dirty')]: 'imp/1-2611290000',   // merged PR, has debris -> remove
        [wt('running')]: 'imp/5-2611291130',        // clean, no commits yet (ancestry) = a live run -> keep
        [wt('stale-none')]: 'imp/2-2611250000',     // 4+ days, no open PR -> remove
        [wt('stale-open')]: 'imp/3-2611250000',     // 4+ days, open PR (fix rounds reuse it) -> keep
        [wt('fresh')]: 'imp/4-2611291000',          // a few hours old, unmerged -> keep
        [wt('manual-dirty')]: 'fix/manual',         // merged non-imp with changes -> flag only
    };
    const porcelain = [`worktree ${repoPath}\nbranch refs/heads/main`,
        ...Object.entries(trees).map(([p, b]) => `worktree ${p}\nbranch refs/heads/${b}`)].join('\n\n');
    const removed = [];
    const ctx = {
        apply: true, root: '/elsewhere', now: new Date(Date.UTC(2026, 10, 29, 12, 0)),
        git: (a, o) => {
            if (a[0] === 'worktree' && a[1] === 'list') return { code: 0, stdout: porcelain };
            if (a[0] === 'worktree' && a[1] === 'remove') { removed.push(a.at(-1)); return { code: 0, stdout: '' }; }
            if (a[0] === 'symbolic-ref') return { code: 0, stdout: 'origin/main' };
            if (a[0] === 'merge-base') return { code: ['imp/5-2611291130', 'fix/manual'].includes(a[2]) ? 0 : 1, stdout: '' };
            if (a[0] === 'status') return { code: 0, stdout: /fresh|running/.test(o.cwd) ? '' : '?? junk.txt' };
            if (a[0] === 'log') return { code: 0, stdout: String(Math.floor(Date.UTC(2026, 10, 25) / 1000)) };
            return { code: 0, stdout: '' };
        },
        gh: (a) => {
            const head = a[a.indexOf('--head') + 1], state = a[a.indexOf('--state') + 1];
            if (state === 'merged') return { code: 0, stdout: head === 'imp/1-2611290000' ? '[{"number":7}]' : '[]' };
            return { code: 0, stdout: state === 'open' && head === 'imp/3-2611250000' ? '[{"number":9}]' : '[]' };
        },
    };
    const res = worktreeSweep(ctx, [{ name: 'alpha', path: repoPath, slug: 'acme/alpha' }]);
    assert.deepEqual(removed.sort(), [wt('merged-dirty'), wt('stale-none')].sort());
    assert.ok(res.actions.some((x) => /REMOVED alpha imp\/2-2611250000 \(stale imp, \d+h, no open PR\)/.test(x)));
    assert.ok(res.actions.some((x) => x.includes('REMOVED alpha imp/1-2611290000 (merged PR #7)')));
    assert.ok(!res.actions.some((x) => x.includes('imp/5-')), 'a live run with no commits yet is never removed');
    assert.deepEqual(res.flagged, ['alpha fix/manual: merged (ancestry) but has uncommitted changes']);
});

const SCOPE = [
    '# Scope',
    '## Tracked (active)',
    '| Repo | Tier | Local path | GitHub URL | Org | Visibility |',
    '|---|---|---|---|---|---|',
    '| alpha | T1 | `/nonexistent/alpha` | https://github.com/acme/alpha | acme | public |',
    '| beta | — | `/nonexistent/beta` (formerly `old-beta`) | https://github.com/acme/beta (renamed) | acme | **private** |',
    '',
    '## Not tracked',
    '| Repo | Local path |',
    '|---|---|',
    '| fork | `/x` |',
    '',
].join('\n');

test('localDate uses local calendar fields, not UTC', () => {
    assert.equal(localDate(new Date(2026, 9, 30, 23, 30)), '2026-10-30');
    assert.equal(localDate(new Date(2026, 0, 2, 0, 5)), '2026-01-02');
});

test('isoWeek handles the ISO year boundary', () => {
    assert.equal(isoWeek('2027-01-02'), '2026-W53');
    assert.equal(isoWeek('2026-10-30'), '2026-W44');
    assert.equal(isoWeek('2026-10-26'), '2026-W44');
});

test('parseScope reads only the Tracked table with path, slug, aliases and visibility', () => {
    const r = parseScope(SCOPE);
    assert.deepEqual(r.map((x) => x.name), ['alpha', 'beta']);
    assert.equal(r[0].slug, 'acme/alpha');
    assert.equal(r[0].path, '/nonexistent/alpha');
    assert.deepEqual(r[1].aliases, ['old-beta']);
    assert.equal(r[1].private, true);
    assert.equal(r[0].private, false);
});

test('guardVerdict: merged note or exact open PR title means already ran', () => {
    assert.equal(guardVerdict({ noteMerged: false, openPrTitles: ['obn: daily note 2026-10-29'] }, '2026-10-30').ran, false);
    assert.equal(guardVerdict({ noteMerged: true, openPrTitles: [] }, '2026-10-30').ran, true);
    assert.equal(guardVerdict({ noteMerged: false, openPrTitles: ['obn: daily note 2026-10-30'] }, '2026-10-30').ran, true);
    assert.equal(guardVerdict({ noteMerged: false, openPrTitles: ['obn: daily note 2026-10-30 (retry)'] }, '2026-10-30').ran, false);
});

test('isMergeCandidate follows the DAILY conditions exactly', () => {
    const ok = { title: 'obn: daily note 2026-10-29', headRefName: 'obn/daily-note-2026-10-29', isCrossRepository: false, author: { login: 'nitsuah' }, createdAt: new Date(2026, 9, 29, 12).toISOString() };
    assert.equal(isMergeCandidate(ok, '2026-10-30'), true);
    assert.equal(isMergeCandidate(ok, '2026-10-29'), false, 'never merged the day it opens');
    assert.equal(isMergeCandidate({ ...ok, title: 'fix: obn: x' }, '2026-10-30'), false);
    assert.equal(isMergeCandidate({ ...ok, headRefName: 'obn-notes-run' }, '2026-10-30'), false);
    assert.equal(isMergeCandidate({ ...ok, isCrossRepository: true }, '2026-10-30'), false);
    assert.equal(isMergeCandidate({ ...ok, author: { login: 'someone' } }, '2026-10-30'), false);
});

test('ciState and gateDecision', () => {
    assert.equal(ciState([]), 'green');
    assert.equal(ciState([{ conclusion: 'SUCCESS' }, { conclusion: 'SKIPPED' }]), 'green');
    assert.equal(ciState([{ conclusion: 'FAILURE' }]), 'red');
    assert.equal(ciState([{ status: 'IN_PROGRESS', conclusion: '' }]), 'pending');
    assert.deepEqual(gateDecision({ diffOk: true, ci: 'green', isDraft: true }), { action: 'merge', ready: true });
    assert.equal(gateDecision({ diffOk: false, ci: 'green' }).action, 'skip');
    assert.equal(gateDecision({ diffOk: true, ci: 'red' }).action, 'skip');
    assert.equal(gateDecision({ diffOk: true, ci: 'pending' }).action, 'skip');
    const cr = { author: { login: 'coderabbitai' }, state: 'CHANGES_REQUESTED' };
    assert.equal(onlyCodeRabbitBlocks([cr]), true);
    assert.equal(onlyCodeRabbitBlocks([cr, { author: { login: 'human' }, state: 'CHANGES_REQUESTED' }]), false);
    assert.equal(onlyCodeRabbitBlocks([cr, { author: { login: 'coderabbitai' }, state: 'APPROVED' }]), false);
});

test('parseStaleHubs, openWorkItems, future quarter filter and sections', () => {
    assert.deepEqual(parseStaleHubs('- **Stale hubs** (no date; DAILY step 2 refreshes these first): [[repos/alpha|alpha]] (never) · [[repos/beta]] (2026-01-01)\n'), ['alpha', 'beta']);
    assert.deepEqual(parseStaleHubs('nothing'), []);
    const items = openWorkItems({ open_work: { p0: [{ repo: 'alpha', title: 'fix it' }], p1: [{ repo: 'beta', title: 'later [2027-Q1]' }], p2: [{ repo: 'alpha', title: 'x' }] } });
    assert.equal(items.length, 2);
    assert.equal(isFutureQuarter('later [2027-Q1]', '2026-10-30'), true);
    assert.equal(isFutureQuarter('now [2026-Q4]', '2026-10-30'), false);
    const t = tasksSection({ keySet: true, ctx: { open_work: items }, active: new Set(['alpha', 'beta']), skips: [{ repo: 'beta', result: 'SKIPPED_DIRTY', note: 'uncommitted changes' }], today: '2026-10-30' });
    assert.deepEqual(t, ['- P0 alpha: fix it', '- Human needed: beta SKIPPED_DIRTY (uncommitted changes)']);
    assert.match(tasksSection({ keySet: false, active: new Set(), skips: [], today: 'x' })[0], /vigil key not set/);
    assert.match(tasksSection({ keySet: true, fetchError: 'HTTP 500', active: new Set(), skips: [], today: 'x' })[0], /unavailable \(HTTP 500\)/);
    assert.deepEqual(activitySection([], '2026-10-30'), ['- No activity on tracked repos on 2026-10-30.']);
});

test('staleHubNames: a hub with no date is stale', () => {
    assert.deepEqual(staleHubNames([{ name: 'a', text: 'no dates here' }], '2026-12-05'), ['a']);
});
test('staleHubNames: exactly 30 days old is fresh', () => {
    assert.deepEqual(staleHubNames([{ name: 'b', text: 'Reviewed: 2026-11-05' }], '2026-12-05'), []);
});
test('staleHubNames: 31 days old is stale', () => {
    assert.deepEqual(staleHubNames([{ name: 'c', text: 'Reviewed: 2026-11-04' }], '2026-12-05'), ['c']);
});
test('staleHubNames: the newest of two dates wins', () => {
    assert.deepEqual(staleHubNames([{ name: 'd', text: 'Reviewed: 2026-10-01 and Last Validated: 2026-12-01' }], '2026-12-05'), []);
});
test('staleHubNames: an invalid calendar date is ignored, so the hub is stale', () => {
    assert.deepEqual(staleHubNames([{ name: 'e', text: 'Reviewed: 2026-02-31' }], '2026-12-05'), ['e']);
});

test('parseStaleHubs: a line without "):" still lists its hubs, keeping the first character', () => {
    assert.deepEqual(parseStaleHubs('- **Stale hubs** [[repos/alpha|alpha]]\n'), ['alpha']);
    assert.deepEqual(parseStaleHubs('**Stale hubs** [[repos/beta|beta]]\n'), ['beta']);
});

test('handoff shape and skip_model', () => {
    const base = { today: '2026-10-30', changed: [], stale: [], reflectionsDue: false, mondayGoals: null, saturdayReview: null, noteFile: 'agent/notes/2026-10-30.md' };
    const quiet = buildHandoff(base);
    assert.equal(quiet.skip_model, true);
    assert.deepEqual(Object.keys(quiet).sort(), ['changed_repos', 'date', 'monday_goals', 'not_automated', 'note_file', 'reflections_due', 'saturday_review', 'skip_model', 'stale_hubs']);
    assert.equal(buildHandoff({ ...base, changed: ['alpha'] }).skip_model, false);
    assert.equal(buildHandoff({ ...base, stale: ['b'] }).skip_model, false);
    assert.equal(buildHandoff({ ...base, reflectionsDue: true }).skip_model, false);
    assert.equal(buildHandoff({ ...base, mondayGoals: { due: true } }).skip_model, false);
    assert.equal(buildHandoff({ ...base, saturdayReview: { due: true } }).skip_model, false);
    assert.equal(buildHandoff({ ...base, mondayGoals: { due: false } }).skip_model, true);
});

test('parseSyncOutput and parseCli', () => {
    const r = parseSyncOutput('\n[alpha]\n  [upd] README.md\n  2 file(s) copied\n\n[beta]\n  [prune-held] 30 stale files exceed -MaxPrune 25; nothing deleted.\n  0 file(s) copied\n');
    assert.deepEqual(r.map((x) => [x.repo, x.files, x.held]), [['alpha', 2, 0], ['beta', 0, 30]]);
    assert.equal(parseCli([]).apply, false);
    assert.equal(parseCli(['--apply']).apply, true);
    assert.equal(parseCli(['--apply', '--dry-run']).apply, false);
    assert.throws(() => parseCli(['--bogus']));
    assert.throws(() => parseCli(['--date', 'tomorrow']));
});

function fixture() {
    const root = mkdtempSync(join(tmpdir(), 'dr-'));
    mkdirSync(join(root, 'agent', 'projects'), { recursive: true });
    writeFileSync(join(root, 'agent', 'projects', 'scope.md'), SCOPE);
    writeFileSync(join(root, 'agent', 'VAULT-MAP.md'), '- **Stale hubs** (x): [[repos/alpha|alpha]] (never)\n');
    return root;
}
const MUTATING = [/^git push/, /^git commit/, /^git checkout/, /^git pull/, /^git add/, /^gh pr merge/, /^gh pr ready/, /^gh pr create/, /^git worktree (remove|prune)/];

function stub(calls, over = {}) {
    return (cmd, args) => {
        const line = `${cmd} ${args.join(' ')}`;
        calls.push(line);
        for (const [re, res] of Object.entries(over)) if (new RegExp(re).test(line)) return res;
        if (/^git cat-file/.test(line)) return { code: 128, stdout: '', stderr: '' };
        if (/^git remote get-url origin$/.test(line)) return { code: 0, stdout: 'https://github.com/nitsuah/stash.git\n', stderr: '' };
        if (/^gh pr list .*--json title$/.test(line)) return { code: 0, stdout: '[]', stderr: '' };
        if (/^gh pr list .*isCrossRepository/.test(line)) {
            const pr = { number: 7, title: 'obn: daily note 2026-10-29', headRefName: 'obn/daily-note-2026-10-29', isCrossRepository: false, author: { login: 'nitsuah' }, createdAt: new Date(2026, 9, 29, 9).toISOString() };
            return { code: 0, stdout: JSON.stringify([pr]), stderr: '' };
        }
        if (/^gh pr view 7/.test(line)) return { code: 0, stdout: JSON.stringify({ isDraft: true, statusCheckRollup: [], reviews: [] }), stderr: '' };
        if (/^gh repo view /.test(line)) return { code: 0, stdout: 'PUBLIC\n', stderr: '' };
        if (/^gh (pr|issue) list/.test(line)) return { code: 0, stdout: '[]', stderr: '' };
        if (/^pwsh/.test(line)) return { code: 0, stdout: '\n[alpha]\n  1 file(s) copied\n', stderr: '' };
        if (/git (diff|status)/.test(line) && /agent\/repos\/alpha/.test(line)) return { code: 0, stdout: ' agent/repos/alpha/README.md | 2 +-\n', stderr: '' };
        return { code: 0, stdout: '', stderr: '' };
    };
}

test('dry-run: no push/merge/commit calls, no tracked writes, handoff written, NOT AUTOMATED listed', async () => {
    const root = fixture();
    const calls = [];
    const out = [];
    const s = await runDaily({ root, date: '2026-10-30', now: () => new Date(2026, 9, 30, 8, 0), run: stub(calls), env: {}, out: (l) => out.push(l) });
    assert.equal(s.exit, 0);
    for (const c of calls) for (const re of MUTATING) assert.ok(!re.test(c), `mutating call in dry-run: ${c}`);
    assert.ok(out.some((l) => l.includes('WOULD') && l.includes('merge #7')));
    assert.ok(calls.some((c) => /^pwsh .*-DryRun/.test(c)), 'sync runs with -DryRun');
    for (const n of NOT_AUTOMATED) assert.ok(out.includes(`NOT AUTOMATED: ${n}`));
    assert.ok(out.some((l) => l.startsWith('model: WOULD run')));
    assert.equal(existsSync(join(root, 'agent', 'notes', '2026-10-30.md')), false);
    assert.equal(existsSync(join(root, 'agent', 'logs')), false);
    const h = JSON.parse(readFileSync(join(root, 'agent', 'reports', 'daily-handoff.json'), 'utf8'));
    assert.deepEqual(h.changed_repos, ['alpha']);
    assert.deepEqual(h.stale_hubs, ['alpha']);
    assert.equal(h.skip_model, false);
});

test('guard failure fails closed with INCOMPLETE and nothing else runs', async () => {
    const root = fixture();
    const calls = [];
    const out = [];
    const s = await runDaily({ root, date: '2026-10-30', run: stub(calls, { '^git fetch -q origin': { code: 1, stdout: '', stderr: 'boom' } }), env: {}, out: (l) => out.push(l) });
    assert.equal(s.exit, 2);
    assert.equal(out[1], 'INCOMPLETE: once-per-day guard could not run');
    assert.ok(!calls.some((c) => /^pwsh|^gh pr merge/.test(c)));
});

test('guard hit: dry-run still evaluates the gate but creates no note', async () => {
    const root = fixture();
    const out = [];
    const s = await runDaily({ root, date: '2026-10-30', run: stub([], { '^git cat-file': { code: 0, stdout: '', stderr: '' } }), env: {}, out: (l) => out.push(l) });
    assert.equal(s.noteWritten, false);
    assert.equal(s.guard.ran, true);
    assert.ok(out.includes('guard hit: no note or PR created'));
});

const diffFor = (path, line) => `diff --git a/${path} b/${path}\n--- a/${path}\n+++ b/${path}\n@@ -0,0 +1 @@\n+${line}\n`;

test('findLeaks blocks private activity and security refs, not mirrors or plain mentions', () => {
    const note = 'agent/notes/2026-10-30.md';
    for (const line of ['- **beta**: PR #3 secret work (open)', '- P1 beta: rotate', '- Human needed: beta SKIPPED_DIRTY (x)',
        '- Wins: beta merged PR 12', '- old-beta #4', '- flagged: alpha vuln/alpha-1234abcd: unmerged', '- alpha worktree-alpha-codeql-fix']) {
        assert.equal(findLeaks(diffFor(note, line), ['beta', 'old-beta']).length, 1, line);
    }
    for (const line of ['- Mirror changes: alpha, beta.', '- **alpha**: PR #9 add beta coverage (merged), issue #2 x (open)',
        '- [[reports/cloud/week-vuln/week-vuln-2026-10-01|x]]', '- see docs/security/README', '- acme-beta #4']) {
        assert.equal(findLeaks(diffFor(note, line), ['beta']).length, 0, line);
    }
    assert.equal(maskPrivate('close Beta and old-beta items, keep betamax', ['beta', 'old-beta']), 'close [private repo] and [private repo] items, keep betamax');
    assert.equal(findLeaks(diffFor(note, '- **alpha**: PR #3 fix (open)'), ['beta']).length, 0);
    assert.equal(findLeaks(diffFor('agent/repos/alpha/docs/SECURITY.md', 'use a security/policy file'), []).length, 0);
    assert.equal(findLeaks(diffFor('agent/repos/alpha.md', 'see vuln/abc'), []).length, 1);
    assert.equal(findLeaks(`+++ b/${note}\n-- **beta**: removed\n`, ['beta']).length, 0);
    assert.ok(!JSON.stringify(findLeaks(diffFor(note, '- **beta**: topsecret'), ['beta'])).includes('topsecret'));
});

test('splitByVisibility fails closed', () => {
    const ctx = { gh: (a) => (a[2] === 'acme/alpha' ? { code: 0, stdout: 'PUBLIC\n' } : a[2] === 'acme/hidden' ? { code: 0, stdout: 'PRIVATE\n' } : { code: 1, stdout: '' }) };
    const r = splitByVisibility(ctx, [
        { name: 'alpha', slug: 'acme/alpha', private: false }, { name: 'beta', slug: 'acme/alpha', private: true },
        { name: 'hidden', slug: 'acme/hidden', private: false }, { name: 'err', slug: 'acme/err', private: false }, { name: 'none', slug: null, private: false },
    ]);
    assert.deepEqual(r.open.map((x) => x.name), ['alpha']);
    assert.deepEqual(r.closed.map((x) => x.name), ['beta', 'hidden', 'err', 'none']);
});

for (const [what, over] of [
    ['checkout fails', { '^git checkout main': { code: 1, stdout: '', stderr: 'blocked' } }],
    ['fast-forward fails', { '^git merge --ff-only': { code: 128, stdout: '', stderr: 'diverged' } }],
    ['main is ahead', { '^git rev-parse HEAD$': { code: 0, stdout: 'aaa\n', stderr: '' }, '^git rev-parse origin/main$': { code: 0, stdout: 'bbb\n', stderr: '' } }],
]) {
    test(`apply stops before syncing or pushing when ${what}`, async () => {
        const root = fixture();
        const calls = [];
        const s = await runDaily({ root, apply: true, date: '2026-10-30', run: stub(calls, over), env: {}, out: () => {} });
        assert.equal(s.exit, 2);
        assert.equal(s.incomplete, 'main');
        assert.ok(!calls.some((c) => /^pwsh|^git push|^git commit|^gh pr create/.test(c)));
        assert.equal(existsSync(join(root, 'agent', 'notes', '2026-10-30.md')), false);
    });
}

test('openPr never pushes a leaking diff, and returns to main', () => {
    const calls = [];
    const run = stub(calls, {
        '^git diff -M': { code: 0, stdout: diffFor('agent/notes/2026-10-30.md', '- **beta**: PR #1 x (open)'), stderr: '' },
    });
    const ctx = { today: '2026-10-30', now: new Date(2026, 9, 30, 8), git: (a) => run('git', a), gh: (a) => run('gh', a), py: () => ({ code: 0, stdout: '' }) };
    assert.throws(() => openPr(ctx, ['agent/notes/2026-10-30.md'], ['beta']), /publish blocked/);
    assert.ok(!calls.some((c) => /^git push|^gh pr create/.test(c)));
    assert.equal(calls.at(-1), 'git checkout main');
});

test('apply writes a note with no private activity or branch names, and never queries the private repo', async () => {
    const root = fixture();
    mkdirSync(join(root, 'agent', 'notes'), { recursive: true });
    const calls = [];
    const run = stub(calls, {
        '^gh pr list --repo acme/': { code: 0, stdout: JSON.stringify([{ number: 4, title: 'visible work', state: 'OPEN' }]), stderr: '' },
    });
    await runDaily({ root, apply: true, noModel: true, date: '2026-10-30', now: () => new Date(2026, 9, 30, 8), run, env: {}, out: () => {} });
    const note = readFileSync(join(root, 'agent', 'notes', '2026-10-30.md'), 'utf8');
    assert.match(note, /\*\*alpha\*\*: PR #4 visible work/);
    assert.ok(!/beta/.test(note), note);
    assert.match(note, /Human needed: 2 repo\(s\) skipped/);
    assert.ok(!calls.some((c) => /acme\/beta/.test(c)));
});

test('worktreeSummary counts successful and failed removals separately', () => {
    const wt = { actions: ['REMOVED a x (ancestry)', 'REMOVE_FAILED a y (ancestry)'], flagged: ['z'] };
    assert.equal(worktreeSummary(wt, true), '1 removed, 1 failed to remove, 1 flagged');
    assert.equal(worktreeSummary({ actions: ['WOULD_REMOVE a x (ancestry)'], flagged: [] }, false), '1 would be removed, 0 flagged');
});

test('a failed visibility lookup still masks the repo name, and held prunes are only counted', async () => {
    const root = fixture();
    mkdirSync(join(root, 'agent', 'notes'), { recursive: true });
    writeFileSync(join(root, 'agent', 'projects', 'scope.md'), SCOPE.replace('**private**', 'public'));
    const run = stub([], {
        '^gh repo view acme/beta': { code: 1, stdout: '', stderr: 'timeout' },
        '^gh pr list --repo acme/alpha': { code: 0, stdout: JSON.stringify([{ number: 4, title: 'integrate beta deployment', state: 'OPEN' }]), stderr: '' },
        '^pwsh': { code: 0, stdout: '\n[beta]\n  [prune-held] 30 stale files exceed -MaxPrune 25; nothing deleted.\n  0 file(s) copied\n', stderr: '' },
    });
    await runDaily({ root, apply: true, noModel: true, date: '2026-10-30', now: () => new Date(2026, 9, 30, 8), run, env: {}, out: () => {} });
    const note = readFileSync(join(root, 'agent', 'notes', '2026-10-30.md'), 'utf8');
    assert.match(note, /integrate \[private repo\] deployment/);
    assert.match(note, /Mirror prune held for 1 repo\(s\)/);
    assert.ok(!/beta/.test(note), note);
});

test('runMergeGate leaves a PR open when its ref cannot be fetched', async () => {
    const { runMergeGate } = await import('./daily-run-lib/merge-gate.mjs');
    const pr = { number: 7, title: 'obn: daily note', headRefName: 'obn/daily-note', isCrossRepository: false, author: { login: 'nitsuah' }, createdAt: new Date(2026, 9, 29, 12).toISOString() };
    const ghCalls = [];
    const lines = [];
    const results = runMergeGate({
        today: '2026-10-30',
        apply: true,
        gh: (args) => { ghCalls.push(args[1]); return { code: 0, stdout: JSON.stringify([pr]), stderr: '' }; },
        git: () => ({ code: 128, stdout: '', stderr: 'remote not found\n' }),
        py: () => assert.fail('the diff check must not run on a stale FETCH_HEAD'),
        out: (line) => lines.push(line),
    });
    assert.deepEqual(results, [{ number: 7, outcome: 'left open: git fetch failed (remote not found)' }]);
    assert.deepEqual(lines, ['gate: #7 would NOT merge (git fetch failed)']);
    assert.deepEqual(ghCalls, ['list']);
});
