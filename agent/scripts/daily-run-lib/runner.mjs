// Running external commands.
import { spawnSync } from 'node:child_process';

export function defaultRun(cmd, args, opts = {}) {
    const r = spawnSync(cmd, args, { cwd: opts.cwd, encoding: 'utf8', windowsHide: true, maxBuffer: 64 * 1024 * 1024, timeout: opts.timeout || 10 * 60_000, env: opts.env });
    return { code: r.status ?? (r.error ? 127 : 1), stdout: r.stdout || '', stderr: r.stderr || (r.error?.message ?? '') };
}

export const PY = process.platform === 'win32' ? 'python' : 'python3';

export const readJson = (r, what) => {
    if (r.code !== 0) throw new Error(`${what} failed: ${r.stderr.trim().slice(0, 200)}`);
    try { return JSON.parse(r.stdout || 'null'); } catch { throw new Error(`${what} returned invalid JSON`); }
};
