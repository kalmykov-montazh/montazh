// 20.12.2026 («да» Евгения): /go/oteli открывал пустую главную сайта бронирования, 14 из 15 человек уходили без поиска.
// Теперь сразу поиск с городом и датами. Город и даты берём по адресу статьи, с которой пришёл человек (Referer, его передаёт и _proxy.php),
// поэтому страницы и генераторы править не нужно. Вручную: /go/oteli?g=madrid&n=14
// Нет темы → Валенсия, через 14 дней на 2 ночи. Острова → главная поиска (placeId островов у нас нет, Валенсия там неверна).
import { CITIES, HOTELS_BASE } from './hotels.js';

const G = { valencia: 'v', madrid: 'm', barcelona: 'b', malaga: 'g', alicante: 'a', sevilla: 's', benidorm: 'n', torrevieja: 't' };
const iso = d => d.toISOString().slice(0, 10);
const addDays = (s, n) => { const d = new Date(s + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return iso(d); };
const OCC = btoa(JSON.stringify([{ adults: 2, children: [] }]));

// Порядок важен: первое совпадение по адресу статьи
const CITY_RULES = [
  [/mallorca|ibitsu|mayorku|lanzarote|canary|kanar/, null],
  [/valencia-madrid-barcelona|ot-valensii|iz-valensii|desde-valencia|from-valencia|aeropuerto-de-valencia|valencia-airport/, 'v'],
  [/benidorm/, 'n'],
  [/andaluc|andalusi|seville|sevilla/, 's'],
  [/barcelona|barselon/, 'b'],
  [/madrid|plus-ultra/, 'm'],
  [/malaga/, 'g'], [/alicante|alikante/, 'a'], [/torrevi|torrev/, 't'],
];
const LONG = /arend|rent|alquil|landlord|propietario|fianza|pereezd|moving|mudarse|nachat|primeros-pasos|uchit|stud|estudi/; // ищут жильё надолго → 14 ночей
const XMAS = /rozhdestvo-i-novyy|christmas-in-valencia|navidad-en-valencia|new-years|nochevieja/;
const REYES = /podarki-na-den-koroley|three-kings|regalos-de-reyes/;
const FALLAS = /falyas|fallas/;

// Праздничные даты, пока до заезда есть хотя бы 2 дня; потом обычные
function fixed(path, today) {
  const ok = (a, b) => addDays(today, 2) <= a ? [a, b] : null;
  if (XMAS.test(path)) return ok('2026-12-30', '2027-01-02') || ok('2027-01-04', '2027-01-07');
  if (REYES.test(path)) return ok('2027-01-04', '2027-01-07');
  if (FALLAS.test(path)) return ok('2027-03-15', '2027-03-20');
  return null;
}

export function hotelSearchUrl({ referer = '', lang = 'ru', g = '', n = 0, now = new Date() } = {}) {
  let path = '';
  try { const u = new URL(referer); if (/(^|\.)kalmykovgroup\.(com|pages\.dev)$/.test(u.hostname)) path = u.pathname.toLowerCase(); } catch (e) {}
  if (lang === 'ru' && /(^|\/)ua(\/|\.html|$)/.test(path)) lang = 'uk';
  const slug = path.split('/').pop();
  let city = 'v';
  if (G[g]) city = G[g]; else { const r = CITY_RULES.find(([rx]) => rx.test(slug)); if (r) city = r[1]; }
  if (!city) return `${HOTELS_BASE}/?language=${lang}&currency=EUR`;
  const today = iso(now);
  const nights = n >= 1 && n <= 30 ? n : LONG.test(slug) ? 14 : 2;
  const d1 = addDays(today, 14);
  const [a, b] = (!n && fixed(slug, today)) || [d1, addDays(d1, nights)];
  const c = CITIES[city];
  return `${HOTELS_BASE}/hotels?` + new URLSearchParams({ placeId: c.pid, name: c.name, checkin: a, checkout: b, rooms: '1', adults: '2', occupancies: OCC, language: lang, currency: 'EUR' });
}
