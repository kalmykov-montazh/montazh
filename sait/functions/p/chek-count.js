// /p/chek-count — сколько человек уже забрали чек-лист (бот + скачали с сайта), для строчки на главной (03.12.2026).
// Считаем раз в 6 часов и держим в BOT_KV, чтобы не перебирать всех людей на каждый заход
export async function onRequestGet({ env }) {
  const h = { 'content-type': 'application/json', 'cache-control': 'public, max-age=3600', 'access-control-allow-origin': '*' };
  if (!env.BOT_KV) return new Response('{"n":0}', { headers: h });
  let n = await env.BOT_KV.get('cache:chekcount');
  if (n === null) {
    let c = 0, cursor;
    do {
      const l = await env.BOT_KV.list({ prefix: 'u:', cursor });
      for (const k of l.keys) { const u = await env.BOT_KV.get(k.name, 'json'); if (u && (u.guides || []).some(g => g === 'chek' || g === 'chekua')) c++; }
      cursor = l.list_complete ? null : l.cursor;
    } while (cursor);
    c += Number(await env.BOT_KV.get('dl:chek') || 0) + Number(await env.BOT_KV.get('dl:chekua') || 0);
    n = String(c);
    await env.BOT_KV.put('cache:chekcount', n, { expirationTtl: 6 * 3600 });
  }
  return new Response(JSON.stringify({ n: Number(n) }), { headers: h });
}
