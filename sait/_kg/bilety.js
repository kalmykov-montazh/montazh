// Живая цена авиабилета под постами каналов, раз в день (20.12.2026, «да» Евгения).
// Цены — Aviasales Data API (Travelpayouts), ключ в Cloudflare: секрет TP_TOKEN. Это самые дешёвые билеты, которые люди находили за последние 48 часов,
// поэтому пишем «от N €» и дату вылета. Нет ключа, ответа или нормальной цены — реклама остаётся обычной.
// Проверка: https://kalmykovgroup.com/tg/bilet-cena
import { ROTA } from './ads.js';
const G = { VLC: 'Валенсия', ALC: 'Аликанте', BCN: 'Барселона', MAD: 'Мадрид', AGP: 'Малага',
  ROM: 'Рим', WAW: 'Варшава', MIL: 'Милан', PAR: 'Париж', KRK: 'Краков', BER: 'Берлин', LIS: 'Лиссабон', PRG: 'Прага', VIE: 'Вена', BUD: 'Будапешт', LON: 'Лондон' };
// Откуда и куда по очереди: каждый день следующее направление
const R = ['VLC-ROM', 'ALC-WAW', 'BCN-PAR', 'VLC-MIL', 'MAD-LIS', 'AGP-BER', 'VLC-WAW', 'ALC-KRK', 'BCN-ROM', 'VLC-PAR', 'MAD-PRG', 'ALC-BER',
  'BCN-BUD', 'VLC-VIE', 'AGP-WAW', 'MAD-ROM', 'VLC-KRK', 'BCN-PRG', 'ALC-LON', 'VLC-BER', 'MAD-MIL', 'BCN-VIE', 'AGP-ROM', 'ALC-BUD'];
const M = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'];
// Поездки и VPN: только их место в круге раз в день отдаём билету, доли юристов и школ не трогаем
const TRAVEL = new Set(['bilety', 'avto', 'oteli', 'simbye', 'vpn', 'transfer', 'bagazh', 'kompensaciya', 'paromy', 'trainline', 'airalo', 'saily', 'amigo', 'surfshark',
  'qeeq', 'autoeurope', 'economybookings', 'getrentacar', 'welcome', 'fit2trip', 'axa', 'iati', 'muzei', 'tui', 'tiqets', 'ekskursii', 'sputnik', 'ferryhopper', 'audiogid']);
const es = now => new Date(now + 3600e3).toISOString().slice(0, 10);

// Лучший билет из ответа: вылет через 7–75 дней, цена 8–200 €
export function choose(rows, now) {
  return (Array.isArray(rows) ? rows : [])
    .map(x => ({ p: Math.ceil(Number(x.price)), d: String(x.departure_at || '').slice(0, 10) }))
    .filter(x => x.p >= 8 && x.p <= 200 && /^\d{4}-\d\d-\d\d$/.test(x.d) && Date.parse(x.d) > now + 7 * 864e5 && Date.parse(x.d) < now + 75 * 864e5)
    .sort((a, b) => a.p - b.p)[0] || null;
}
export async function ticket(env, now = Date.now()) {
  if (!env.TP_TOKEN) return { err: 'нет ключа TP_TOKEN' };
  const day = es(now), key = 'bcena:' + day;
  const old = await env.BOT_KV.get(key);
  if (old) return JSON.parse(old);
  const months = [...new Set([8, 38, 68].map(n => new Date(now + n * 864e5).toISOString().slice(0, 7)))];
  const start = Math.floor(now / 864e5); let err = 'нет цены';
  for (let i = 0; i < 3; i++) {
    const [a, b] = R[(start + i) % R.length].split('-');
    const rows = [];
    for (const m of months) {
      try {
        const r = await fetch(`https://api.travelpayouts.com/aviasales/v3/prices_for_dates?origin=${a}&destination=${b}&departure_at=${m}&one_way=true&direct=true&sorting=price&unique=false&currency=eur&limit=30&page=1`,
          { headers: { 'X-Access-Token': env.TP_TOKEN.trim() }, signal: AbortSignal.timeout(6000) });
        if (!r.ok) { err = 'ответ ' + r.status; if (r.status === 401 || r.status === 403) return { err: 'ключ не принят, ' + r.status }; continue; }
        const j = await r.json();
        // валюту сверяем: не евро — не берём
        if (String(j.currency || '').toLowerCase() === 'eur') rows.push(...(j.data || [])); else err = 'валюта не евро';
      } catch (e) { err = 'не ответил'; }
    }
    const x = choose(rows, now);
    if (!x) continue;
    const [, mm, dd] = x.d.split('-');
    const res = { day, t: `✈️ ${G[a]} — ${G[b]} от ${x.p} €, ${+dd} ${M[+mm - 1]}`, r: `${a}${dd}${mm}${b}1`, d: x.d };
    await env.BOT_KV.put(key, JSON.stringify(res), { expirationTtl: 2 * 86400 });
    return res;
  }
  return { err };
}
// Если реклама взята из круга, она про поездки и сегодня цены в этом канале ещё не было — ставим билет с ценой. ch — 'nov' | 'ek', was — прежняя позиция круга
export async function livePrice(env, ad, was, ch) {
  try {
    const fromRota = ad && Number(ad[2]) !== (parseInt(was, 10) || 0) % ROTA.length;
    if (!fromRota || !TRAVEL.has(ad[0]) || await env.BOT_KV.get(`bcena:${ch}:${es(Date.now())}`)) return ad;
    const x = await ticket(env);
    if (!x.t) return ad;
    const last = ['bilety', ...String(ad[3]).split(',').filter(k => k && k !== 'bilety' && k !== ad[0])].slice(0, 6).join(',');
    return ['bilety', x.t, ad[2], last, x];
  } catch (e) { return ad; }
}
export async function priceShown(env, ad, ch) {
  if (ad && ad[4]) await env.BOT_KV.put(`bcena:${ch}:${es(Date.now())}`, '1', { expirationTtl: 2 * 86400 });
}
