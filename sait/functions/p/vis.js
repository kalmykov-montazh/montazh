// 21.12.2026 (Евгений: «сколько приходит на сайт из каждой соцсети»): свой счётчик заходов по сетям.
// Страница сама шлёт /p/vis?n=<сеть> один раз за визит (sessionStorage), сеть берётся из ?src=, короткой ссылки (/ig, /fb…) или referrer.
// Пишем через bump() vis:<сеть>:<дата> (хранится 120 дней). Смотреть — /sait в боте @kalmykov_spain_bot (7 и 30 дней).
// 29.12.2026: у каждой группы Facebook своя метка (?src=fbg-<код>), её заходы ещё и отдельно: vis:fbg/<код>:<дата>. В общую сумму не входят.
// 30.12.2026: заход из нашего ответа под комментарием (?src=fbk, ytk, thk) — ещё и vis:<сеть>/k:<дата>, в общую сумму тоже не входит.
import { bump } from '../../_kg/count.js'; // только живые люди, без роботов и наших проверок
const NETS = ['fb', 'fbg', 'ig', 'tt', 'yt', 'th', 'tg', 'wa', 'bot', 'x', 'bs', 'li', 'pin', 'dm', 'gm', 'kat', 'pdf', 'mail', 'etsy', 'app', 'push', 'google', 'bing', 'ai', 'partner', 'other', 'direct'];
export async function onRequest({ request, env, waitUntil }) {
  const q = new URL(request.url).searchParams, n = q.get('n') || '', g = q.get('g') || '';
  if (env.BOT_KV && NETS.includes(n)) {
    const d = new Date().toISOString().slice(0, 10);
    waitUntil(bump(env, request, [`vis:${n}:${d}`, ...(n === 'fbg' && /^[a-z0-9]{2,20}$/.test(g) ? [`vis:fbg/${g}:${d}`] : []), ...(q.get('k') === '1' && ['fb', 'yt', 'th'].includes(n) ? [`vis:${n}/k:${d}`] : []), ...(n === 'other' && /^[a-z0-9_-]{1,20}$/.test(q.get('m') || '') ? [`vis:other/${q.get('m')}:${d}`] : [])], 120 * 864e2));
  }
  return new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } });
}
