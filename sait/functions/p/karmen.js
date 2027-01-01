// 02.01.2027: начало разговора с Кармен. Страница присылает {k,p,t,u,g,sdp}, сервер добавляет ключ и отдаёт ответ OpenAI.
// Ключ на страницу не попадает. Персонажа и правила задаёт сервер, со страницы их не поменять.
import { take } from '../../_kg/zashchita.js';
import { sessiya, kodKarmen, V_DEN } from '../../_kg/karmen.js';
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
export async function onRequest({ request, env }) {
  if (request.method !== 'POST') return J({ error: 'method' }, 405);
  const raw = await request.text(); if (raw.length > 30000) return J({ error: 'size' }, 400);
  let q; try { q = JSON.parse(raw); } catch (e) { return J({ error: 'json' }, 400); }
  if (!q || typeof q !== 'object') return J({ error: 'json' }, 400);
  const den = Math.floor(Date.now() / 864e5), kod = await kodKarmen(env);
  if (!kod || q.k !== kod) return J({ error: 'kod' }, 403);
  if (q.a === 'kod') return J({ ok: true, klyuch: !!env.OPENAI_KEY });
  if (!env.OPENAI_KEY) return J({ error: 'klyuch' }, 503);
  if (typeof q.sdp !== 'string' || !q.sdp.startsWith('v=0')) return J({ error: 'sdp' }, 400);
  if (!sessiya(q)) return J({ error: 'vybor' }, 400);
  if (!(await take('karm|' + den, V_DEN, 86400))) return J({ error: 'limit' }, 429);
  try {
    let r;
    for (const tekst of [true, false]) { // настройку текста слов ученика не приняли — разговариваем без него
      const f = new FormData(); f.set('sdp', q.sdp); f.set('session', JSON.stringify(sessiya(q, tekst)));
      r = await fetch('https://api.openai.com/v1/realtime/calls', { method: 'POST', headers: { Authorization: 'Bearer ' + env.OPENAI_KEY }, body: f });
      if (r.status !== 400) break;
    }
    const t = await r.text();
    if (!r.ok) { let c = ''; try { const e = JSON.parse(t).error || {}; c = String(e.code || e.type || ''); } catch (e) { /* не JSON */ } console.log('karmen: ' + r.status + ' ' + c); return J({ error: 'openai', kod: r.status, prichina: c.slice(0, 60) }, 502); }
    return J({ sdp: t });
  } catch (e) { console.log('karmen: ' + (e && e.message)); return J({ error: 'sboy' }, 503); }
}
