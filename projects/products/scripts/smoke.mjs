// Starts an Actor's src/main.js against a local site and requires a clean exit and at least one dataset row.
// Catches what unit tests miss: missing modules, bad imports and crashes on the main path.
// Usage (after `npm ci` in the Actor folder): node smoke.mjs <actor-dir>
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readdirSync, writeFileSync } from 'node:fs';
import http from 'node:http';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const actorDir = resolve(process.argv[2] ?? '.');

const site = {
    '/': ['text/html', '<!doctype html><html lang="en"><head><title>Smoke test home page</title><script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"Smoke"}</script></head><body><h1>Home</h1><a href="/about">About</a></body></html>'],
    '/about': ['text/html', '<!doctype html><html lang="en"><head><title>Smoke test about page</title></head><body><h1>About</h1><a href="/">Home</a></body></html>'],
    '/robots.txt': ['text/plain', 'User-agent: *\nDisallow:\n'],
    '/sitemap.xml': ['application/xml', '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{origin}/</loc></url><url><loc>{origin}/about</loc></url></urlset>'],
};
let origin;
const server = http.createServer((req, res) => {
    const [type, body] = site[req.url] ?? ['text/plain', 'not found'];
    res.writeHead(site[req.url] ? 200 : 404, { 'content-type': type });
    res.end(body.replaceAll('{origin}', origin));
});
await new Promise((done) => server.listen(0, '127.0.0.1', done));
origin = `http://127.0.0.1:${server.address().port}`;

const storage = mkdtempSync(join(tmpdir(), 'smoke-'));
mkdirSync(join(storage, 'key_value_stores', 'default'), { recursive: true });
writeFileSync(join(storage, 'key_value_stores', 'default', 'INPUT.json'), JSON.stringify({ startUrls: [{ url: `${origin}/` }] }));

const child = spawn(process.execPath, ['src/main.js'], {
    cwd: actorDir,
    stdio: 'inherit',
    env: { ...process.env, APIFY_LOCAL_STORAGE_DIR: storage, CRAWLEE_STORAGE_DIR: storage },
});
const timer = setTimeout(() => child.kill('SIGKILL'), 120_000);
const code = await new Promise((done) => child.on('close', done));
clearTimeout(timer);
server.close();

let rows = 0;
try {
    rows = readdirSync(join(storage, 'datasets', 'default')).filter((f) => /^\d+\.json$/.test(f)).length;
} catch {
    // No dataset folder means nothing was written.
}
if (code !== 0 || rows === 0) {
    console.error(`smoke: FAILED (exit ${code}, ${rows} dataset rows)`);
    process.exit(1);
}
console.log(`smoke: ok (${rows} dataset rows)`);
