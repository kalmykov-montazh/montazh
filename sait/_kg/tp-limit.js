// 24.12.2026 (Евгений: «не решён — давай решать»): клики в кабинете Travelpayouts.
// Почему: count.js бережёт только НАШ счётчик. Каждый заход на /go/tp/… наш сервер заново открывал короткую ссылку tpk.ro,
// и Travelpayouts писал клик даже роботу и нашей проверке ?chk=1 (23.12 — 837 кликов Omio за день, броней 0).
// Теперь новый клик создаётся не всегда. Человек ВСЕГДА попадает к партнёру: если новый клик не нужен, ведём на последний
// полученный адрес с нашей же меткой, бронь по нему засчитывается. Память — кэш Cloudflare, лимит KV не тратим.
import { isHuman, clientIp } from './count.js';
const B = 'https://kalmykovgroup.com/__tpl/';
export const LIM = { chas: 6, sutki: 40, adres: 8 }; // новых кликов по одной ссылке в час и в сутки; разных ссылок с одного адреса за 10 минут
const get = async k => { try { const r = await caches.default.match(new Request(B + encodeURIComponent(k))); return r ? await r.text() : ''; } catch (e) { return ''; } };
const put = async (k, v, ttl) => { try { await caches.default.put(new Request(B + encodeURIComponent(k)), new Response(v, { headers: { 'Cache-Control': 'max-age=' + ttl } })); } catch (e) { /* кэша нет — работаем как раньше */ } };
const kto = r => clientIp(r) + '|' + (r.headers.get('user-agent') || '').slice(0, 80);
const okna = (link, t) => [['h|' + link + '|' + Math.floor(t / 3600e3), LIM.chas, 3600], ['d|' + link + '|' + Math.floor(t / 86400e3), LIM.sutki, 86400]];

// Адрес, который можно отдать без нового клика, или '' — тогда открыть короткую ссылку и вызвать zapomnit()
export async function bezKlika(request, link, t = Date.now()) {
  const [kogda, ...x] = (await get('last|' + link)).split(' '), last = x.join(' ');
  if (!last) return '';
  if (!isHuman(request)) return t - Number(kogda) < 86400e3 ? last : ''; // робот или наша проверка: один новый клик в сутки, чтобы умершая ссылка была видна
  const svoy = await get('my|' + link + '|' + kto(request));
  if (svoy) return svoy; // тот же человек за 30 минут
  for (const [k, max] of okna(link, t)) if ((parseInt(await get(k), 10) || 0) >= max) return last;
  const k = 'ip|' + clientIp(request) + '|' + Math.floor(t / 600e3), s = new Set((await get(k)).split(',').filter(Boolean));
  s.add(link); await put(k, [...s].join(','), 1200);
  return s.size > LIM.adres ? last : '';
}

export async function zapomnit(request, link, loc, t = Date.now()) {
  await put('last|' + link, t + ' ' + loc, 604800);
  if (!isHuman(request)) return;
  await put('my|' + link + '|' + kto(request), loc, 1800);
  for (const [k, , ttl] of okna(link, t)) await put(k, String((parseInt(await get(k), 10) || 0) + 1), ttl);
}
