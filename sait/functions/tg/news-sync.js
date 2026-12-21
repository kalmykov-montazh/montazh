import { pickAd, channelFoot, READ_EMO } from '../../_kg/ads.js';
import { livePrice, priceShown } from '../../_kg/bilety.js';
// Новости сайта → Telegram-канал новостей (17.11.2026, решение Евгения: в канал идут ВСЕ новости, что вышли в Facebook и на сайт — обычно 2–3, бывает 4; по воскресеньям вечером — итог недели).
// Вызывает задача novosti-sait.yml после каждой сборки сайта: GET https://kalmykovgroup.com/tg/news-sync
// Переменные Cloudflare: TG_TOKEN, NEWS_CHANNEL (@имя канала). Бот должен быть админом канала.
const SITE = 'https://kalmykovgroup.com';
const PER_DAY = 6; // предохранитель от сбоя, не план

function short(paras, max = 650) {
  let out = '';
  for (const p of paras) {
    const t = p.join(' ').trim();
    if (!t) continue;
    if ((out + '\n\n' + t).length > max) { if (!out) out = t.slice(0, max).replace(/\s\S*$/, '') + '…'; break; }
    out = out ? out + '\n\n' + t : t;
  }
  return out;
}
// 17.11.2026: значок рубрики перед заголовком в канале (легенда Евгения). Из файла новости (@значок:) или по словам
const RUBRICS = [
  ['🚨', /срочн|сегодня|с завтра|вступ(ил|ает|ит)|последний день/],
  ['⚠️', /штраф|мошен|провер|предупрежд|непогод|ливн|alerta|наводн|осторожн/],
  ['🏠', /аренд|квартир|жиль|окупас|ипотек|хозяин|жилец|недвижим/],
  ['📜', /внж|\bnie\b|\btie\b|закон|документ|миграц|легализ|паспорт|декрет|указ|прописк|empadron/],
  ['✈️', /рейс|самол[её]т|аэропорт|авиа/],
  ['🚆', /поезд|железн|электрич|автобус|забаст|транспорт|renfe|метро|трамва/],
  ['💶', /цен[аыу]|налог|пособ|зарплат|подорож|деньг|пенси|€|евро\b|ипц|инфляц/],
];
const rubric = it => it.emo || (RUBRICS.find(([, re]) => re.test((it.title + ' ' + (it.desc || '')).toLowerCase())) || ['🇪🇸'])[0];
// 05.12.2026 (Евгений: «вместо фотографии идёт моя фотография… везде ставь какую-то из фотоархива»):
// своей картинки нет — берём фото из архива (картинки прошлых новостей сайта, это фото из нашего архива), а не og.jpg с портретом
function poolPic(data, seed) {
  const pool = Object.values(data).filter(x => x.img).map(x => x.img);
  if (!pool.length) return '';
  let h = 0; for (const ch of String(seed)) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return SITE + pool[h % pool.length];
}
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// 02.12.2026 (решение Евгения): реклама под новостью — сначала по теме, иначе по большому кругу. Список и темы — sait/_kg/ads.js
// (раньше здесь были SVC и ROTA: 22.11 по теме, 23.11 по кругу, 26.11 юристы, 02.12 убраны автобусы)
// 20.12.2026 (Евгений): одна строка вместо трёх
const LINKS = [['Новости', 'https://t.me/ispaniya_zakony'], ['Экономика', 'https://t.me/+_I_NsC6SU4U3NDVk'], ['Сайт', SITE]];
// 14.12.2026: тот же вид поста, что при выкладке, — для правки старых постов на месте
async function buildHtml(env, data, it) {
  const url = `${SITE}/novosti/${it.slug}`;
  const link = `<a href="${url}">Читать полностью на сайте</a>`;
  const sad = /умер|умерл|скончал|ушёл из жизни|ушел из жизни|ушла из жизни|погиб|траур|соболезн|прощани|трагеди|жертв|смерт(?!ност)/i.test(it.title + ' ' + (it.desc || '') + ' ' + (it.paras || []).map(p => p.join(' ')).join(' '));
  let svcAd = null;
  if (!sad) { const ad = pickAd(it.title + ' ' + (it.desc || ''), await env.BOT_KV.get('adlast'), await env.BOT_KV.get('adrota'), false); svcAd = ad; }
  const paras = []; let len = 0;
  for (const p of (it.paras || [])) { const t = p.join(' ').trim(); if (!t) continue; if ((len + t.length > 1000 || paras.length >= 4) && paras.length) break; paras.push(t); len += t.length; }
  let pic = it.img ? SITE + it.img : '';
  if (pic) { const wide = pic.replace('/novosti/img/', '/novosti/img-wide/'); if ((await fetch(wide, { method: 'HEAD' })).ok) pic = wide; else if (!(await fetch(pic, { method: 'HEAD' })).ok) pic = ''; }
  if (!pic) pic = poolPic(data, it.slug) || SITE + '/og.jpg';
  return `<img src="${pic}"/><h2>${rubric(it)} ${esc(it.title)}</h2><p>\u00a0</p>` +
    `<p>${paras.map(esc).join('<br/><br/>')}<br/><br/>${READ_EMO} <b>${link}</b><br/><br/>${channelFoot(svcAd, 'nov', LINKS)}</p>`;
}
// Вид воскресного поста: сначала даты впереди, потом 3 главные новости, низ как у всех
export function nedelyaHtml(w, ad, pic) {
  const li = x => `<li>${x}</li>`;
  return `<img src="${pic}"/><h2>🗓 ${esc(w.title)}</h2><p>\u00a0</p><p><b>📅 Что впереди</b></p><ul>` +
    w.budet.map(x => li(`<b>${esc(x.d)}.</b> ${esc(x.t)}`)).join('') + '</ul><p><b>📌 Что было важного</b></p><ul>' +
    w.bylo.map(x => li(`${esc(x.t)} <a href="${SITE}/novosti/${x.slug}">Подробнее</a>`)).join('') +
    `</ul><p>${READ_EMO} <b><a href="${SITE}/novosti/">Читать все новости на сайте</a></b><br/><br/>${channelFoot(ad, 'nov', LINKS)}</p>`;
}
export async function onRequestGet({ env, request }) {
  // 14.12.2026: проверка правки старых постов — /tg/news-sync?check=edits (что не удалось поправить)
  if (request && new URL(request.url).searchParams.get('check') === 'edits' && env.BOT_KV) {
    const bad = []; let ok = 0;
    for (const k of (await env.BOT_KV.list({ prefix: 'edit:v1:' })).keys) { const v = await env.BOT_KV.get(k.name); if (v === 'ok' || /edit:v1:fin/.test(k.name)) ok++; else bad.push(k.name.slice(8) + ' → ' + v); }
    return new Response(JSON.stringify({ ok, bad }), { headers: { 'content-type': 'application/json; charset=utf-8' } });
  }
  if (!env.TG_TOKEN || !env.NEWS_CHANNEL || !env.BOT_KV) return new Response('нет настроек', { status: 200 });
  // 21.12.2026, «да» Евгения: анонс про бензин вышел дважды — один раз убираем второй, 154 (09:41). Только по /tg/news-sync?check=del154, новости этот вызов не публикует
  if (request && new URL(request.url).searchParams.get('check') === 'del154') {
    let res = await env.BOT_KV.get('del:154');
    if (!res) {
      res = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/deleteMessage`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, message_id: 154 }) })).text();
      if (JSON.parse(res).ok) await env.BOT_KV.put('del:154', res, { expirationTtl: 30 * 86400 });
    }
    return new Response(res, { headers: { 'content-type': 'application/json; charset=utf-8' } });
  }
  const data = await (await fetch(`${SITE}/novosti/_data.json`, { cf: { cacheTtl: 0 } })).json();
  // 21.12.2026, «да» Евгения: заголовок новости про генпрокурора поправлен («отстранённого»), правим пост в канале на месте один раз. Только по /tg/news-sync?check=edit2112
  if (request && new URL(request.url).searchParams.get('check') === 'edit2112') {
    const sl = '2026-12-21-pravitelstvo-pomiluet-byvshego-genprokurora-osuzhdennogo-na';
    let res = await env.BOT_KV.get('edit:2112');
    if (!res) {
      const it = Object.values(data).find(x => x.slug === sl); const mid = Number(await env.BOT_KV.get('msg:' + sl));
      if (!it || !mid) res = JSON.stringify({ ok: false, description: 'нет новости или номера поста' });
      else {
        res = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/editMessageText`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, message_id: mid, rich_message: { html: await buildHtml(env, data, it) } }) })).text();
        if (JSON.parse(res).ok) await env.BOT_KV.put('edit:2112', JSON.stringify({ ok: true, message_id: mid }), { expirationTtl: 30 * 86400 });
      }
    }
    return new Response(res, { headers: { 'content-type': 'application/json; charset=utf-8' } });
  }
  const now = Date.now();
  const day = new Date(now + 3600e3).toISOString().slice(0, 10); // день по Испании (зима)
  let done = parseInt(await env.BOT_KV.get('nday:' + day) || '0', 10);
  // 05.12.2026, «да» Евгения: одна новость про свет вышла в канал трижды — убираем дубли 90 (тизер 16:45) и 92 (FB5 20:57), оставляем 91
  if (!(await env.BOT_KV.get('del:2026-12-05'))) {
    const res = [];
    for (const id of [90, 92]) res.push(await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/deleteMessage`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, message_id: id }) })).json());
    await env.BOT_KV.put('del:2026-12-05', JSON.stringify(res), { expirationTtl: 30 * 86400 });
  }
  // Перевыложить вручную: в Cloudflare KV (kalmykov-bot) ключ «redo» = слаги через запятую. Выкладывает их сейчас, ключ стирает (17.11.2026)
  // Сменить аватар канала: ключ KV «setphoto» = адрес картинки на сайте (17.11.2026)
  // Логотип ES (17.11.2026): ставится один раз, флаг logo:v2
  const ph = (await env.BOT_KV.get('setphoto')) || ((await env.BOT_KV.get('logo:v2')) ? null : SITE + '/tg-kanal-logo-full.jpg?v=' + now);
  if (ph && !(await env.BOT_KV.get('setphoto'))) await env.BOT_KV.put('logo:v2', '1');
  if (ph) {
    await env.BOT_KV.delete('setphoto');
    const blob = await (await fetch(ph)).blob();
    const fd = new FormData(); fd.append('chat_id', env.NEWS_CHANNEL); fd.append('photo', blob, 'logo.jpg');
    const rr = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/setChatPhoto`, { method: 'POST', body: fd })).json();
    await env.BOT_KV.put('setphoto-result', JSON.stringify(rr), { expirationTtl: 86400 });
  }
  const redo = ((await env.BOT_KV.get('redo')) || '').split(',').map(x => x.trim()).filter(Boolean);
  // 17.11.2026: v2 — фото сверху, под ним заголовок (Евгений 14:23). Переход на «богатые» сообщения с крупным заголовком — один раз перевыложить всё, что уже вышло
  if (!(await env.BOT_KV.get('rich:v5'))) {
    await env.BOT_KV.put('rich:v5', '1');
    for (const k of (await env.BOT_KV.list({ prefix: 'msg:' })).keys) redo.push(k.name.slice(4));
  }
  // 14.12.2026 (Евгений «да»): перевыложить новость о Марагале без «что делать» и без рекламы — один раз
  if (!(await env.BOT_KV.get('fix:maragal'))) {
    await env.BOT_KV.put('fix:maragal', '1');
    redo.push('2026-12-14-umer-paskual-maragal-mer-barselony-vremen-olimpiady-1992-god');
  }
  if (redo.length) {
    await env.BOT_KV.delete('redo');
    for (const sl of redo) {
      await env.BOT_KV.delete('news:' + sl);
      const old = await env.BOT_KV.get('msg:' + sl);
      if (old) await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/deleteMessage`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, message_id: Number(old) }) });
    }
  }
  // 14.12.2026 (Евгений «да»): старые посты канала — поправить концовку на месте (editMessageText), без удаления и перевыкладки.
  // «Подробно, что делать и источники — на сайте» → «Читать полностью на сайте», под новостями о смерти и трагедиях — без рекламы. По 8 за проход
  const editLog = [];
  // 14.12.2026 (2): Telegram ограничивает частоту правок — «Too Many Requests». Повторяем такие, по 3 за проход с паузой, флаг fin ставим только когда все ok
  if (!(await env.BOT_KV.get('edit:v1:fin2'))) {
    const bySlug = {}; for (const x of Object.values(data)) bySlug[x.slug] = x;
    let n = 0, left = 0;
    for (const k of (await env.BOT_KV.list({ prefix: 'msg:' })).keys) {
      const sl = k.name.slice(4); const prev = await env.BOT_KV.get('edit:v1:' + sl); if (prev && !/Too Many/.test(prev)) continue;
      const it = bySlug[sl]; if (!it) { await env.BOT_KV.put('edit:v1:' + sl, 'nodata', { expirationTtl: 90 * 86400 }); continue; }
      if (n >= 3) { left++; continue; }
      if (n) await new Promise(r => setTimeout(r, 4000));
      const mid = Number(await env.BOT_KV.get(k.name));
      const html = await buildHtml(env, data, it);
      const r = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/editMessageText`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, message_id: mid, rich_message: { html } }) })).json();
      await env.BOT_KV.put('edit:v1:' + sl, r.ok ? 'ok' : String(r.description || 'err'), { expirationTtl: 90 * 86400 });
      editLog.push(sl + ': ' + (r.ok ? 'ok' : r.description)); n++;
      if (!r.ok && /Too Many/.test(r.description || '')) break;
    }
    if (!left && !n) await env.BOT_KV.put('edit:v1:fin2', '1');
  }
  const items = Object.values(data)
    .filter(it => redo.includes(it.slug) || (it.published && now - Date.parse(it.published) < 20 * 3600e3 && Date.parse(it.published) <= now))
    .sort((a, b) => Date.parse(a.published) - Date.parse(b.published));
  const posted = [];
  // 23.11.2026 (решение Евгения): не две новости сразу — одна, следующая не раньше чем через 75 минут (задача ходит раз в 20 минут → 75–95 мин)
  // 14.12.2026 (Евгений: «в радиусе часа 3 сообщения, а потом 10 часов ничего»): 2 часа после ЛЮБОГО поста в канале —
  // своей новости (nlast), тизера экономики (eteaser-at), анонса эфира или ручного поста (chan:last, пишет webhook.js)
  // 20.12.2026 (Евгений): итог недели тоже пост (пишет chan:last), минимум час между любыми двумя постами.
  // Обычная новость днём ждёт 2 часа. С 19:00, чтобы не уехать в ночь, и важная (🚨 в заголовке или @значок: 🚨) ждут 1 час
  const hMad = Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Madrid', hour: 'numeric', hour12: false }).format(new Date(now)));
  const gapFor = it => (hMad >= 19 || /🚨/.test((it.title || '') + (it.emo || '')) ? 60 : 120) * 60e3;
  let lastAt = Math.max(...await Promise.all(['nlast', 'eteaser-at', 'chan:last'].map(async k => parseInt(await env.BOT_KV.get(k) || '0', 10))));
  for (const it of items) {
    const isRedo = redo.includes(it.slug);
    if (done >= PER_DAY && !isRedo) continue;
    if (await env.BOT_KV.get('news:' + it.slug)) continue;
    // 17.11.2026: ждём фото из Facebook (робот публикует в окно слота) — до 4 часов, потом без фото
    if (!isRedo && !it.img && now - Date.parse(it.published) < 4 * 3600e3) continue;
    if (!isRedo && now - lastAt < gapFor(it)) { posted.push('ждёт перерыв: ' + it.slug); continue; } // continue: важная не ждёт за обычной
    const url = `${SITE}/novosti/${it.slug}`;
    // 14.12.2026 (Евгений: «бредовая концовка»): «что делать» подходит не к каждой новости — нейтральная ссылка
    const link = `<a href="${url}">Читать полностью на сайте</a>`;
    // 14.12.2026: под новостью о смерти, гибели, трагедии рекламу услуг не ставим
    const sad = /умер|умерл|скончал|ушёл из жизни|ушел из жизни|ушла из жизни|погиб|траур|соболезн|прощани|трагеди|жертв|смерт(?!ност)/i.test(it.title + ' ' + (it.desc || '') + ' ' + (it.paras || []).map(p => p.join(' ')).join(' '));
    const was = await env.BOT_KV.get('adrota');
    let ad = pickAd(it.title + ' ' + (it.desc || ''), await env.BOT_KV.get('adlast'), was, false);
    if (!sad) ad = await livePrice(env, ad, was, 'nov');
    const svcAd = sad ? null : ad;
    const foot = '\n\n' + channelFoot(svcAd, 'nov', LINKS).replace(/<br\/>/g, '\n');
    let r;
    // 17.11.2026 (Евгений: «красивое название, как у Нестеренко»): rich-сообщение — крупный заголовок, фото, текст, ссылка
    const paras = [];
    let len = 0;
    for (const p of (it.paras || [])) { const t = p.join(' ').trim(); if (!t) continue; if ((len + t.length > 1000 || paras.length >= 4) && paras.length) break; paras.push(t); len += t.length; }
    // 17.11.2026 (Евгений выбрал вариант 1): фото 16:9 на всю ширину, крупный заголовок, пустая строка, текст
    let pic = it.img ? SITE + it.img : '';
    if (pic) { const wide = pic.replace('/novosti/img/', '/novosti/img-wide/'); if ((await fetch(wide, { method: 'HEAD' })).ok) pic = wide; }
    // 30.11.2026 (Евгений: «чтобы выкладывало всё как полагается»): «Мост в декабре» ушёл текстом — пост в 11:59, картинка на сайте с 12:00.
    // Фото обязательно: картинки ещё нет на сайте — не шлём, ждём следующий проход (20 мин). Через 4 часа без своей — общая og.jpg.
    if (pic && !(await fetch(pic, { method: 'HEAD', cf: { cacheTtl: 0 } })).ok) {
      if (!isRedo && now - Date.parse(it.published) < 4 * 3600e3) { posted.push('ждёт фото на сайте: ' + it.slug); continue; }
      pic = '';
    }
    if (!pic) pic = poolPic(data, it.slug) || SITE + '/og.jpg';
    const html = (pic ? `<img src="${pic}"/>` : '') + `<h2>${rubric(it)} ${esc(it.title)}</h2><p>\u00a0</p>` +
      `<p>${paras.map(esc).join('<br/><br/>')}<br/><br/>${READ_EMO} <b>${link}</b><br/><br/>${channelFoot(svcAd, 'nov', LINKS)}</p>`;
    r = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendRichMessage`, {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, rich_message: { html } }),
    })).json();
    if (!r.ok) posted.push('rich не вышел: ' + r.description);
    if (r.ok) {} else if (pic) {
      const head = `<b>${esc(it.title)}</b>\n\n`;
      const caption = head + esc(short(it.paras || [], 1000 - head.length - 70 - foot.length)) + '\n\n' + READ_EMO + ' <b>' + link + '</b>' + foot;
      r = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendPhoto`, {
        method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, photo: pic, caption, parse_mode: 'HTML' }),
      })).json();
    } else {
      const text = `<b>${esc(it.title)}</b>\n\n${esc(short(it.paras || []))}\n\n${READ_EMO} <b>${link}</b>${foot}`;
      r = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
        method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, text, parse_mode: 'HTML', link_preview_options: { is_disabled: true } }),
      })).json();
    }
    if (r.ok) { if (!sad) { await env.BOT_KV.put('adlast', ad[3]); await env.BOT_KV.put('adrota', String(ad[2])); await priceShown(env, ad, 'nov'); } if (!isRedo) { lastAt = now; await env.BOT_KV.put('nlast', String(now), { expirationTtl: 2 * 86400 }); } await env.BOT_KV.put('news:' + it.slug, day); await env.BOT_KV.put('msg:' + it.slug, String(r.result.message_id), { expirationTtl: 60 * 86400 }); if (!isRedo) done++; await env.BOT_KV.put('nday:' + day, String(done), { expirationTtl: 3 * 86400 }); posted.push(it.slug); }
    else posted.push('ошибка: ' + r.description);
  }
  // 20.12.2026 (Евгений): «Что важно на неделе» — воскресенье около 11:00 вместо списка всех новостей в 19:00.
  // Текст пишет робот новостей (слот nedelya, tools/novosti_robot.py) в sait/nedelya/_data.json. Нет текста на сегодня — поста нет. Проба: 27.12, 03.01, 10.01
  const wdMad = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Madrid', weekday: 'short' }).format(new Date(now));
  if (wdMad === 'Sun' && hMad >= 11 && hMad < 15 && now - lastAt >= 60 * 60e3 && !(await env.BOT_KV.get('week:' + day))) {
    const w = await fetch('https://raw.githubusercontent.com/kalmykov-montazh/montazh/main/sait/nedelya/_data.json?t=' + now, { cf: { cacheTtl: 0 } }).then(r => r.json()).catch(() => null);
    if (w && w.day === day) {
      const ad = pickAd(w.title, await env.BOT_KV.get('adlast'), await env.BOT_KV.get('adrota'), false);
      // 20.12.2026 (Евгений): фото сверху только горизонтальное 16:9, как у всех постов. Итог 20.12 ушёл с вертикальным и белыми полосами по бокам.
      // Берём копию из /novosti/img-wide/ (1200×675, её режет tools/novosti_build.py), нет её — пробуем другие фото архива
      let wpic = '';
      for (const cand of [w.img ? SITE + w.img : '', poolPic(data, 'week' + day), poolPic(data, 'week2' + day), poolPic(data, 'week3' + day)]) {
        if (!cand || !cand.includes('/novosti/img/')) continue;
        const wide = cand.replace('/novosti/img/', '/novosti/img-wide/');
        if ((await fetch(wide, { method: 'HEAD' })).ok) { wpic = wide; break; }
      }
      const html = nedelyaHtml(w, ad, wpic || SITE + '/og.jpg');
      const r = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendRichMessage`, {
        method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, rich_message: { html } }),
      })).json();
      if (r.ok) {
        await env.BOT_KV.put('week:' + day, '1', { expirationTtl: 8 * 86400 });
        await env.BOT_KV.put('chan:last', String(now), { expirationTtl: 3 * 86400 });
        await env.BOT_KV.put('adlast', ad[3]); await env.BOT_KV.put('adrota', String(ad[2]));
        posted.push('что важно на неделе');
      } else posted.push('неделя, ошибка: ' + r.description);
    } else posted.push('неделя: текста на сегодня нет');
  }
  return new Response(JSON.stringify({ day, done, posted, edits: editLog }), { headers: { 'content-type': 'application/json; charset=utf-8' } });
}
