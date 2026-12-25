import { otchet } from '../../_kg/schet.js';
// РАЗОВО 26.12.2026: копия старых счётчиков из KV в D1 (колонка base) и сверка. Удалить в тот же день.
// Повторный запуск безопасен: base просто записывается заново, новые клики (n, s) не трогает. В KV ничего не меняет и не удаляет.
export async function onRequestGet({ env }) {
  const kv = env.BOT_KV && (env.BOT_KV.strict || env.BOT_KV), db = env.STAT_DB, out = {};
  if (!kv || !db) return new Response('нет привязки: KV ' + !!kv + ', D1 ' + !!db, { status: 503 });
  try {
    for (const prefix of ['go:', 'dl:', 'vis:', 'clk:']) {
      const names = []; let cursor;
      do { const l = await kv.list({ prefix, cursor }); names.push(...l.keys.map(k => k.name)); cursor = l.list_complete ? null : l.cursor; } while (cursor);
      const rows = [];
      for (let i = 0; i < names.length; i += 100) { const m = await kv.get(names.slice(i, i + 100)); for (const [k, v] of m) rows.push([k, v]); }
      const plohie = rows.filter(x => !/^\d+$/.test(x[1] || '')).map(x => x[0]);
      const good = rows.filter(x => /^\d+$/.test(x[1] || '')).map(([k, v]) => ({ k, v: Number(v) }));
      if (good.length) await db.prepare("INSERT INTO kliki(k,base,n,s) SELECT json_extract(value,'$.k'), json_extract(value,'$.v'), 0, 0 FROM json_each(?1) WHERE true ON CONFLICT(k) DO UPDATE SET base=excluded.base").bind(JSON.stringify(good)).run();
      const est = new Map((await db.prepare('SELECT k, base FROM kliki WHERE k>=?1 AND k<?2').bind(prefix, prefix.slice(0, -1) + ';').all()).results.map(x => [x.k, x.base]));
      out[prefix] = { kv: names.length, kvSumma: good.reduce((s, x) => s + x.v, 0), d1: good.filter(x => est.has(x.k)).length, d1Summa: [...est.values()].reduce((s, x) => s + x, 0), neSoshlos: good.filter(x => est.get(x.k) !== x.v).map(x => x.k), neChislo: plohie };
    }
    // отчёты через ту же обёртку, что и бот
    const g = await env.BOT_KV.list({ prefix: 'go:' }), v = await env.BOT_KV.list({ prefix: 'vis:' }); let sv = 0; for (const k of v.keys) sv += Number(await env.BOT_KV.get(k.name));
    out.bot = { go: g.keys.length, vis: v.keys.length, visSumma: sv, chek: await env.BOT_KV.get('dl:chek'), goAvto: await env.BOT_KV.get('go:avto'), admin: !!(await env.BOT_KV.get('admin')), kliki: (await otchet(db)).split('\n') };
  } catch (e) { return new Response('ошибка: ' + e.message + ' ' + JSON.stringify(out), { status: 500 }); }
  return new Response(JSON.stringify(out, null, 1), { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
}
