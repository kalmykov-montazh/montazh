// 30.12.2026: досылает уведомления, если людей больше одной пачки. Зовёт novosti-sait.yml каждые 20 минут, пока отвечает «ещё».
// Сам ничего не начинает: только то, что Евгений уже отправил кнопкой в боте (/push)
import { pachka, itog, tablicy } from '../../_kg/push.js';
export async function onRequestGet({ env }) {
  if (!env.STAT_DB) return new Response('нет базы');
  try {
    await tablicy(env.STAT_DB);
    const p = await pachka(env.STAT_DB);
    if (p.gotovo && env.TG_TOKEN && env.BOT_KV) {
      const admin = await env.BOT_KV.get('admin');
      if (admin) await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: admin, text: itog(p.gotovo) }) });
    }
    return new Response(p.eshche ? 'ещё' : p.gotovo ? 'готово' : 'пусто');
  } catch (e) { return new Response('сбой: ' + (e && e.message), { status: 503 }); }
}
