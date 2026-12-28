import { pickAd, channelFoot } from '../../_kg/ads.js';
import { strogo, stop, slomano, sFoto, zanovo } from '../../_kg/strogo.js';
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
  if (!pool.length) { const nd = await fetch(SITE + '/novosti/_data.json').then(r => r.json()).catch(() => ({})); pool = Object.values(nd).filter(x => x.img).map(x => SITE + x.img.replace('/novosti/img/', '/novosti/img-wide/')); } // 24.12.2026: только горизонтальные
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
const broken = it => slomano(it.title, it.paras);
export async function onRequestGet(ctx) { try { return await run(ctx); } catch (e) { return stop(e); } }
async function run({ env, request }) {
  // 21.12.2026: тизер вышел дважды (153 в 09:40 и 154 в 09:41) — два робота вызвали почти одновременно, а KV отдаёт старую отметку до 60 с.
  // Тизер ставит только novosti-sait.yml (?teaser=1), вызов из ekonomika.yml его не трогает
  const mayTease = new URL(request.url).searchParams.get('teaser') === '1';
  if (!env.TG_TOKEN || !env.BOT_KV) return new Response('нет настроек', { status: 200 });
  const KV = strogo(env); // отметки «вышло»: сбой хранилища останавливает публикацию
  const now = Date.now();
  const data = await (await fetch(RAW + 'ekonomika/_data.json?t=' + now, { cf: { cacheTtl: 0 } })).json().catch(() => []);
  // РАЗОВОЕ 28.12.2026: замена фото в вышедшем посте про Euribor, убрать сегодня же
  if (new URL(request.url).searchParams.get('check') === 'foto2812') {
    const x = data.find(y => y.file === '2026-12-28_1722_euribor-maksimum-za-12-mesyacev.txt'), id = Number(await KV.get('emsg:' + x.slug));
    if (!id || !/-dom\.jpg$/.test(x.img)) return new Response('нет номера поста или старые данные');
    const r = await sFoto(p => tg(env, 'editMessageText', { chat_id: ECON, message_id: id, rich_message: { html: postHtml(x, p, pickAd('', '', 0, true, 'pokupkagaid')) } }), [RAW + x.img, zanovo(RAW + x.img)]);
    return new Response(JSON.stringify({ id, ok: r.ok, d: r.description, err: r.err, img: x.img }));
  }
  const day = new Date(now + 3600e3).toISOString().slice(0, 10); // день по Испании (зима)
  let done = parseInt(await KV.get('eday:' + day) || '0', 10);
  const lastAt = parseInt(await KV.get('elast') || '0', 10);
  const log = [];
  // Очередь: самый старый неопубликованный пост за последние 2 суток
  const queue = data.filter(it => now - Date.parse(it.added) < 48 * 3600e3);
  let it = null, zhdet = null; // zhdet — недавно не вышел (фото не загрузилось): пропускает вперёд остальных
  for (const x of queue) { if (broken(x)) { log.push('сломан, не выпускаю: ' + x.slug + ' (' + broken(x) + ')'); continue; } if (await KV.get('econ:' + x.slug)) continue; if (await KV.get('efail:' + x.slug)) { zhdet = zhdet || x; continue; } it = x; break; }
  it = it || zhdet;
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
    await KV.put('econ:' + it.slug, 'идёт', { expirationTtl: 30 * 86400 }); // отметка до отправки: не записалась — не публикуем
    const pics = [pic, zanovo(pic), await poolPic(data, it.slug + '2')];
    let r = await sFoto(p => tg(env, 'sendRichMessage', { chat_id: ECON, rich_message: { html: postHtml(it, p, ad) } }), pics);
    if (!r.ok) {
      log.push('rich не вышел: ' + r.err.join(' | '));
      const text = `${emo} <b>${esc(it.title.toUpperCase())}</b>\n\n${(it.paras || []).map(md).join('\n\n')}\n\n${foot.replace(/<br\/>/g, '\n')}`;
      // без фото не выпускаем никогда: длинный текст в подпись не влезает, тогда ждём следующего захода
      if (text.replace(/<[^>]+>/g, '').length <= 1024) r = await sFoto(p => tg(env, 'sendPhoto', { chat_id: ECON, photo: p, caption: text, parse_mode: 'HTML' }), [pics[2], pics[0]]);
    }
    if (r.ok) {
      await env.BOT_KV.put('econ:' + it.slug, day, { expirationTtl: 30 * 86400 });
      await env.BOT_KV.put('emsg:' + it.slug, String(r.result.message_id), { expirationTtl: 30 * 86400 });
      await env.BOT_KV.put('elast', String(now), { expirationTtl: 2 * 86400 });
      await env.BOT_KV.put('eadlast', ad[3]); await env.BOT_KV.put('eadrota', String(ad[2])); await priceShown(env, ad, 'ek');
      await env.BOT_KV.put('eday:' + day, String(done + 1), { expirationTtl: 3 * 86400 });
      log.push('вышел: ' + it.slug);
      if (it.news && !(await KV.get('eteaser:' + day))) await env.BOT_KV.put('eteaser-wait', it.slug, { expirationTtl: 86400 });
    } else { await env.BOT_KV.put('efail:' + it.slug, '1', { expirationTtl: 6 * 3600 }); await env.BOT_KV.delete('econ:' + it.slug); log.push('не вышел, ждёт следующего захода: ' + it.slug + ' (' + r.description + ')'); }
  }
  // Тизер в канал новостей: не чаще 1 в день и не ближе 40 минут к последней новости того канала
  const wait = await KV.get('eteaser-wait');
  if (mayTease && wait && env.NEWS_CHANNEL && !(await KV.get('eteaser:' + day))) {
    const nlast = parseInt(await KV.get('nlast') || '0', 10);
    const t = data.find(x => x.slug === wait);
    const mid = await KV.get('emsg:' + wait);
    // 29.11.2026 (Евгений): два анонса подряд — некрасиво. Тизер только если после прошлого тизера вышла хотя бы одна новость
    let tlast = parseInt(await KV.get('eteaser-at') || '0', 10);
    if (!tlast) { tlast = now; await env.BOT_KV.put('eteaser-at', String(now), { expirationTtl: 30 * 86400 }); } // первый запуск: ждём новость после правки
    if (!t) await env.BOT_KV.delete('eteaser-wait');
    else if (nlast <= tlast) log.push('тизер ждёт: после прошлого тизера ещё не было новости');
    // 14.12.2026 (Евгений): 2 часа после любого поста в канале новостей (новость, анонс эфира, ручной пост)
    else if (now - Math.max(nlast, parseInt(await KV.get('chan:last') || '0', 10)) < 120 * 60e3) log.push('тизер ждёт: рядом другой пост');
    else {
      const teaser = t.teaser || (t.paras || [])[0] || '';
      // 30.11.2026 (Евгений): в канале новостей всё с фото — анонс с картинкой поста экономики, нет её — общая og.jpg
      let tpic = (await poolPic(data, t.slug)) || SITE + '/og.jpg';
      if (t.img && (await fetch(RAW + t.img, { method: 'HEAD' })).ok) tpic = RAW + t.img;
      await KV.put('eteaser:' + day, wait, { expirationTtl: 3 * 86400 });
      let r = await sFoto(p => tg(env, 'sendRichMessage', { chat_id: env.NEWS_CHANNEL, rich_message: { html: teaserHtml(t, mid, p) } }), [tpic, zanovo(tpic), await poolPic(data, t.slug + '2')]);
      if (!r.ok) r = await tg(env, 'sendPhoto', { chat_id: env.NEWS_CHANNEL, parse_mode: 'HTML', photo: tpic,
        caption: `${t.emo || '💶'} <b>${esc(t.title)}</b>\n\n${md(teaser)}\n\n${teaserLinks(mid).replace(/<br\/>/g, '\n')}` });
      if (r.ok) { await env.BOT_KV.put('eteaser:' + day, wait, { expirationTtl: 3 * 86400 }); await env.BOT_KV.put('eteaser-at', String(now), { expirationTtl: 30 * 86400 }); await env.BOT_KV.delete('eteaser-wait'); log.push('тизер в новости: ' + wait); }
      else { await env.BOT_KV.delete('eteaser:' + day); log.push('тизер ошибка: ' + r.description); }
    }
  }
  return new Response(JSON.stringify({ day, done, log }), { headers: { 'content-type': 'application/json; charset=utf-8' } });
}
