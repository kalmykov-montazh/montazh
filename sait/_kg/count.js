// 11.12.2026 (решение Евгения): счётчики кликов считают только живых людей.
// Почему: бесплатный лимит Cloudflare KV — 1000 записей в сутки. 10–11.12 его наполовину съели
// массовые проверки ссылок и роботы. Роботы, превью соцсетей, проверки (?chk=1) и повторные
// клики одного человека по той же ссылке в течение 30 минут в счётчик не пишутся.
// Переход к партнёру при этом работает всегда, счётчик пишется в фоне (waitUntil).

// Роботы и программы: поисковики, превью соцсетей и мессенджеров, нейросети, скрипты, антивирусные сканеры
const BOT_UA = /bot\b|bot\/|crawl|spider|slurp|preview|facebookexternalhit|facebookcatalog|meta-external|whatsapp|telegrambot|twitterbot|discord|slackbot|linkedinbot|skypeuripreview|vkshare|pinterestbot|embedly|quora link|outbrain|curl|wget|python|httpclient|okhttp|go-http|java\/|axios|node-fetch|undici|headless|phantom|puppeteer|playwright|selenium|lighthouse|pagespeed|gtmetrix|uptime|monitor|claude|anthropic|openai|gpt|perplexity|bytespider|petalbot|semrush|ahrefs|mj12|dotbot|yandex|baidu|applebot|duckduck|bingpreview|scanner|avast|avg\/|kaspersky|eset|sophos|virustotal/i;

export function isHuman(request) {
  const url = new URL(request.url);
  if (url.searchParams.has('chk')) return false; // наша проверка ссылки
  const ua = request.headers.get('user-agent') || '';
  if (ua.length < 20 || BOT_UA.test(ua)) return false;
  const purpose = (request.headers.get('purpose') || request.headers.get('sec-purpose') || '').toLowerCase();
  if (purpose.includes('prefetch') || purpose.includes('prerender')) return false; // браузер подгружает заранее, человек не нажимал
  return true;
}

function clientIp(request) {
  // сайт идёт через хостинг NetX: настоящий адрес — первый в X-Forwarded-For
  const xff = (request.headers.get('x-forwarded-for') || '').split(',')[0].trim();
  return xff || request.headers.get('cf-connecting-ip') || '';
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
export async function bump(env, request, keys, ttl) {
  if (!env.BOT_KV || !keys.length || !isHuman(request)) return;
  if (!(await firstTime(request, keys[0]))) return;
  for (const k of keys) {
    try {
      const n = parseInt((await env.BOT_KV.get(k)) || '0', 10) + 1;
      await env.BOT_KV.put(k, String(n), ttl ? { expirationTtl: ttl } : undefined);
    } catch (e) { /* лимит или сбой — переход всё равно работает */ }
  }
}
