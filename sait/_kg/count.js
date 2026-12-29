// 11.12.2026 (решение Евгения): счётчики кликов считают только живых людей.
// Почему: бесплатный лимит Cloudflare KV — 1000 записей в сутки. 10–11.12 его наполовину съели
// массовые проверки ссылок и роботы. Роботы, превью соцсетей, проверки (?chk=1) и повторные
// клики одного человека по той же ссылке в течение 30 минут в счётчик не пишутся.
// Переход к партнёру при этом работает всегда, счётчик пишется в фоне (waitUntil).

import { adres } from './zashchita.js';
import { schetPlus } from './schet.js'; // 26.12.2026: счётчики в D1, а не в KV

// Роботы и программы: поисковики, превью соцсетей и мессенджеров, нейросети, скрипты, антивирусные сканеры
const BOT_UA = /bot\b|bot\/|crawl|spider|slurp|preview|facebookexternalhit|facebookcatalog|meta-external|whatsapp|telegrambot|twitterbot|discord|slackbot|linkedinbot|skypeuripreview|vkshare|pinterestbot|embedly|quora link|outbrain|curl|wget|python|httpclient|okhttp|go-http|java\/|axios|node-fetch|undici|headless|phantom|puppeteer|playwright|selenium|lighthouse|pagespeed|gtmetrix|uptime|monitor|claude|anthropic|openai|gpt|perplexity|bytespider|petalbot|semrush|ahrefs|mj12|dotbot|yandex|baidu|applebot|duckduck|bingpreview|scanner|avast|avg\/|kaspersky|eset|sophos|virustotal/i;

export function isHuman(request) {
  const url = new URL(request.url);
  if (url.searchParams.has('chk')) return false; // наша проверка ссылки
  const ua = request.headers.get('user-agent') || '';
  if (ua.length < 20 || BOT_UA.test(ua)) return false;
  const purpose = (request.headers.get('purpose') || request.headers.get('sec-purpose') || '').toLowerCase();
  if (purpose.includes('prefetch') || purpose.includes('prerender')) return false; // браузер подгружает заранее, человек не нажимал
  // 17.12.2026: проверку Sec-Fetch-Mode (с 16.12) убрали — за сутки записей стало втрое меньше ожидаемого,
  // похоже, она резала живые клики из встроенных браузеров Telegram и Instagram. Роботов ловит tooFast()
  return true;
}

// 16.12.2026 (вариант 1): робот, который идёт подряд по всем ссылкам сайта.
// Если один адрес за 10 минут открыл больше 5 разных ссылок — это не человек: дальше не считаем,
// адрес запоминаем как робота на 1 час. Память — в обработчике и в кэше Cloudflare, KV не трогаем.
const BURST_WIN = 10 * 60e3;
const BURST_MAX = 5;
const BURST_BAN = 60 * 60e3;
const burstTags = new Map();   // ip|окно -> Set(tag)
const burstBots = new Map();   // ip -> до какого времени робот
export async function tooFast(request, tag) {
  const ip = clientIp(request);
  if (!ip) return false;
  const now = Date.now();
  if (burstTags.size > 5000) burstTags.clear();
  if (burstBots.size > 5000) burstBots.clear();
  if ((burstBots.get(ip) || 0) > now) return true;

  let cache = null;
  try { cache = caches.default; } catch (e) { cache = null; }
  const botKey = 'https://kalmykovgroup.com/__burst/' + encodeURIComponent(ip);
  if (cache) {
    try { if (await cache.match(new Request(botKey))) { burstBots.set(ip, now + BURST_BAN); return true; } } catch (e) { /* молча дальше */ }
  }

  const win = Math.floor(now / BURST_WIN);
  const id = ip + '|' + win;
  const tags = burstTags.get(id) || new Set();
  const nKey = 'https://kalmykovgroup.com/__burstn/' + encodeURIComponent(id);
  if (cache) {
    try {
      const r = await cache.match(new Request(nKey));
      if (r) for (const t of JSON.parse(await r.text())) tags.add(t);
    } catch (e) { /* молча дальше */ }
  }
  tags.add(tag);
  burstTags.set(id, tags);

  if (tags.size > BURST_MAX) {
    burstBots.set(ip, now + BURST_BAN);
    if (cache) {
      try { await cache.put(new Request(botKey), new Response('1', { headers: { 'Cache-Control': 'max-age=3600' } })); } catch (e) { /* молча дальше */ }
    }
    return true;
  }
  if (cache) {
    try { await cache.put(new Request(nKey), new Response(JSON.stringify([...tags]), { headers: { 'Cache-Control': 'max-age=1200' } })); } catch (e) { /* молча дальше */ }
  }
  return false;
}

