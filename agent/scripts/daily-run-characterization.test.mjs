// Characterization of daily-run.mjs, recorded before it was split into daily-run-lib/.
// Every external command is faked. Each scenario hashes the commands issued, the console lines,
// the returned summary and every file written. Set CHARACTERIZE_DUMP=<dir> to write the traces.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { chmodSync, cpSync, existsSync, mkdtempSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as daily from './daily-run.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
// sha256 of each trace, recorded from the unsplit daily-run.mjs (fc4649e).
const GOLDEN = {
    dry_friday: '2106695bcfa6dba388a418da54c5ff9aad1c6e2f33d4289943c18e8b750e01f4',
    apply_friday_vigil: 'eadc2d4dd5c42b0a0c782c3d4ffc7ac71f89f90a434bb31efd5a1c575d542980',
    apply_monday: '50b06084c26cdc7333d1c5cb38e3681ea43718b217ffd774942e25969c2b7d75',
    dry_monday_no_review: '4b1a87c7cecbe4f241a823331aaec15ce12dcd50649de82343d0fd7d124d9ae7',
    apply_saturday: 'fc6c0b33043699f77c65aa8d00ca930566e674e426cd03caf3e585f47a63552e',
    apply_guard_hit: '16adc6e1de70051ec2b08b5132921fd0b4a4ab88c5b87e38a3b5ac6ffc9c7f16',
    apply_guard_fails: '36eb0e384cfb97d56b85b653e3bf1cc50de9103398b0501857fcc414b077f378',
    apply_main_fails: '088c641dd04a20417272023a0b47538f06ce8edafec197aa029bb5cb824f61fb',
    apply_leak_blocked: 'ddec30fa6a36a8faa875eec7bc4aa444eebb2fa8590e54eb6326153c4a913f06',
    reexec: '12f5754eaf2625d35148040015d0f3812ddb8807bb6fdced18ad31ba4e867cae',
};

function check(name, trace) {
    const text = JSON.stringify(trace, null, 1);
    const digest = createHash('sha256').update(text).digest('hex');
    if (process.env.CHARACTERIZE_DUMP) {
        writeFileSync(join(process.env.CHARACTERIZE_DUMP, `daily-${name}.json`), text);
        console.log(`GOLDEN ${name} ${digest}`);
    }
    assert.equal(digest, GOLDEN[name], `${name} changed (set CHARACTERIZE_DUMP to compare traces)`);
}

test('the exported names are unchanged', () => {
    assert.deepEqual(Object.keys(daily).sort(), [
        'GOALS_FALLBACK', 'GOALS_PENDING', 'IMP_WORKTREE_MAX_HOURS', 'NOT_AUTOMATED', 'REFLECTIONS_FALLBACK',
        'REFLECTIONS_PENDING', 'REPO_SLUG', 'VIGIL_URL', 'activitySection', 'addDays', 'appendLog', 'buildHandoff',
        'ciState', 'defaultRun', 'findLeaks', 'gateDecision', 'guardVerdict', 'impAgeHours', 'impSweepReason',
        'invokeModel', 'isFutureQuarter', 'isMergeCandidate', 'isoWeek', 'localDate', 'localTime', 'maskPrivate',
        'mirrorGate', 'onlyCodeRabbitBlocks', 'openPr', 'openWorkItems', 'parseCli', 'parseScope', 'parseStaleHubs',
        'parseSyncOutput', 'proveRun', 'pullSweep', 'refreshMain', 'renderNote', 'renderWeekNote', 'runDaily',
        'runGuard', 'runMergeGate', 'splitByVisibility', 'staleHubNames', 'stamp', 'tasksSection', 'weekday',
        'worktreeSummary', 'worktreeSweep',
    ]);
});

function files(root, dir = root, out = {}) {
    for (const name of readdirSync(dir).sort()) {
        const full = join(dir, name);
        if (statSync(full).isDirectory()) files(root, full, out);
        else out[relative(root, full).split(sep).join('/')] = readFileSync(full, 'utf8');
    }
    return out;
}

