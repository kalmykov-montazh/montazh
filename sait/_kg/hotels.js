// 16.12.2026 (решение Евгения): автоматическая подборка отелей в боте.
// Человек выбирает кнопками город, даты, сколько человек и бюджет, бот сам ищет в базе Nuitee (LiteAPI)
// и сразу присылает 3 варианта в его бюджете со ссылками на hotels.kalmykovgroup.com (бронь идёт с нашей наценкой).
// ИИ не используется: цены и отели отдаёт сама база. Свой город — через поиск мест LiteAPI (0,01 $ за запрос, кэш 30 дней).
// Ключ: переменная LITEAPI_KEY в Cloudflare Pages (вносит Евгений). Нет ключа — бот даёт ссылку на поиск.
// Защита: 3 подборки в день на человека, не чаще 1 в минуту, общий потолок 200 в день, одинаковый поиск — из кэша на час.

export const HOTELS_BASE = 'https://hotels.kalmykovgroup.com';
const API = 'https://api.liteapi.travel/v3.0';
const PER_USER_DAY = 3, PER_ADMIN_DAY = 30, GLOBAL_DAY = 200, MIN_GAP_MS = 60e3;

// Google Place ID — те же, что в sait/kg-hotels.js
export const CITIES = {
  v: { pid: 'ChIJb7Dv8ExPYA0ROR1_HwFRo7Q', name: 'Valencia', ru: 'Валенсия' },
  m: { pid: 'ChIJgTwKgJcpQg0RaSKMYcHeNsQ', name: 'Madrid', ru: 'Мадрид' },
  b: { pid: 'ChIJ5TCOcRaYpBIRCmZHTz37sEQ', name: 'Barcelona', ru: 'Барселона' },
  g: { pid: 'ChIJLSHbT8RZcg0RzzLKyZLcJWA', name: 'Málaga', ru: 'Малага' },
  a: { pid: 'ChIJS6udO9o1Yg0R44ELrHKofR0', name: 'Alicante', ru: 'Аликанте' },
  s: { pid: 'ChIJkWK-FBFsEg0RSFb-HGIY8DQ', name: 'Sevilla', ru: 'Севилья' },
  n: { pid: 'ChIJw3UlptwEYg0RtW7yDwypnyE', name: 'Benidorm', ru: 'Бенидорм' },
  t: { pid: 'ChIJefwPcjiqYw0Rxp0i8ge5INI', name: 'Torrevieja', ru: 'Торревьеха' },
};
const PAX = { 1: { a: 1, k: [], t: '1 взрослый' }, 2: { a: 2, k: [], t: '2 взрослых' }, 21: { a: 2, k: [8], t: '2 взрослых и ребёнок' }, 3: { a: 3, k: [], t: '3 взрослых' }, 4: { a: 4, k: [], t: '4 взрослых' } };
const BUDGET = { 1: { lo: 0, hi: 70, t: 'до 70 € за ночь' }, 2: { lo: 70, hi: 150, t: '70–150 € за ночь' }, 3: { lo: 150, hi: 1e9, t: 'от 150 € за ночь' }, 0: { lo: 0, hi: 1e9, t: 'любой бюджет' } };

