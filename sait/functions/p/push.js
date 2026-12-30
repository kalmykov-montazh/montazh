// 30.12.2026: уведомления на телефон, вход для страниц сайта и sw.js. Устройство — sait/_kg/push.js
// GET — открытый ключ. POST {a:'on',e,l} подписать, {a:'off',e} отписать, {a:'t',e} — текст, который показать
import { take, adres } from '../../_kg/zashchita.js';
import { tablicy, klyuch, podpisat, otpisat, tekst } from '../../_kg/push.js';
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
export async function onRequest({ request, env }) {
  const db = env.STAT_DB; if (!db) return J({ error: 'base' }, 503);
  try {
    if (request.method === 'GET') { await tablicy(db); return J({ k: (await klyuch(db)).pub }); }
    if (request.method !== 'POST') return J({ error: 'method' }, 405);
    const raw = await request.text(); if (raw.length > 1500) return J({ error: 'size' }, 400);
    let q; try { q = JSON.parse(raw); } catch (e) { return J({ error: 'json' }, 400); }
    if (!q || typeof q.e !== 'string') return J({ error: 'e' }, 400);
    if (q.a === 't') return J(await tekst(db, q.e));
    if (!(await take('push|' + adres(request) + '|' + Math.floor(Date.now() / 36e5), 12, 3600))) return J({ error: 'limit' }, 429);
    if (q.a === 'on') { await tablicy(db); const s = await podpisat(db, q.e, q.l); return J({ ok: s === 200 }, s); }
    if (q.a === 'off') { await otpisat(db, q.e); return J({ ok: true }); }
    return J({ error: 'a' }, 400);
  } catch (e) { console.log('push: ' + (e && e.message)); return J({ error: 'sboy' }, 503); }
}