/** A stash root with three tracked repos: two with a local clone directory, one private. */
function fixture() {
    const base = mkdtempSync(join(tmpdir(), 'drc-'));
    const root = join(base, 'stash');
    for (const d of ['agent/projects/Alpha', 'agent/notes', 'agent/reports', 'clones/alpha', 'clones/gamma', 'clones/wt-old', 'clones/wt-imp']) mkdirSync(join(root, d), { recursive: true });
    writeFileSync(join(root, 'agent', 'projects', 'scope.md'), [
        '## Tracked (active)',
        '| Repo | Tier | Local path | GitHub URL | Org | Visibility |',
        '|---|---|---|---|---|---|',
        `| alpha | T1 | \`${join(root, 'clones', 'alpha')}\` | https://github.com/acme/alpha | acme | public |`,
        '| beta | T2 | `/nonexistent/beta` (formerly `old-beta`) | https://github.com/acme/beta | acme | private |',
        `| gamma | T2 | \`${join(root, 'clones', 'gamma')}\` | none | acme | public |`,
        '',
    ].join('\n'));
    writeFileSync(join(root, 'agent', 'VAULT-MAP.md'), '- **Stale hubs** (x): [[repos/alpha|alpha]] (never) [[repos/other]]\n');
    return root;
}

function fakeRun(root, calls, over = {}) {
    return (cmd, args, opts = {}) => {
        const line = `${cmd} ${args.join(' ')}`;
        calls.push([line, opts.cwd ?? null, opts.timeout ?? null]);
        for (const [re, res] of Object.entries(over)) if (new RegExp(re).test(line)) return typeof res === 'function' ? res() : res;
        const ok = (stdout = '') => ({ code: 0, stdout, stderr: '' });
        if (/^git cat-file/.test(line)) return { code: 128, stdout: '', stderr: '' };
        if (/^git remote get-url origin$/.test(line)) return ok('git@github.com:acme/gamma.git\n');
        if (/^gh pr list .*--json title$/.test(line)) return ok('[]');
        if (/^gh pr list .*isCrossRepository/.test(line)) {
            const pr = (number, day) => ({ number, title: `obn: daily note ${day}`, headRefName: `obn/daily-note-${number}`, isCrossRepository: false, author: { login: 'nitsuah' }, createdAt: new Date(2026, 9, 1, 9).toISOString() });
            return ok(JSON.stringify([pr(7, 'a'), pr(8, 'b'), pr(9, 'c')]));
        }
        if (/^gh pr view 7/.test(line)) return ok(JSON.stringify({ isDraft: true, statusCheckRollup: [], reviews: [{ author: { login: 'coderabbitai' }, state: 'CHANGES_REQUESTED' }] }));
        if (/^gh pr view 8/.test(line)) return ok(JSON.stringify({ isDraft: false, statusCheckRollup: [{ conclusion: 'FAILURE' }], reviews: [] }));
        if (/^gh pr view 9/.test(line)) return ok(JSON.stringify({ isDraft: false, statusCheckRollup: [], reviews: [] }));
        if (/check-generated-diff\.py origin\/main FETCH_HEAD/.test(line)) return calls.filter(([c]) => c.includes('FETCH_HEAD') && c.includes('check-generated')).length === 3 ? { code: 1, stdout: 'bad:\n  src/x.js\n', stderr: '' } : ok();
        if (/^gh pr merge 7 .*--delete-branch$/.test(line)) return { code: 1, stdout: '', stderr: 'blocked' };
        if (/^gh repo view /.test(line)) return ok('PUBLIC\n');
        if (/^gh pr list --repo \S+ --head imp\//.test(line)) return ok('[]');
        if (/^gh pr list --repo \S+ --head/.test(line)) return ok('[]');
        if (/^gh pr list --repo acme\/alpha --state all/.test(line)) return ok(JSON.stringify([{ number: 4, title: 'mention old-beta work', state: 'MERGED' }]));
        if (/^gh issue list --repo acme\/alpha/.test(line)) return ok(JSON.stringify([{ number: 5, title: 'an issue', state: 'OPEN' }]));
        if (/^gh pr list --repo acme\/gamma --state all/.test(line)) return { code: 1, stdout: '', stderr: 'rate limited\nmore' };
        if (/^gh (pr|issue) list/.test(line)) return ok('[]');
        if (/^gh pr view obn\//.test(line)) return ok('MERGED\n');
        if (/^gh pr create/.test(line)) return ok('https://github.com/nitsuah/stash/pull/99\n');
        if (/^pwsh/.test(line)) return ok('\n[alpha]\n  [upd] README.md\n  [prune] old.md\n  2 file(s) copied\n[beta]\n  [prune-held] 30 stale files\n  0 file(s) copied\n[gamma]\n  [SKIP] missing\n');
        if (/^git status --short --branch$/.test(line)) return ok(opts.cwd?.endsWith('gamma') ? '## topic...origin/topic\n' : '## main...origin/main\n');
        if (/^git symbolic-ref/.test(line)) return ok('origin/main\n');
        if (/^git rev-list --count/.test(line)) return ok('3\n');
        if (/^git rev-parse/.test(line)) return ok('abc\n');
        if (/^git worktree list/.test(line)) return ok(opts.cwd?.endsWith('alpha') ? [
            `worktree ${opts.cwd}\nbranch refs/heads/main`,
            `worktree ${join(root, 'clones', 'wt-old')}\nbranch refs/heads/fix/old`,
            `worktree ${join(root, 'clones', 'wt-imp')}\nbranch refs/heads/imp/3-2501010000`,
        ].join('\n\n') : '');
        if (/^git merge-base/.test(line)) return { code: 1, stdout: '', stderr: '' };
        if (/^git log -1 --format=%ct/.test(line)) return ok('1000000000\n');
        if (/^git log --since=7 days ago/.test(line)) return ok('2026-10-01\n');
        if (/^git log --since=/.test(line)) return ok('abc one\ndef two\n');
        if (/^git (diff|status) .*agent\/repos\/alpha/.test(line)) return ok(' agent/repos/alpha/README.md | 2 +-\n');
        if (/^git status --porcelain -z$/.test(line)) return ok(' M agent/repos/alpha/README.md\0?? agent/notes/x.md\0?? stray.txt\0');
        if (/find-orphans\.py/.test(line)) return { code: 1, stdout: 'notes: 3 orphans: 1\nother\n', stderr: '' };
        return ok();
    };
}

const vigilOk = async () => ({ ok: true, json: async () => ({ open_work: { p0: [{ repo: 'alpha', title: 'urgent old-beta fix' }], p1: [{ repo: 'alpha', title: 'later [2030-Q1]' }] } }) });

async function scenario(date, opts = {}, prepare = () => {}, over = {}) {
    const root = fixture();
    prepare(root);
    const calls = [], out = [];
    const [y, m, d] = date.split('-').map(Number);
    const summary = await daily.runDaily({ root, date, now: () => new Date(y, m - 1, d, 8, 5), run: fakeRun(root, calls, over), env: {}, out: (l) => out.push(l), ...opts });
    // The one machine-specific values: the temp root, the node binary and the python command name.
    const scrub = (v) => JSON.stringify(v).split(root).join('<ROOT>').split(process.execPath).join('<NODE>').replace(/\bpython3? agent/g, 'PY agent');
    return JSON.parse(scrub({ summary, calls, out, files: files(root) }));
}

const review = (root) => writeFileSync(join(root, 'agent', 'notes', '2026-W44.md'), '# w\n## Week Review\n**Coverage:** 4/5 days\n');

const SCENARIOS = {
    dry_friday: () => scenario('2026-10-30'),
    apply_friday_vigil: () => scenario('2026-10-30', { apply: true, env: { VIGIL_MCP_KEY: 'fake' }, fetch: vigilOk }),
    apply_monday: () => scenario('2026-11-02', { apply: true }, (root) => {
        review(root);
        writeFileSync(join(root, 'agent', 'reports', 'link-suggestions-2026-11-02.md'), '- a\n- b\nx\n');
    }),
    dry_monday_no_review: () => scenario('2026-11-02'),
    apply_saturday: () => scenario('2026-10-31', { apply: true, noModel: true, env: { VIGIL_MCP_KEY: 'fake' }, fetch: async () => ({ ok: false, status: 503 }) }, (root) => {
        writeFileSync(join(root, 'agent', 'notes', '2026-W44.md'), '# w\n');
        writeFileSync(join(root, 'agent', 'notes', '2026-10-30.md'), '# d\n');
    }),
    apply_guard_hit: () => scenario('2026-10-30', { apply: true }, () => {}, { '^git cat-file': { code: 0, stdout: '', stderr: '' } }),
    apply_guard_fails: () => scenario('2026-10-30', { apply: true }, () => {}, { '^gh pr list .*--json title$': { code: 1, stdout: '', stderr: 'boom' } }),
    apply_main_fails: () => scenario('2026-10-30', { apply: true }, () => {}, { '^git merge --ff-only': { code: 1, stdout: '', stderr: 'diverged' } }),
    apply_leak_blocked: async () => {
        const diff = { code: 0, stdout: '+++ b/agent/notes/2026-10-30.md\n+- **beta**: secret\n', stderr: '' };
        let error;
        const trace = await scenario('2026-10-30', { apply: true, noModel: true }, () => {}, { '^git diff -M': diff }).catch((e) => { error = e.message; });
        return { error, trace };
    },
};

for (const [name, run] of Object.entries(SCENARIOS)) {
    test(`${name} is unchanged`, { skip: process.platform === 'win32' }, async () => check(name, await run()));
}

test('apply re-runs itself when the pull changed daily-run.mjs', { skip: process.platform === 'win32' }, async () => {
    const self = (root) => join(root, 'agent', 'scripts', 'daily-run.mjs');
    let root;
    const trace = await scenario('2026-10-30', { apply: true, noModel: true }, (r) => {
        root = r;
        mkdirSync(join(r, 'agent', 'scripts'), { recursive: true });
        writeFileSync(self(r), 'old');
    }, {
        '^git merge --ff-only': () => { writeFileSync(self(root), 'new'); return { code: 0, stdout: '', stderr: '' }; },
        'daily-run\\.mjs --apply': { code: 3, stdout: 'child out\n', stderr: 'child err\n' },
    });
    assert.equal(trace.summary.reexec, true);
    check('reexec', trace);
});

// Added with the split: the script is now several files, and a pull that changes only a module must
// still hand over to the new version.
for (const [what, touch] of [
    ['changes a module', (lib) => writeFileSync(join(lib, 'note.mjs'), 'new')],
    ['adds a module', (lib) => writeFileSync(join(lib, 'extra.mjs'), 'new')],
]) {
    test(`apply re-runs itself when the pull ${what} in daily-run-lib/`, async () => {
        let lib;
        const trace = await scenario('2026-10-30', { apply: true, noModel: true }, (r) => {
            lib = join(r, 'agent', 'scripts', 'daily-run-lib');
            mkdirSync(lib, { recursive: true });
            writeFileSync(join(r, 'agent', 'scripts', 'daily-run.mjs'), 'same');
            writeFileSync(join(lib, 'note.mjs'), 'old');
        }, {
            '^git merge --ff-only': () => { touch(lib); return { code: 0, stdout: '', stderr: '' }; },
            'daily-run\.mjs --apply': { code: 0, stdout: '', stderr: '' },
        });
        assert.equal(trace.summary.reexec, true);
    });
}

/** Copy the script (and its modules) into a temp stash tree, so the default --root comes from its own path. */
function cliTree() {
    const root = fixture();
    const scripts = join(root, 'agent', 'scripts');
    mkdirSync(scripts, { recursive: true });
    cpSync(join(HERE, 'daily-run.mjs'), join(scripts, 'daily-run.mjs'));
    if (existsSync(join(HERE, 'daily-run-lib'))) cpSync(join(HERE, 'daily-run-lib'), join(scripts, 'daily-run-lib'), { recursive: true });
    const bin = join(root, '..', 'bin');
    mkdirSync(bin);
    for (const [name, body] of Object.entries({ git: 'case "$1" in cat-file) exit 128;; esac', gh: 'case "$*" in "pr list"*) echo "[]";; esac', pwsh: ':' })) {
        writeFileSync(join(bin, name), `#!/bin/sh\n${body}\n`);
        chmodSync(join(bin, name), 0o755);
    }
    return { root, script: join(scripts, 'daily-run.mjs'), env: { PATH: `${bin}:${process.env.PATH}`, HOME: root } };
}

test('CLI: default root is found from the script path, dry-run exits 0', { skip: process.platform === 'win32' }, () => {
    const { root, script, env } = cliTree();
    const r = spawnSync(process.execPath, [script, '--date', '2026-10-30'], { env, encoding: 'utf8', cwd: tmpdir() });
    assert.equal(r.status, 0, r.stderr);
    assert.match(r.stdout, /^daily-run 2026-10-30 \(dry-run\)\n/);
    assert.match(r.stdout, /repos: 3 tracked/);
    assert.ok(existsSync(join(root, 'agent', 'reports', 'daily-handoff.json')));
});

test('CLI: bad arguments exit 2 with the same messages', () => {
    for (const [args, message] of [
        [['--bogus'], 'daily-run: unknown argument: --bogus\n'],
        [['--root'], 'daily-run: missing value for --root\n'],
        [['--date', 'x'], 'daily-run: --date must be YYYY-MM-DD\n'],
    ]) {
        const r = spawnSync(process.execPath, [join(HERE, 'daily-run.mjs'), ...args], { encoding: 'utf8' });
        assert.equal(r.status, 2);
        assert.equal(r.stderr, message);
    }
});
