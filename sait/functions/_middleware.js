import { take, adres } from '../_kg/zashchita.js';
import { kvSchet } from '../_kg/schet.js'; // 26.12.2026: счётчики кликов читаются из D1
// 11.12.2026: страховка от лимита Cloudflare KV (бесплатно 1000 записей и 100 000 чтений в сутки).
// Если лимит кончился или хранилище сбоит, бот, ссылки /go/ и заявки партнёрам продолжают работать:
// ошибка записи глотается, ошибка чтения даёт «пусто». Раньше любая ошибка KV ломала переход.
function safeKV(kv) {
  if (!kv || kv.__safe) return kv;
  const warn = (op, e) => console.log('KV ' + op + ' ошибка: ' + (e && e.message));
  return {
    __safe: true,
    strict: kv, // 23.12.2026: настоящее хранилище с ошибками — для публикаций (sait/_kg/strogo.js)
    get: (...a) => kv.get(...a).catch(e => { warn('get', e); return null; }),
    getWithMetadata: (...a) => kv.getWithMetadata(...a).catch(e => { warn('getmeta', e); return { value: null, metadata: null }; }),
    put: (...a) => kv.put(...a).catch(e => warn('put', e)),
    delete: (...a) => kv.delete(...a).catch(e => warn('delete', e)),
    list: (...a) => kv.list(...a).catch(e => { warn('list', e); return { keys: [], list_complete: true }; }),
  };
}

// 22.12.2026 (да Евгения, «все максимальные защиты»): ограничители. Память — кэш Cloudflare, лимит KV не тратят.
// 1) Служебные адреса (их каждые 20 минут зовут роботы GitHub) нельзя дёргать подряд: повтор раньше срока сразу получает «рано».
// 2) Формы заявок: с одного адреса не больше 6 в час, со всех вместе не больше 60 в час.
const PAUZA = { '/tg/news-sync': 20, '/tg/econ-sync': 20, '/tg/drip': 20, '/tg/bilet-cena': 20, '/tg/push-sync': 2, '/tg/setup': 600 };
const ZAYAVKA = /^\/p\/[a-z-]+-zayavka\/?$/;
const HOUR = 3600;
async function signal(env, text) {
  try {
    const admin = await env.BOT_KV.get('admin');
    if (admin) await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: admin, text }) });
  } catch (e) { /* сигнал не главное */ }
}
export async function stopLimit(request, env) {
  const p = new URL(request.url).pathname.replace(/\/$/, '');
  if (PAUZA[p]) {
    const s = PAUZA[p], w = Math.floor(Date.now() / 1000 / s);
    if (!(await take('srv|' + p + '|' + w, 1, s))) return new Response('рано', { status: 429, headers: { 'Retry-After': String(s), 'Cache-Control': 'no-store' } });
  } else if (request.method === 'POST' && ZAYAVKA.test(p)) {
    const ip = adres(request);
    const h = Math.floor(Date.now() / 1000 / HOUR);
    const svoi = await take('z|' + ip + '|' + h, 6, HOUR), vse = svoi && await take('zall|' + h, 60, HOUR);
    // 28.12.2026: общий предел выбран — Евгению один сигнал в час, иначе настоящие заявки терялись бы молча
    if (svoi && !vse && await take('zsig|' + h, 1, HOUR)) await signal(env, '🔴 ФОРМЫ САЙТА ЗАВАЛИВАЮТ ЗАЯВКАМИ\nЗа час больше 60 заявок, новые до конца часа не принимаются. Напишите Claude: «проверь атаку на формы»');
    if (!svoi || !vse)
      return new Response(JSON.stringify({ error: 'limit' }), { status: 429, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
  }
  return null;
}

export async function onRequest(context) {
  const stop = await stopLimit(context.request, context.env);
  if (stop) return stop;
  try { if (context.env && context.env.BOT_KV && !context.env.BOT_KV.__safe) context.env.BOT_KV = kvSchet(safeKV(context.env.BOT_KV), context.env.STAT_DB); } catch (e) { /* env только для чтения — работаем как раньше */ }
  return context.next();
}
