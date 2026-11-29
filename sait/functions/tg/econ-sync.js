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
// Реклама по кругу (как в канале новостей): подходит по теме и не повторяет прошлую — по теме, иначе следующая из круга
const SVC = [
  [/ипотек|страхов|квартир|аренд|жиль|недвижим/, 'strahovka', '🛡 Страховка квартиры, здоровья, жизни — напишите специалисту'],
  [/налог|декларац|наследств|autónomo|автономо|irpf|hacienda|налогов|пособ|пенси|легализ/, 'yuristy', '⚖️ Бесплатная консультация юриста: налоги, ВНЖ, документы'],
  [/бензин|дизел|топлив|машин|авто|itv|dgt/, 'avto', '🚗 Аренда авто по Испании и Европе'],
  [/роуминг|мобильн|связь|интернет|esim/, 'simbye', '📲 eSIM −15% по промокоду KALMYKOV — интернет в поездке'],
  [/авиа|рейс|аэропорт|самол/, 'bilety', '✈️ Дешёвые авиабилеты из Испании'],
  [/турист|туризм|отел|путешеств|отпуск/, 'oteli', '🏨 Отели по всему миру'],
];
const ROTA = [
  ['strahovka', '🛡 Страховка квартиры, здоровья, жизни — напишите специалисту'],
  ['yuristy', '⚖️ Бесплатная консультация юриста: налоги, ВНЖ, документы'],
  ['simbye', '📲 eSIM −15% по промокоду KALMYKOV — интернет в поездке'],
  ['oteli', '🏨 Отели по всему миру'],
  ['avto', '🚗 Аренда авто по Испании и Европе'],
  ['bilety', '✈️ Дешёвые авиабилеты из Испании'],
];
function pickAd(it, last) {
  if (it.ad) { const r = ROTA.find(([k]) => k === it.ad); if (r) return r; }
  const t = (it.title + ' ' + (it.paras || []).join(' ')).toLowerCase();
  const m = SVC.find(([re]) => re.test(t));
  if (m && m[1] !== last) return [m[1], m[2]];
  const i = ROTA.findIndex(([k]) => k === last);
  return ROTA[(i + 1) % ROTA.length];
}
async function tg(env, method, body) {
  return (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body),
  })).json();
}
export async function onRequestGet({ env }) {
  if (!env.TG_TOKEN || !env.BOT_KV) return new Response('нет настроек', { status: 200 });
  const now = Date.now();
  const data = await (await fetch(RAW + 'ekonomika/_data.json?t=' + now, { cf: { cacheTtl: 0 } })).json().catch(() => []);
  const day = new Date(now + 3600e3).toISOString().slice(0, 10); // день по Испании (зима)
  let done = parseInt(await env.BOT_KV.get('eday:' + day) || '0', 10);
  const lastAt = parseInt(await env.BOT_KV.get('elast') || '0', 10);
  const log = [];
  // Очередь: самый старый неопубликованный пост за последние 2 суток
  const queue = data.filter(it => now - Date.parse(it.added) < 48 * 3600e3);
  let it = null;
  for (const x of queue) { if (!(await env.BOT_KV.get('econ:' + x.slug))) { it = x; break; } }
  if (!it) log.push('очередь пуста');
  else if (now - lastAt < GAP) log.push('ждёт перерыв: ' + it.slug);
  else if (done >= PER_DAY) log.push('дневной предохранитель');
  else {
    const ad = pickAd(it, await env.BOT_KV.get('eadlast'));
    const emo = it.srochno ? '🚨' : (it.emo || '💶');
    const pic = it.img ? RAW + it.img : '';
    const foot = `<a href="${SITE}/go/${ad[0]}?src=ek">${ad[1]}</a><br/>` +
      `📰 <a href="${NEWS_FROM_EK}">Новости и законы Испании — каждый день</a><br/>` +
      `🇪🇸 <a href="${SITE}">Всё для жизни в Испании — kalmykovgroup.com</a><br/>` +
      `🔹 <a href="https://t.me/ispaniya_ekonomika">Подписаться на канал</a>`;
    const html = (pic ? `<img src="${pic}"/>` : '') + `<h2>${emo} ${esc(it.title.toUpperCase())}</h2><p> </p>` +
      `<p>${(it.paras || []).map(md).join('<br/><br/>')}<br/><br/>${foot}</p>`;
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
      await env.BOT_KV.put('eadlast', ad[0]);
      await env.BOT_KV.put('eday:' + day, String(done + 1), { expirationTtl: 3 * 86400 });
      log.push('вышел: ' + it.slug);
      if (it.news && !(await env.BOT_KV.get('eteaser:' + day))) await env.BOT_KV.put('eteaser-wait', it.slug, { expirationTtl: 86400 });
    } else log.push('ошибка: ' + r.description);
  }
  // Тизер в канал новостей: не чаще 1 в день и не ближе 40 минут к последней новости того канала
  const wait = await env.BOT_KV.get('eteaser-wait');
  if (wait && env.NEWS_CHANNEL && !(await env.BOT_KV.get('eteaser:' + day))) {
    const nlast = parseInt(await env.BOT_KV.get('nlast') || '0', 10);
    const t = data.find(x => x.slug === wait);
    const mid = await env.BOT_KV.get('emsg:' + wait);
    // 29.11.2026 (Евгений): два анонса подряд — некрасиво. Тизер только если после прошлого тизера вышла хотя бы одна новость
    let tlast = parseInt(await env.BOT_KV.get('eteaser-at') || '0', 10);
    if (!tlast) { tlast = now; await env.BOT_KV.put('eteaser-at', String(now), { expirationTtl: 30 * 86400 }); } // первый запуск: ждём новость после правки
    if (!t) await env.BOT_KV.delete('eteaser-wait');
    else if (nlast <= tlast) log.push('тизер ждёт: после прошлого тизера ещё не было новости');
    else if (now - nlast < 40 * 60e3) log.push('тизер ждёт: рядом новость');
    else {
      const link = EK_FROM_NEWS; // 29.11.2026: пригласительная ссылка «Канал новостей» — видно, сколько подписалось из тизеров
      const teaser = t.teaser || (t.paras || [])[0] || '';
      const html = `<h2>💶 ${esc(t.title)}</h2><p>${md(teaser)}<br/><br/><b><a href="${link}">Подробно — в канале «Испания: экономика и цены»</a></b></p>`;
      let r = await tg(env, 'sendRichMessage', { chat_id: env.NEWS_CHANNEL, rich_message: { html } });
      if (!r.ok) r = await tg(env, 'sendMessage', { chat_id: env.NEWS_CHANNEL, parse_mode: 'HTML', link_preview_options: { is_disabled: true },
        text: `💶 <b>${esc(t.title)}</b>\n\n${md(teaser)}\n\n<b><a href="${link}">Подробно — в канале «Испания: экономика и цены»</a></b>` });
      if (r.ok) { await env.BOT_KV.put('eteaser:' + day, wait, { expirationTtl: 3 * 86400 }); await env.BOT_KV.put('eteaser-at', String(now), { expirationTtl: 30 * 86400 }); await env.BOT_KV.delete('eteaser-wait'); log.push('тизер в новости: ' + wait); }
      else log.push('тизер ошибка: ' + r.description);
    }
  }
  return new Response(JSON.stringify({ day, done, log }), { headers: { 'content-type': 'application/json; charset=utf-8' } });
}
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
// Реклама по кругу (как в канале новостей): подходит по теме и не повторяет прошлую — по теме, иначе следующая из круга
const SVC = [
  [/ипотек|страхов|квартир|аренд|жиль|недвижим/, 'strahovka', '🛡 Страховка квартиры, здоровья, жизни — напишите специалисту'],
  [/налог|декларац|наследств|autónomo|автономо|irpf|hacienda|налогов|пособ|пенси|легализ/, 'yuristy', '⚖️ Бесплатная консультация юриста: налоги, ВНЖ, документы'],
  [/бензин|дизел|топлив|машин|авто|itv|dgt/, 'avto', '🚗 Аренда авто по Испании и Европе'],
  [/роуминг|мобильн|связь|интернет|esim/, 'simbye', '📲 eSIM −15% по промокоду KALMYKOV — интернет в поездке'],
  [/авиа|рейс|аэропорт|самол/, 'bilety', '✈️ Дешёвые авиабилеты из Испании'],
  [/турист|туризм|отел|путешеств|отпуск/, 'oteli', '🏨 Отели по всему миру'],
];
const ROTA = [
  ['strahovka', '🛡 Страховка квартиры, здоровья, жизни — напишите специалисту'],
  ['yuristy', '⚖️ Бесплатная консультация юриста: налоги, ВНЖ, документы'],
  ['simbye', '📲 eSIM −15% по промокоду KALMYKOV — интернет в поездке'],
  ['oteli', '🏨 Отели по всему миру'],
  ['avto', '🚗 Аренда авто по Испании и Европе'],
  ['bilety', '✈️ Дешёвые авиабилеты из Испании'],
];
function pickAd(it, last) {
  if (it.ad) { const r = ROTA.find(([k]) => k === it.ad); if (r) return r; }
  const t = (it.title + ' ' + (it.paras || []).join(' ')).toLowerCase();
  const m = SVC.find(([re]) => re.test(t));
  if (m && m[1] !== last) return [m[1], m[2]];
  const i = ROTA.findIndex(([k]) => k === last);
  return ROTA[(i + 1) % ROTA.length];
}
async function tg(env, method, body) {
  return (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body),
  })).json();
}
export async function onRequestGet({ env }) {
  if (!env.TG_TOKEN || !env.BOT_KV) return new Response('нет настроек', { status: 200 });
  const now = Date.now();
  const data = await (await fetch(RAW + 'ekonomika/_data.json?t=' + now, { cf: { cacheTtl: 0 } })).json().catch(() => []);
  const day = new Date(now + 3600e3).toISOString().slice(0, 10); // день по Испании (зима)
  let done = parseInt(await env.BOT_KV.get('eday:' + day) || '0', 10);
  const lastAt = parseInt(await env.BOT_KV.get('elast') || '0', 10);
  const log = [];
  // Очередь: самый старый неопубликованный пост за последние 2 суток
  const queue = data.filter(it => now - Date.parse(it.added) < 48 * 3600e3);
  let it = null;
  for (const x of queue) { if (!(await env.BOT_KV.get('econ:' + x.slug))) { it = x; break; } }
  if (!it) log.push('очередь пуста');
  else if (now - lastAt < GAP) log.push('ждёт перерыв: ' + it.slug);
  else if (done >= PER_DAY) log.push('дневной предохранитель');
  else {
    const ad = pickAd(it, await env.BOT_KV.get('eadlast'));
    const emo = it.srochno ? '🚨' : (it.emo || '💶');
    const pic = it.img ? RAW + it.img : '';
    const foot = `<a href="${SITE}/go/${ad[0]}?src=ek">${ad[1]}</a><br/>` +
      `📰 <a href="${NEWS_FROM_EK}">Новости и законы Испании — каждый день</a><br/>` +
      `🇪🇸 <a href="${SITE}">Всё для жизни в Испании — kalmykovgroup.com</a><br/>` +
      `🔹 <a href="https://t.me/ispaniya_ekonomika">Подписаться на канал</a>`;
    const html = (pic ? `<img src="${pic}"/>` : '') + `<h2>${emo} ${esc(it.title.toUpperCase())}</h2><p> </p>` +
      `<p>${(it.paras || []).map(md).join('<br/><br/>')}<br/><br/>${foot}</p>`;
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
      await env.BOT_KV.put('eadlast', ad[0]);
      await env.BOT_KV.put('eday:' + day, String(done + 1), { expirationTtl: 3 * 86400 });
      log.push('вышел: ' + it.slug);
      if (it.news && !(await env.BOT_KV.get('eteaser:' + day))) await env.BOT_KV.put('eteaser-wait', it.slug, { expirationTtl: 86400 });
    } else log.push('ошибка: ' + r.description);
  }
  // Тизер в канал новостей: не чаще 1 в день и не ближе 40 минут к последней новости того канала
  const wait = await env.BOT_KV.get('eteaser-wait');
  if (wait && env.NEWS_CHANNEL && !(await env.BOT_KV.get('eteaser:' + day))) {
    const nlast = parseInt(await env.BOT_KV.get('nlast') || '0', 10);
    const t = data.find(x => x.slug === wait);
    const mid = await env.BOT_KV.get('emsg:' + wait);
    if (!t) await env.BOT_KV.delete('eteaser-wait');
    else if (now - nlast < 40 * 60e3) log.push('тизер ждёт: рядом новость');
    else {
      const link = EK_FROM_NEWS; // 29.11.2026: пригласительная ссылка «Канал новостей» — видно, сколько подписалось из тизеров
      const teaser = t.teaser || (t.paras || [])[0] || '';
      const html = `<h2>💶 ${esc(t.title)}</h2><p>${md(teaser)}<br/><br/><b><a href="${link}">Подробно — в канале «Испания: экономика и цены»</a></b></p>`;
      let r = await tg(env, 'sendRichMessage', { chat_id: env.NEWS_CHANNEL, rich_message: { html } });
      if (!r.ok) r = await tg(env, 'sendMessage', { chat_id: env.NEWS_CHANNEL, parse_mode: 'HTML', link_preview_options: { is_disabled: true },
        text: `💶 <b>${esc(t.title)}</b>\n\n${md(teaser)}\n\n<b><a href="${link}">Подробно — в канале «Испания: экономика и цены»</a></b>` });
      if (r.ok) { await env.BOT_KV.put('eteaser:' + day, wait, { expirationTtl: 3 * 86400 }); await env.BOT_KV.delete('eteaser-wait'); log.push('тизер в новости: ' + wait); }
      else log.push('тизер ошибка: ' + r.description);
    }
  }
  return new Response(JSON.stringify({ day, done, log }), { headers: { 'content-type': 'application/json; charset=utf-8' } });
}
