// Calendar helpers for daily-run.

export const pad = (n) => String(n).padStart(2, '0');
/** Local calendar date (the machine runs in America/New_York); never UTC. */
export const localDate = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
export const localTime = (d) => `${pad(d.getHours())}:${pad(d.getMinutes())}`;

/** ISO week label `YYYY-Www` (ISO year, Monday start) for a YYYY-MM-DD date. */
export function isoWeek(dateStr) {
    const [y, m, d] = dateStr.split('-').map(Number);
    const t = new Date(Date.UTC(y, m - 1, d));
    const dow = t.getUTCDay() || 7;
    t.setUTCDate(t.getUTCDate() + 4 - dow);
    const yearStart = Date.UTC(t.getUTCFullYear(), 0, 1);
    return `${t.getUTCFullYear()}-W${pad(Math.ceil(((t - yearStart) / 86400000 + 1) / 7))}`;
}
export function addDays(dateStr, n) {
    const [y, m, d] = dateStr.split('-').map(Number);
    const t = new Date(Date.UTC(y, m - 1, d + n));
    return `${t.getUTCFullYear()}-${pad(t.getUTCMonth() + 1)}-${pad(t.getUTCDate())}`;
}
/** 0=Sunday .. 6=Saturday for a YYYY-MM-DD date. */
export const weekday = (dateStr) => new Date(`${dateStr}T12:00:00Z`).getUTCDay();
