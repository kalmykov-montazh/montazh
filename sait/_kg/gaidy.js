// 29.12.2026 (да Евгения): 3 гайда на главной меняются раз в неделю, отчёт — /gaidy в боте.
// Показы и нажатия пишет /p/clk (gv-, gl-g-, gl-ge-), открытие в боте с главной — otkryt() ниже, продажи берём из sale:.
import { schetPlus } from './schet.js';
export const S_DATY = '2026-12-29';
export async function otkryt(env, k, metka) { // человек пришёл в бот по кнопке гайда с главной
  if (!env.STAT_DB || !/^site(ua)?$/.test(metka || '')) return;
  try { await schetPlus(env.STAT_DB, [`clk:gb-${k}:${new Date().toISOString().slice(0, 10)}`]); } catch (e) { console.log('гайд, счёт: ' + (e && e.message)); }
}
export async function gaidyOtchet(env, PAID) {
  const m = {}, add = (k, f, v) => { (m[k] = m[k] || { gv: 0, g: 0, ge: 0, gb: 0, s: 0 })[f] += v; };
  const l = await env.BOT_KV.list({ prefix: 'clk:' });
  for (const x of l.keys) { const r = x.name.match(/^clk:(gv|gb|gl-g|gl-ge)-([a-z0-9]+):/); if (r) add(r[2], r[1].replace('gl-', ''), Number(await env.BOT_KV.get(x.name) || 0)); }
  const sl = await env.BOT_KV.list({ prefix: 'sale:' });
  for (const x of sl.keys) { const s = await env.BOT_KV.get(x.name, 'json'); if (s && String(s.at) >= S_DATY) add(s.key === 'ccsees' ? 'ccse' : s.key, 's', 1); }
  const rows = Object.entries(m).sort(([, a], [, b]) => b.s - a.s || b.g / (b.gv || 1e9) - a.g / (a.gv || 1e9)).map(([k, v]) =>
    `${(PAID[k] || PAID[k + 'es'] || { title: k }).title}\nпоказали ${v.gv}, нажали ${v.g}${v.gv ? ` (${Math.round(v.g / v.gv * 100)}%)` : ''}, в списке «ещё» ${v.ge}, открыли в боте ${v.gb}, купили всего ${v.s}`);
  return 'Гайды на главной по кругу, с 29.12.2026. Продажи считаем все, не только с сайта\n\n' + (rows.join('\n\n') || 'Пока пусто');
}
