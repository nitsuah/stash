export async function readLimitedBody(response, limit) {
    if (!response.body) return Buffer.alloc(0);
    const reader = response.body.getReader();
    const chunks = [];
    let total = 0;
    while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        total += value.byteLength;
        if (total > limit) {
            await reader.cancel().catch(() => {});
            throw new Error('Response exceeds ' + limit + ' byte limit');
        }
        chunks.push(Buffer.from(value));
    }
    return Buffer.concat(chunks, total);
}

export function isSameHostname(url, origin) {
    try { return new URL(url).hostname === new URL(origin).hostname; }
    catch { return false; }
}

export function isValidLastmod(value) {
    const match = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2})(?::(\d{2})(?:\.(\d+))?)?(Z|[+-]\d{2}:\d{2})?)?$/.exec(value);
    if (!match) return false;
    const [, y, mo, d, hh, mm, ss, , zone] = match;
    const year = Number(y), month = Number(mo), day = Number(d);
    if (month < 1 || month > 12) return false;
    const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
    const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    if (day < 1 || day > days[month - 1]) return false;
    if (hh !== undefined && (Number(hh) > 23 || Number(mm) > 59 || Number(ss ?? 0) > 59)) return false;
    if (zone && zone !== 'Z') {
        const zh = Number(zone.slice(1, 3)), zm = Number(zone.slice(4, 6));
        if (zh > 14 || zm > 59 || (zh === 14 && zm !== 0)) return false;
    }
    return true;
}

// Linear-time field extraction for untrusted sitemap/robots text: no overlapping quantifiers, no backtracking blow-up.
const MAX_ROBOTS_LINE = 4096;

const XML_ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };

// One pass, so "&amp;lt;" becomes "&lt;" and not "<".
const decodeXml = (text) => text.replace(/&(amp|lt|gt|quot|apos|#\d+|#x[0-9a-f]+);/gi, (match, name) => {
    if (name[0] !== '#') return XML_ENTITIES[name.toLowerCase()];
    const code = name[1].toLowerCase() === 'x' ? parseInt(name.slice(2), 16) : Number(name.slice(1));
    return code <= 0x10ffff ? String.fromCodePoint(code) : match;
});

// The text of each <url> element; the opening tag may carry attributes, and <urlset> is not one.
export const urlBlocks = (xml) => xml.split(/<url(?:\s[^>]*)?>/i).slice(1);

export function locs(xml) {
    const out = [];
    for (const m of xml.matchAll(/<loc>([^<]*)<\/loc>/gi)) {
        const value = decodeXml(m[1].trim());
        if (value) out.push(value);
    }
    return out;
}

export function lastmodOf(xml) {
    const m = /<lastmod>([^<]*)<\/lastmod>/i.exec(xml);
    const value = m ? m[1].trim() : '';
    return value || null;
}

export function sitemapsFromRobots(text) {
    const out = [];
    for (const line of text.split(/\r?\n/)) {
        if (line.length > MAX_ROBOTS_LINE) continue;
        const m = /^\s*sitemap:\s*(\S+)/i.exec(line);
        if (m) out.push(m[1]);
    }
    return out;
}

export const MAX_LOC_LENGTH = 2048;
export const MAX_RETAINED_CHARS = 4_000_000;

export function admitEntry(budget, loc, lastmod) {
    if (loc.length > MAX_LOC_LENGTH) return false;
    const cost = loc.length + (lastmod ? lastmod.length : 0);
    if (budget.used + cost > MAX_RETAINED_CHARS) return false;
    budget.used += cost;
    return true;
}
