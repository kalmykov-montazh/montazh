import { pickAd, channelFoot } from '../../_kg/ads.js';
import { livePrice, priceShown } from '../../_kg/bilety.js';
// Канал «Испания: экономика и цены | Kalmykov Group» — t.me/ispaniya_ekonomika (решение Евгения 28.11.2026).
// Очередь — sait/ekonomika/_data.json (собирает .github/workflows/ekonomika.yml из постов задачи Claude).
// Вызов: GET https://kalmykovgroup.com/tg/econ-sync — из novosti-sait.yml каждые 20 минут и сразу после ekonomika.yml.
// Публикует бот @kalmykov_spain_bot (TG_TOKEN), он админ канала. Один пост за вызов, между постами не меньше 75 минут.
// Пост с @в_новости: да → короткий тизер в канал новостей @ispaniya_zakony (не больше 1 в день) с переходом сюда.
const ECON = '@ispaniya_ekonomika';
const RAW = 'https://raw.githubusercontent.com/kalmykov-montazh/montazh/main/sait/';
const SITE = 'https://kalmykovgroup.com';
const GAP = 75 * 60e3;
// 29.11.2026: свои пригласительные ссылки, чтобы видеть, кто откуда пришёл (таблица — файл проекта «Канал «Испания: экономика и цены» — как устроен»)
const NEWS_FROM_EK = 'https://t.me/+aEHPp86pHfVkZmI0'; // канал новостей ← из канала экономики
const EK_FROM_NEWS = 'https://t.me/+_I_NsC6SU4U3NDVk'; // канал экономики ← из тизеров в канале новостей
const PER_DAY = 8; // предохранитель, не план: сколько сильных новостей — столько и выходит
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const md = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
// 02.12.2026 (решение Евгения): реклама — сначала по теме, иначе по большому кругу. Список и темы — sait/_kg/ads.js
// 05.12.2026 (Евгений): нет своей картинки — фото из архива (картинки прошлых постов и новостей), не og.jpg с портретом
async function poolPic(data, seed) {
  let pool = data.filter(x => x.img).map(x => RAW + x.img);
  if (!pool.length) { const nd = await fetch(SITE + '/novosti/_data.json').then(r => r.json()).catch(() => ({})); pool = Object.values(nd).filter(x => x.img).map(x => SITE + x.img); }
  if (!pool.length) return '';
  let h = 0; for (const ch of String(seed)) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return pool[h % pool.length];
}
async function tg(env, method, body) {
  return (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body),
  })).json();
}
// 23.12.2026 (Евгений): «Подробно» ведёт прямо на нужный пост — раньше открывался канал с последним постом, а это уже другая тема.
// Вторая ссылка пригласительная: по ней видно, сколько подписалось из анонсов
const teaserLinks = mid => (mid ? `<b><a href="https://t.me/ispaniya_ekonomika/${mid}">Подробно в канале «Испания: экономика и цены»</a></b><br/><br/><a href="${EK_FROM_NEWS}">Подписаться на канал</a>`
  : `<b><a href="${EK_FROM_NEWS}">Подробно в канале «Испания: экономика и цены»</a></b>`);
const teaserHtml = (t, mid, pic) => `<img src="${pic}"/><h2>${t.emo || '💶'} ${esc(t.title)}</h2><p>${md(t.teaser || (t.paras || [])[0] || '')}<br/><br/>${teaserLinks(mid)}</p>`;
const postHtml = (it, pic, ad) => (pic ? `<img src="${pic}"/>` : '') + `<h2>${it.srochno ? '🚨' : (it.emo || '💶')} ${esc(it.title.toUpperCase())}</h2><p> </p>` +
  `<p>${(it.paras || []).map(md).join('<br/><br/>')}<br/><br/>${footEk(ad)}</p>`;
