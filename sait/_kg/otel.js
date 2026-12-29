// 29.12.2026 (решение Евгения): пост «один отель, две цены» во всех соцсетях, у каждой своя метка. Отчёт — /otel в боте.
// Клик пишет /go/otel-<код>-<дата>-1?src=<метка> → go:otel:<метка>, по дням в D1 (таблица dni)
import { denMadrid } from './schet.js';
const SETI = [[/^fb/, 'Facebook'], [/^th/, 'Threads'], [/^x(ua)?$/, 'X'], [/^bs/, 'Bluesky'], [/^li/, 'LinkedIn'], [/^yt/, 'YouTube, «Сообщество»'], [/^(ek|nov|tg)/, 'Telegram'],
  [/^ig(ua)?s\d+/, 'Instagram, сторис'], [/^ig/, 'Instagram, шапка'], [/^tt/, 'TikTok, шапка'], [/^gm/, 'Google-карточка'], [/^stranica/, 'Адрес /otel набрали сами или пришли без метки']];
export const setOtelya = m => (SETI.find(([r]) => r.test(m)) || [0, 'Другое'])[1];
export async function otelOtchet(db) {
  const r = await db.prepare("SELECT d, k, n FROM dni WHERE d>=?1 AND k>='go:otel:' AND k<'go:otel;' AND n>0").bind(denMadrid(Date.now() - 29 * 864e5)).all();
  const d7 = denMadrid(Date.now() - 6 * 864e5), m = new Map();
  for (const x of r.results) { const s = setOtelya(x.k.slice(8).replace(/[^a-z0-9]/g, '')), v = m.get(s) || [0, 0]; v[1] += x.n; if (x.d >= d7) v[0] += x.n; m.set(s, v); }
  const rows = [...m].sort((a, b) => b[1][1] - a[1][1]), s = i => rows.reduce((q, x) => q + x[1][i], 0);
  return 'Посты «один отель, две цены»: сколько раз открыли отель\n\n' + (rows.map(([k, v]) => `${k}: ${v[0]} за 7 дней, ${v[1]} за 30`).join('\n') || 'Пока пусто, считаем с 29.12.2026')
    + (rows.length ? `\n\nВсего: ${s(0)} за 7 дней, ${s(1)} за 30` : '');
}