// 22.12.2026 (да Евгения): робот, который меняет адреса (22.12 в 22:08–22:17 около 340 записей за 10 минут).
// Общий предел на весь сайт за 10 минут. 26.12.2026, после переезда в D1: живых до 100, остальное в подозрительные (не теряется);
// подозрительных записываем до 100, чтобы накрутка не съела и лимит D1. Без D1 — прежние 30. Переходы по ссылкам работают всегда.
const allCount = new Map();   // вид|окно -> сколько засчитали
export async function tooManyAll(max = 30, vid = '') {
  const win = vid + Math.floor(Date.now() / BURST_WIN);
  if (allCount.size > 50) allCount.clear();
  let n = 0, cache = null;
  const key = 'https://kalmykovgroup.com/__all/' + win;
  try { cache = caches.default; const r = await cache.match(new Request(key)); if (r) n = parseInt(await r.text(), 10) || 0; } catch (e) { /* кэша нет — хватит памяти */ }
  n = Math.max(n, allCount.get(win) || 0) + 1;
  allCount.set(win, n);
  if (n > max) return true;
  if (cache) { try { await cache.put(new Request(key), new Response(String(n), { headers: { 'Cache-Control': 'max-age=1200' } })); } catch (e) { /* молча дальше */ } }
  return false;
}

// 26.12.2026: признаки робота, который притворился браузером. Клик не выбрасываем, а считаем отдельно (колонка s).
// Метка нашей страницы (главная, каталог, статья), а страницы, с которой пришли, нет: робот взял адреса ссылок списком.
const SO_STRANICY = /^(home|katalog|main|tick|statya|site|art[_-]?(en|es)|st([_-]?(ua|es|en|top|spec|side)|svet(ua|es|en)?)?)([_-]|en$|es$|ua$|$)/;
export function podozritelno(request) {
  const h = request.headers, src = (new URL(request.url).searchParams.get('src') || '').toLowerCase();
  if (!h.get('accept-language')) return 'браузер без языка';
  if (SO_STRANICY.test(src) && !h.get('referer')) return 'метка страницы, а страницы нет';
  return '';
}

export function clientIp(request) {
  // сайт идёт через хостинг NetX: настоящий адрес — первый в X-Forwarded-For
  return adres(request); // 28.12.2026: заголовку x-forwarded-for верим только от нашего сервера
}

// Один человек + одна ссылка = один клик за 30 минут. Память — в самом обработчике и в кэше Cloudflare
// (оба бесплатные и в лимит KV не идут)
const seen = new Map();
const WINDOW = 30 * 60e3;
async function firstTime(request, tag) {
  const id = clientIp(request) + '|' + (request.headers.get('user-agent') || '').slice(0, 80) + '|' + tag;
  const now = Date.now();
  if (seen.size > 5000) seen.clear();
  if (seen.has(id) && now - seen.get(id) < WINDOW) return false;
  seen.set(id, now);
  try {
    const cache = caches.default;
    const key = new Request('https://kalmykovgroup.com/__cnt/' + encodeURIComponent(id));
    if (await cache.match(key)) return false;
    await cache.put(key, new Response('1', { headers: { 'Cache-Control': 'max-age=1800' } }));
  } catch (e) { /* кэша нет — хватит памяти */ }
  return true;
}

// Прибавить 1 к счётчикам keys (например ['go:oteli', 'go:oteli:nov']), только для живого человека и один раз за 30 минут
// pokaz = true: это показ, а не нажатие. В счёт «много разных ссылок подряд» не идёт, иначе живой человек быстрее попадёт в роботы
export async function bump(env, request, keys, ttl, pokaz = false) {
  if (!keys.length || !isHuman(request)) return;
  if (env.STAT_DB) {
    if (!(await firstTime(request, keys[0]))) return;
    let p = !pokaz && await tooFast(request, keys[0]) ? 'много разных ссылок подряд' : podozritelno(request);
    if (!p && await tooManyAll(100, 'z')) p = 'наплыв на весь сайт';
    if (p && await tooManyAll(100, 's')) return;
    try { await schetPlus(env.STAT_DB, keys, p); } catch (e) { console.log('D1 запись, ошибка: ' + (e && e.message)); }
    return;
  }
  if (!env.BOT_KV || await tooFast(request, keys[0])) return;
  if (!(await firstTime(request, keys[0])) || await tooManyAll()) return;
  for (const k of keys) {
    try {
      const n = parseInt((await env.BOT_KV.get(k)) || '0', 10) + 1;
      await env.BOT_KV.put(k, String(n), ttl ? { expirationTtl: ttl } : undefined);
    } catch (e) { /* лимит или сбой — переход всё равно работает */ }
  }
}