const footEk = ad => channelFoot(ad, 'ek', [['Новости', NEWS_FROM_EK], ['Экономика', 'https://t.me/ispaniya_ekonomika'], ['Сайт', SITE]]);
// Служебная строка «@…» в заголовке или тексте — пост сломан, не выпускаем
const broken = it => [it.title, ...(it.paras || [])].some(x => /^\s*@[\p{L}_-]+\s*:/u.test(x || ''));
// 23.12.2026, «да» Евгения: у трёх постов заголовком стала вторая строка тизера. Правим на месте, один раз: /tg/econ-sync?check=fix2312
async function fix2312(env, data) {
  const res = {}, last = String(await env.BOT_KV.get('eadlast') || '').split(',');
  const jobs = [['20261223-iz-22-proverennyh-horoshuyu-otsenku-poluchili-5', 1], ['20261223-samyy-dorogoy-chas-s-18-do-19', 0], ['20261210-dnem-s-14-do-15-chasov-tsena-nizkaya-a-s-18-do-22-chasov-po', 2]];
  const edit = async (key, chat_id, mid, html) => {
    if (await env.BOT_KV.get('fix2312:' + key)) { res[key] = 'уже'; return; }
    if (!mid) { res[key] = 'нет номера поста'; return; }
    const r = await tg(env, 'editMessageText', { chat_id, message_id: Number(mid), rich_message: { html } });
    res[key] = r.ok ? 'ok ' + mid : r.description;
    if (r.ok) await env.BOT_KV.put('fix2312:' + key, '1', { expirationTtl: 30 * 86400 });
  };
  for (const [slug, n] of jobs) {
    const it = data.find(x => x.slug === slug);
    if (!it || broken(it)) { res[slug] = 'данные ещё старые'; continue; }
    // реклама та же, что была под постом: последние показанные ключи лежат в eadlast
    let ad = pickAd(it.title, '', 0, true, last[n]);
    if (ad[0] === 'bilety') { const b = JSON.parse(await env.BOT_KV.get('bcena:' + new Date(Date.now() + 3600e3).toISOString().slice(0, 10)) || 'null'); if (b && b.t) ad = ['bilety', b.t, 0, '', b]; }
    await edit(slug, ECON, await env.BOT_KV.get('emsg:' + slug), postHtml(it, it.img ? RAW + it.img : '', ad));
  }
  const t = data.find(x => x.slug === jobs[0][0]);
  if (t && !broken(t)) await edit('teaser170', env.NEWS_CHANNEL, 170, teaserHtml(t, await env.BOT_KV.get('emsg:' + t.slug), RAW + t.img));
  return new Response(JSON.stringify(res), { headers: { 'content-type': 'application/json; charset=utf-8' } });
}
export async function onRequestGet({ env, request }) {
  // 21.12.2026: тизер вышел дважды (153 в 09:40 и 154 в 09:41) — два робота вызвали почти одновременно, а KV отдаёт старую отметку до 60 с.
  // Тизер ставит только novosti-sait.yml (?teaser=1), вызов из ekonomika.yml его не трогает
  const mayTease = new URL(request.url).searchParams.get('teaser') === '1';
  if (!env.TG_TOKEN || !env.BOT_KV) return new Response('нет настроек', { status: 200 });
  const now = Date.now();
  const data = await (await fetch(RAW + 'ekonomika/_data.json?t=' + now, { cf: { cacheTtl: 0 } })).json().catch(() => []);
  if (new URL(request.url).searchParams.get('check') === 'fix2312') return fix2312(env, data);
  const day = new Date(now + 3600e3).toISOString().slice(0, 10); // день по Испании (зима)
  let done = parseInt(await env.BOT_KV.get('eday:' + day) || '0', 10);
  const lastAt = parseInt(await env.BOT_KV.get('elast') || '0', 10);
  const log = [];
  // Очередь: самый старый неопубликованный пост за последние 2 суток
  const queue = data.filter(it => now - Date.parse(it.added) < 48 * 3600e3);
  let it = null;
  for (const x of queue) { if (broken(x)) { log.push('сломан, не выпускаю: ' + x.slug); continue; } if (!(await env.BOT_KV.get('econ:' + x.slug))) { it = x; break; } }
  if (!it) log.push('очередь пуста');
  else if (now - lastAt < GAP) log.push('ждёт перерыв: ' + it.slug);
  else if (done >= PER_DAY) log.push('дневной предохранитель');
  else {
    const was = await env.BOT_KV.get('eadrota');
    const ad = await livePrice(env, pickAd(it.title + ' ' + ((it.paras || [])[0] || ''), await env.BOT_KV.get('eadlast'), was, true, it.ad), was, 'ek');
    const emo = it.srochno ? '🚨' : (it.emo || '💶');
    const pic = it.img ? RAW + it.img : await poolPic(data, it.slug);
    // 20.12.2026 (Евгений): низ в две строки — реклама и «Новости · Экономика · Сайт»
    const foot = footEk(ad);
    const html = postHtml(it, pic, ad);
    let r = await tg(env, 'sendRichMessage', { chat_id: ECON, rich_message: { html } });
    if (!r.ok) {
      log.push('rich не вышел: ' + r.description);
      const footTxt = foot.replace(/<br\/>/g, '\n');
      const text = `${emo} <b>${esc(it.title.toUpperCase())}</b>\n\n${(it.paras || []).map(md).join('\n\n')}\n\n${footTxt}`;
      r = pic && text.length <= 1024
        ? await tg(env, 'sendPhoto', { chat_id: ECON, photo: pic, caption: text, parse_mode: 'HTML' })
        : await tg(env, 'sendMessage', { chat_id: ECON, text, parse_mode: 'HTML', link_preview_options: { is_disabled: true } });
    }
    if (r.ok) {
      await env.BOT_KV.put('econ:' + it.slug, day, { expirationTtl: 30 * 86400 });
      await env.BOT_KV.put('emsg:' + it.slug, String(r.result.message_id), { expirationTtl: 30 * 86400 });
      await env.BOT_KV.put('elast', String(now), { expirationTtl: 2 * 86400 });
      await env.BOT_KV.put('eadlast', ad[3]); await env.BOT_KV.put('eadrota', String(ad[2])); await priceShown(env, ad, 'ek');
      await env.BOT_KV.put('eday:' + day, String(done + 1), { expirationTtl: 3 * 86400 });
      log.push('вышел: ' + it.slug);
      if (it.news && !(await env.BOT_KV.get('eteaser:' + day))) await env.BOT_KV.put('eteaser-wait', it.slug, { expirationTtl: 86400 });
    } else log.push('ошибка: ' + r.description);
  }
  // Тизер в канал новостей: не чаще 1 в день и не ближе 40 минут к последней новости того канала
  const wait = await env.BOT_KV.get('eteaser-wait');
  if (mayTease && wait && env.NEWS_CHANNEL && !(await env.BOT_KV.get('eteaser:' + day))) {
    const nlast = parseInt(await env.BOT_KV.get('nlast') || '0', 10);
    const t = data.find(x => x.slug === wait);
    const mid = await env.BOT_KV.get('emsg:' + wait);
    // 29.11.2026 (Евгений): два анонса подряд — некрасиво. Тизер только если после прошлого тизера вышла хотя бы одна новость
    let tlast = parseInt(await env.BOT_KV.get('eteaser-at') || '0', 10);
    if (!tlast) { tlast = now; await env.BOT_KV.put('eteaser-at', String(now), { expirationTtl: 30 * 86400 }); } // первый запуск: ждём новость после правки
    if (!t) await env.BOT_KV.delete('eteaser-wait');
    else if (nlast <= tlast) log.push('тизер ждёт: после прошлого тизера ещё не было новости');
    // 14.12.2026 (Евгений): 2 часа после любого поста в канале новостей (новость, анонс эфира, ручной пост)
    else if (now - Math.max(nlast, parseInt(await env.BOT_KV.get('chan:last') || '0', 10)) < 120 * 60e3) log.push('тизер ждёт: рядом другой пост');
    else {
      const teaser = t.teaser || (t.paras || [])[0] || '';
      // 30.11.2026 (Евгений): в канале новостей всё с фото — анонс с картинкой поста экономики, нет её — общая og.jpg
      let tpic = (await poolPic(data, t.slug)) || SITE + '/og.jpg';
      if (t.img && (await fetch(RAW + t.img, { method: 'HEAD' })).ok) tpic = RAW + t.img;
      const html = teaserHtml(t, mid, tpic);
      let r = await tg(env, 'sendRichMessage', { chat_id: env.NEWS_CHANNEL, rich_message: { html } });
      if (!r.ok) r = await tg(env, 'sendPhoto', { chat_id: env.NEWS_CHANNEL, parse_mode: 'HTML', photo: tpic,
        caption: `${t.emo || '💶'} <b>${esc(t.title)}</b>\n\n${md(teaser)}\n\n${teaserLinks(mid).replace(/<br\/>/g, '\n')}` });
      if (r.ok) { await env.BOT_KV.put('eteaser:' + day, wait, { expirationTtl: 3 * 86400 }); await env.BOT_KV.put('eteaser-at', String(now), { expirationTtl: 30 * 86400 }); await env.BOT_KV.delete('eteaser-wait'); log.push('тизер в новости: ' + wait); }
      else log.push('тизер ошибка: ' + r.description);
    }
  }
  return new Response(JSON.stringify({ day, done, log }), { headers: { 'content-type': 'application/json; charset=utf-8' } });
}