const iso = d => d.toISOString().slice(0, 10);
const addDays = (s, n) => { const d = new Date(s + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return iso(d); };
const nights = (d1, d2) => Math.round((new Date(d2 + 'T12:00:00Z') - new Date(d1 + 'T12:00:00Z')) / 864e5);
const fmt = s => { const [y, m, d] = s.split('-'); return `${+d}.${m}`; };

// 18.12.2026 (Евгений: «Фальяс продаём уже сейчас, максимально рекламируем»): готовые даты праздника, после 19.03.2027 кнопки сами пропадут
const FALLAS = { f5: ['2027-03-15', '2027-03-20'], f2: ['2027-03-18', '2027-03-20'] };
const fallasOn = () => iso(new Date()) < '2027-03-18';
export function askFallas() {
  if (!fallasOn()) return null;
  return { text: '🔥 Фальяс 2027 в Валенсии. Главные дни праздника с 15 по 19 марта. Подберу 3 отеля по реальным ценам.\n\nКакие ночи нужны?', reply_markup: { inline_keyboard: [
    [{ text: 'Вся неделя, 15–20 марта', callback_data: 'hh:v:f5' }],
    [{ text: 'Ночь огня и сожжение, 18–20 марта', callback_data: 'hh:v:f2' }],
    [{ text: '✍️ Свои даты', callback_data: 'hh:v:x' }]] } };
}

function dateCode(c) {
  if (FALLAS[c]) return FALLAS[c];
  if (c === 'l7' || c === 'l14') { const d = addDays(iso(new Date()), 30); return [d, addDays(d, c === 'l7' ? 7 : 14)]; } // длинные брони
  const now = new Date(); const today = iso(now); const wd = now.getUTCDay(); // 5 = пятница
  let fri = addDays(today, (5 - wd + 7) % 7); if (wd === 6) fri = addDays(today, 6); if (wd === 0) fri = addDays(today, 5);
  if (c === 'w0') return [fri, addDays(fri, 2)];
  if (c === 'w1') return [addDays(fri, 7), addDays(fri, 9)];
  if (c === 'w2') return [addDays(fri, 14), addDays(fri, 16)];
  if (c === 'm1') { const d = addDays(today, 30); return [d, addDays(d, 1)]; } // 1 ночь: решение Евгения 29.12.2026, людям проще считать
  return null;
}

// Свои даты словами: «16-18 февраля», «16.02-18.02», «16 февраля - 18 февраля», «16.02.2027-20.02.2027», «16 февраля» (тогда 1 ночь)
const MONTHS = [['янв', 'січ', 'jan', 'ene'], ['фев', 'лют', 'feb'], ['мар', 'бер', 'mar'], ['апр', 'кві', 'apr', 'abr'], ['ма', 'тра', 'may'], ['июн', 'чер', 'jun'], ['июл', 'лип', 'jul'], ['авг', 'сер', 'aug', 'ago'], ['сен', 'вер', 'sep'], ['окт', 'жов', 'oct'], ['ноя', 'лис', 'nov'], ['дек', 'гру', 'dec', 'dic']];
function monthOf(w) { w = w.toLowerCase(); for (let i = 0; i < 12; i++) if (MONTHS[i].some(p => w.startsWith(p))) return i + 1; return 0; }
export function parseDates(text) {
  const t = String(text || '').toLowerCase().replace(/[–—]/g, '-').replace(/\s+/g, ' ');
  const today = iso(new Date());
  const mk = (d, m, y) => { if (!d || !m || d > 31 || m > 12) return null; let yy = y ? (y < 100 ? 2000 + y : y) : +today.slice(0, 4); let s = `${yy}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`; if (!y && s < today) s = `${yy + 1}${s.slice(4)}`; return isNaN(new Date(s)) ? null : s; };
  let d1, d2, m;
  if ((m = t.match(/(\d{1,2})[./](\d{1,2})(?:[./](\d{2,4}))?\s*(?:-|по|до)\s*(\d{1,2})[./](\d{1,2})(?:[./](\d{2,4}))?/))) { d1 = mk(+m[1], +m[2], m[3] && +m[3]); d2 = mk(+m[4], +m[5], m[6] && +m[6]); }
  else if ((m = t.match(/(\d{1,2})\s*(?:-|по|до)\s*(\d{1,2})\s+([a-zа-яіїєё]+)/))) { const mo = monthOf(m[3]); d1 = mk(+m[1], mo); d2 = mk(+m[2], mo); }
  else if ((m = t.match(/(\d{1,2})\s+([a-zа-яіїєё]+)\s*(?:-|по|до)\s*(\d{1,2})\s+([a-zа-яіїєё]+)/))) { d1 = mk(+m[1], monthOf(m[2])); d2 = mk(+m[3], monthOf(m[4])); }
  else if ((m = t.match(/(\d{1,2})[./](\d{1,2})(?:[./](\d{2,4}))?/))) { d1 = mk(+m[1], +m[2], m[3] && +m[3]); d2 = d1 && addDays(d1, 1); }
  else if ((m = t.match(/(\d{1,2})\s+([a-zа-яіїєё]+)/))) { d1 = mk(+m[1], monthOf(m[2])); d2 = d1 && addDays(d1, 1); }
  if (!d1 || !d2) return null;
  if (d2 <= d1) { const y = +d2.slice(0, 4) + 1; d2 = `${y}${d2.slice(4)}`; }
  const n = nights(d1, d2);
  if (d1 < today || n < 1 || n > 30 || nights(today, d1) > 365) return null;
  return [d1, d2];
}

const occB64 = p => btoa(JSON.stringify([{ adults: p.a, children: p.k }]));
function searchUrl(city, d1, d2, p) {
  const q = new URLSearchParams({ placeId: city.pid, name: city.name, checkin: d1, checkout: d2, rooms: '1', adults: String(p.a), occupancies: occB64(p), language: 'ru', currency: 'EUR' });
  return `${HOTELS_BASE}/hotels?${q}`;
}
function hotelUrl(id, city, d1, d2, p) {
  const q = new URLSearchParams({ checkin: d1, checkout: d2, rooms: '1', adults: String(p.a), occupancies: occB64(p), placeId: city.pid, name: city.name, language: 'ru', currency: 'EUR' });
  return `${HOTELS_BASE}/hotels/${encodeURIComponent(id)}?${q}`;
}

// ===== Шаги разговора =====
const btn = (text, data) => ({ text, callback_data: data });
export function askCity() {
  const k = Object.keys(CITIES), rows = fallasOn() ? [[btn('🔥 Фальяс в Валенсии, 15–20 марта', 'hh:v:f5')]] : [];
  for (let i = 0; i < k.length; i += 2) rows.push(k.slice(i, i + 2).map(c => btn(CITIES[c].ru, 'hh:' + c)));
  rows.push([btn('✍️ Другой город', 'hh:x')]);
  return { text: '🏨 Подберу вам 3 отеля по реальным ценам на ваши даты.\n\nКуда едете?', reply_markup: { inline_keyboard: rows } };
}
function askDates(c, cityName) {
  const w0 = dateCode('w0'), w1 = dateCode('w1');
  return { text: `${cityName}. Когда?`, reply_markup: { inline_keyboard: [
    [btn(`Эти выходные (${fmt(w0[0])}–${fmt(w0[1])})`, `hh:${c}:w0`)],
    [btn(`Следующие выходные (${fmt(w1[0])}–${fmt(w1[1])})`, `hh:${c}:w1`)],
    [btn('Через 2 недели, выходные', `hh:${c}:w2`), btn('Через месяц, 1 ночь', `hh:${c}:m1`)],
    [btn('Через месяц, неделя', `hh:${c}:l7`), btn('Через месяц, 2 недели', `hh:${c}:l14`)],
    [btn('✍️ Свои даты', `hh:${c}:x`)]] } };
}
function askPax(c, d) {
  return { text: 'Сколько вас?', reply_markup: { inline_keyboard: [
    [btn('1', `hh:${c}:${d}:1`), btn('2', `hh:${c}:${d}:2`), btn('2 + ребёнок', `hh:${c}:${d}:21`)],
    [btn('3', `hh:${c}:${d}:3`), btn('4', `hh:${c}:${d}:4`)]] } };
}
function askBudget(c, d, p) {
  return { text: 'Какой бюджет за ночь за номер?', reply_markup: { inline_keyboard: [
    [btn('до 70 €', `hh:${c}:${d}:${p}:1`), btn('70–150 €', `hh:${c}:${d}:${p}:2`)],
    [btn('от 150 €', `hh:${c}:${d}:${p}:3`), btn('Не важно', `hh:${c}:${d}:${p}:0`)]] } };
}

// ===== Запросы к LiteAPI =====
async function api(env, path, opt = {}) {
  const r = await fetch(API + path, Object.assign({ headers: { 'X-API-Key': env.LITEAPI_KEY, 'accept': 'application/json', 'content-type': 'application/json' }, signal: AbortSignal.timeout(20000) }, opt));
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(`LiteAPI ${r.status}: ${JSON.stringify(j).slice(0, 200)}`);
  return j;
}
async function findPlace(env, text) {
  const key = 'pl:' + text.toLowerCase().trim().slice(0, 60);
  const c = await env.BOT_KV.get(key, 'json'); if (c) return c;
  const j = await api(env, `/data/places?textQuery=${encodeURIComponent(text)}&language=ru`);
  const p = (j.data || [])[0]; if (!p || !p.placeId) return null;
  const city = { pid: p.placeId, name: p.displayName || p.textForSearch || text, ru: p.displayName || text };
  await env.BOT_KV.put(key, JSON.stringify(city), { expirationTtl: 30 * 86400 });
  return city;
}
function priceOf(rt) {
  const v = (rt.offerRetailRate && rt.offerRetailRate.amount) ?? (rt.rates && rt.rates[0] && rt.rates[0].retailRate && rt.rates[0].retailRate.total && rt.rates[0].retailRate.total[0] && rt.rates[0].retailRate.total[0].amount);
  return typeof v === 'number' ? v : parseFloat(v) || 0;
}
async function getHotels(env, city, d1, d2, p) {
  const ck = `hc:${city.pid}:${d1}:${d2}:${p.a}:${p.k.length}`;
  const c = await env.BOT_KV.get(ck, 'json'); if (c) return { list: c, cached: true };
  const j = await api(env, '/hotels/rates', { method: 'POST', body: JSON.stringify({
    placeId: city.pid, checkin: d1, checkout: d2, currency: 'EUR', guestNationality: 'ES',
    occupancies: [{ adults: p.a, children: p.k }], maxRatesPerHotel: 1, limit: 300, includeHotelData: true, timeout: 12 }) });
  const info = {}; (j.hotels || []).forEach(h => { info[h.id] = h; });
  const list = [];
  for (const h of j.data || []) {
    const price = Math.min(...(h.roomTypes || []).map(priceOf).filter(x => x > 0));
    if (!isFinite(price)) continue;
    const i = info[h.hotelId] || h.hotel || {};
    list.push({ id: h.hotelId, n: i.name || '', ph: i.main_photo || i.thumbnail || '', r: +i.rating || 0, s: +(i.stars || i.starRating) || 0, a: i.address || '', p: Math.round(price) });
  }
  list.sort((x, y) => x.p - y.p);
  const small = list.slice(0, 120);
  await env.BOT_KV.put(ck, JSON.stringify(small), { expirationTtl: 3600 });
  return { list: small, cached: false };
}
function pick3(list, n, b) {
  const per = h => h.p / n;
  let band = list.filter(h => per(h) >= b.lo && per(h) < b.hi && h.n);
  let note = '';
  if (band.length < 3) { // мало в бюджете — берём ближайшие по цене
    const mid = b.hi > 1e8 ? b.lo : (b.lo + b.hi) / 2;
    band = list.filter(h => h.n).sort((x, y) => Math.abs(per(x) - mid) - Math.abs(per(y) - mid)).slice(0, 6).sort((x, y) => x.p - y.p);
    if (band.length) note = 'В вашем бюджете вариантов почти нет, поэтому показываю самые близкие по цене.';
  }
  if (!band.length) return { pick: [], note };
  const low = band[0], midH = band[Math.floor(band.length / 2)];
  const rest = band.filter(h => h !== low && h !== midH);
  const top = rest.slice().sort((x, y) => (y.r - x.r) || (y.p - x.p))[0];
  return { pick: [low, midH, top].filter((h, i, a) => h && a.indexOf(h) === i), note };
}

// ===== Лимиты =====
async function checkLimits(env, uid, isAdmin) {
  const day = iso(new Date()), uk = `hl:${uid}:${day}`, gk = `hg:${day}`;
  const u = await env.BOT_KV.get(uk, 'json') || { n: 0, t: 0 };
  const g = Number(await env.BOT_KV.get(gk) || 0);
  if (!isAdmin && Date.now() - u.t < MIN_GAP_MS) return { ok: false, why: 'Подождите минуту, предыдущая подборка только что ушла.' };
  if (u.n >= (isAdmin ? PER_ADMIN_DAY : PER_USER_DAY)) return { ok: false, why: `На сегодня подборки закончились, их ${PER_USER_DAY} в день на человека. Завтра можно снова, а пока посмотрите сами по кнопке ниже.`, over: 'user' };
  if (g >= GLOBAL_DAY && !isAdmin) return { ok: false, why: 'Сегодня подборки закончились, слишком много запросов. Посмотрите отели сами по кнопке ниже, там те же цены.', over: 'global' };
  return { ok: true, save: async () => { await env.BOT_KV.put(uk, JSON.stringify({ n: u.n + 1, t: Date.now() }), { expirationTtl: 2 * 86400 }); await env.BOT_KV.put(gk, String(g + 1), { expirationTtl: 2 * 86400 }); }, left: (isAdmin ? PER_ADMIN_DAY : PER_USER_DAY) - u.n - 1, g: g + 1 };
}

// ===== Главный обработчик кнопок hh:… =====
// ctx: { tg, env, chat, from, admin, who, remember }
export async function hotelStep(ctx, data) {
  const { tg, env, chat, from } = ctx;
  const [, c, d, p, b] = data.split(':');
  const st = env.BOT_KV && (await env.BOT_KV.get('hs:' + from.id, 'json')) || {};
  if (!c) { if (env.BOT_KV) await env.BOT_KV.delete('hs:' + from.id); return tg(env, 'sendMessage', Object.assign({ chat_id: chat }, askCity())); }
  if (c === 'x' && !d) { await env.BOT_KV.put('hs:' + from.id, JSON.stringify({ wait: 'city' }), { expirationTtl: 1800 }); return tg(env, 'sendMessage', { chat_id: chat, text: 'Напишите город, например: Севилья, Гранада или Рим' }); }
  const city = c === 'x' ? st.city : CITIES[c];
  if (!city) return tg(env, 'sendMessage', Object.assign({ chat_id: chat }, askCity()));
  if (!d) return tg(env, 'sendMessage', Object.assign({ chat_id: chat }, askDates(c, city.ru)));
  if (d === 'x' && !p) { const ns = { wait: 'dates', c }; if (st.city) ns.city = st.city; await env.BOT_KV.put('hs:' + from.id, JSON.stringify(ns), { expirationTtl: 1800 }); return tg(env, 'sendMessage', { chat_id: chat, text: 'Напишите даты заезда и выезда, например: 16-18 февраля или 16.02-20.02' }); }
  const dd = d === 'x' ? [st.d1, st.d2] : dateCode(d);
  if (!dd || !dd[0]) return tg(env, 'sendMessage', Object.assign({ chat_id: chat }, askDates(c, city.ru)));
  if (!p) return tg(env, 'sendMessage', Object.assign({ chat_id: chat }, askPax(c, d)));
  const px = PAX[p] || PAX[2];
  if (b === undefined) return tg(env, 'sendMessage', Object.assign({ chat_id: chat }, askBudget(c, d, p)));
  return runSearch(ctx, city, dd[0], dd[1], px, BUDGET[b] || BUDGET[0], c, d, p);
}

// Текст, когда бот ждёт свой город или свои даты. Возвращает true, если сообщение забрал
export async function hotelText(ctx, text) {
  const { tg, env, chat, from } = ctx;
  if (!env.BOT_KV) return false;
  const st = await env.BOT_KV.get('hs:' + from.id, 'json');
  if (!st || !st.wait) return false;
  if (st.wait === 'city') {
    if (!env.LITEAPI_KEY) { await tg(env, 'sendMessage', { chat_id: chat, text: 'Посмотрите отели в любом городе по кнопке ниже', reply_markup: { inline_keyboard: [[{ text: '🔎 Поиск отелей', url: searchUrl(CITIES.v, ...dateCode('w2'), PAX[2]) }]] } }); await env.BOT_KV.delete('hs:' + from.id); return true; }
    let city = null; try { city = await findPlace(env, text); } catch (e) { city = null; }
    if (!city) { await tg(env, 'sendMessage', { chat_id: chat, text: 'Не нашёл такой город. Напишите иначе, например на испанском или английском: Sevilla, Granada, Rome' }); return true; }
    await env.BOT_KV.put('hs:' + from.id, JSON.stringify({ city }), { expirationTtl: 1800 });
    await tg(env, 'sendMessage', Object.assign({ chat_id: chat }, askDates('x', city.ru)));
    return true;
  }
  if (st.wait === 'dates') {
    const dd = parseDates(text);
    if (!dd) { await tg(env, 'sendMessage', { chat_id: chat, text: 'Не понял даты. Напишите так: 16-18 февраля или 16.02-20.02. Заезд не раньше сегодня, не больше 30 ночей' }); return true; }
    const ns = Object.assign({}, st, { d1: dd[0], d2: dd[1] }); delete ns.wait;
    await env.BOT_KV.put('hs:' + from.id, JSON.stringify(ns), { expirationTtl: 1800 });
    await tg(env, 'sendMessage', Object.assign({ chat_id: chat }, askPax(st.c || 'x', 'x')));
    return true;
  }
  return false;
}

async function runSearch(ctx, city, d1, d2, px, bud, c, d, p) {
  const { tg, env, chat, from, admin, who } = ctx;
  const n = nights(d1, d2), all = searchUrl(city, d1, d2, px);
  const allBtn = [{ text: `🔎 Все отели: ${city.ru}, ${fmt(d1)}–${fmt(d2)}`, url: all }];
  const again = [{ text: '🔄 Другая подборка', callback_data: 'hh' }];
  const isAdmin = admin && String(chat) === String(admin);
  if (!env.LITEAPI_KEY || !env.BOT_KV) return tg(env, 'sendMessage', { chat_id: chat, text: `Отели ${city.ru}, ${fmt(d1)}–${fmt(d2)}, ${px.t}. Все варианты с ценами по кнопке ниже`, reply_markup: { inline_keyboard: [allBtn] } });
  const lim = await checkLimits(env, from.id, isAdmin);
  if (!lim.ok) {
    await tg(env, 'sendMessage', { chat_id: chat, text: lim.why, reply_markup: { inline_keyboard: [allBtn] } });
    if (lim.over && admin && !isAdmin) await tg(env, 'sendMessage', { chat_id: admin, text: `⚠️ Подборки отелей: ${lim.over === 'global' ? 'достигнут общий потолок ' + GLOBAL_DAY + ' в день' : who + ' упёрся в лимит ' + PER_USER_DAY + ' в день'}` });
    return;
  }
  await tg(env, 'sendMessage', { chat_id: chat, text: `🔎 Ищу: ${city.ru}, ${fmt(d1)}–${fmt(d2)} (${n} ${n === 1 ? 'ночь' : n < 5 ? 'ночи' : 'ночей'}), ${px.t}, ${bud.t}. Это несколько секунд…` });
  let res;
  try { res = await getHotels(env, city, d1, d2, px); }
  catch (e) {
    await tg(env, 'sendMessage', { chat_id: chat, text: 'Поиск сейчас не ответил. Посмотрите варианты сами по кнопке ниже, там те же цены', reply_markup: { inline_keyboard: [allBtn, again] } });
    if (admin) await tg(env, 'sendMessage', { chat_id: admin, text: `🔴 Подборка отелей не сработала (${city.ru}, ${d1}–${d2}): ${String(e.message || e).slice(0, 300)}` });
    return;
  }
  await lim.save();
  const { pick, note } = pick3(res.list, n, bud);
  if (!pick.length) { await tg(env, 'sendMessage', { chat_id: chat, text: 'На эти даты свободных вариантов не нашлось. Попробуйте другие даты или посмотрите поиск целиком', reply_markup: { inline_keyboard: [allBtn, again] } }); return; }
  const labels = ['💚 Подешевле', '💛 Средний', '⭐ Лучший по отзывам'];
  for (let i = 0; i < pick.length; i++) {
    const h = pick[i];
    const cap = `${labels[i] || ''}\n🏨 ${h.n}${h.s ? ' ' + '★'.repeat(Math.min(5, Math.round(h.s))) : ''}\n${h.r ? `Оценка гостей ${h.r}\n` : ''}${h.a ? h.a + '\n' : ''}💶 ${n === 1 ? `${h.p} € за 1 ночь` : `около ${Math.round(h.p / n)} € за ночь, ${h.p} € за ${n} ${n < 5 ? 'ночи' : 'ночей'}`}`;
    const kb = { inline_keyboard: [[{ text: '👉 Посмотреть и забронировать', url: hotelUrl(h.id, city, d1, d2, px) }]] };
    const r = h.ph ? await tg(env, 'sendPhoto', { chat_id: chat, photo: h.ph, caption: cap, reply_markup: kb }) : null;
    if (!r || !r.ok) await tg(env, 'sendMessage', { chat_id: chat, text: cap, reply_markup: kb, link_preview_options: { is_disabled: true } });
  }
  await tg(env, 'sendMessage', { chat_id: chat, text: `${note ? note + '\n\n' : ''}Цены на момент поиска, итоговую сумму и условия отмены видно на странице перед оплатой. Бронирует и отвечает за бронь наш партнёр Nuitee, поддержка у них круглосуточно.\n\n${res.list.length >= 120 ? 'Вариантов на эти даты больше сотни' : 'Всего вариантов на эти даты: ' + res.list.length}. Остальные, с фильтрами и картой, по кнопке ниже`, reply_markup: { inline_keyboard: [allBtn, again] } });
  if (env.BOT_KV) await env.BOT_KV.delete('hs:' + from.id);
  if (admin && !isAdmin) await tg(env, 'sendMessage', { chat_id: admin, text: `🏨 Подборка отелей: ${who} — ${city.ru}, ${fmt(d1)}–${fmt(d2)}, ${px.t}, ${bud.t}. Показал: ${pick.map(h => h.n + ' ' + h.p + ' €').join('; ')}. Сегодня подборок всего: ${lim.g}` });
}

// Для Евгения: /hoteltest — сырой ответ LiteAPI по Мадриду через 30 дней, чтобы проверить поля
export async function hotelDebug(env) {
  if (!env.LITEAPI_KEY) return 'LITEAPI_KEY не задан в Cloudflare Pages';
  const [d1, d2] = dateCode('m1');
  try {
    const j = await api(env, '/hotels/rates', { method: 'POST', body: JSON.stringify({ placeId: CITIES.m.pid, checkin: d1, checkout: d2, currency: 'EUR', guestNationality: 'ES', occupancies: [{ adults: 2, children: [] }], maxRatesPerHotel: 1, limit: 3, includeHotelData: true, timeout: 12 }) });
    const h0 = (j.data || [])[0] || {}, rt = (h0.roomTypes || [])[0] || {};
    return `OK. Ключи ответа: ${Object.keys(j).join(', ')}\nОтелей с ценой: ${(j.data || []).length}\nПервый: ${JSON.stringify(Object.keys(h0))}\nroomType: ${JSON.stringify(Object.keys(rt))}\nЦена: ${priceOf(rt)}\nhotels[0]: ${JSON.stringify((j.hotels || [])[0] || {}).slice(0, 600)}`;
  } catch (e) { return 'Ошибка: ' + String(e.message || e).slice(0, 500); }
}
