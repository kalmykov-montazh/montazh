import { pickAd, channelFoot, READ_EMO } from '../../_kg/ads.js';
import { strogo, stop, slomano, sFoto, zanovo } from '../../_kg/strogo.js';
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
  ['⚠️', /штраф|мошен|провер|предупрежд|непогод|ливн|alerta|наводн|осторожн/],
  ['🏠', /аренд|квартир|жиль|окупас|ипотек|хозяин|жилец|недвижим/],
  ['📜', /внж|\bnie\b|\btie\b|закон|документ|миграц|легализ|паспорт|декрет|указ|прописк|empadron/],
  ['✈️', /рейс|самол[её]т|аэропорт|авиа/],
  ['🚆', /поезд|железн|электрич|автобус|забаст|транспорт|renfe|метро|трамва/],
  ['💶', /цен[аыу]|налог|пособ|зарплат|подорож|деньг|пенси|€|евро\b|ипц|инфляц/],
];
// 24.12.2026: мигалку 🚨 по словам не ставим. Слово «сегодня» есть почти в каждой новости, и за 2 недели 🚨 вышла у 18 новостей из 46,
// а правило — не чаще раза в день и только у сильных. Теперь 🚨 только та, что автор поставил сам (в шапке или строкой «@значок:»)
export const rubric = it => it.emo || (RUBRICS.find(([, re]) => re.test((it.title + ' ' + (it.desc || '')).toLowerCase())) || ['🇪🇸'])[0];
// 05.12.2026 (Евгений: «вместо фотографии идёт моя фотография… везде ставь какую-то из фотоархива»):
// своей картинки нет — берём фото из архива (картинки прошлых новостей сайта, это фото из нашего архива), а не og.jpg с портретом
const shir = u => u.replace('/novosti/img/', '/novosti/img-wide/'); // горизонтальная копия 1200×675, режет tools/novosti_build.py
// 24.12.2026: вид заголовка в канале. Дату «23 декабря:» убираем (Telegram сам показывает день, и она была не у всех), первая буква большая.
// Вместо заголовка целый абзац (21.12, перец из El Corte Inglés) — заголовок первое предложение, остальное уходит в текст
export function vid(it) {
  const tg = it.extra && it.extra.tg; // 26.12.2026: Евгений утвердил отдельный текст для канала («@телеграм:» в файле «Новости сайт»), он идёт целиком
  if (tg && tg.length > 1) return { ...it, title: tg[0], paras: tg.slice(1).map(x => [x]), svoy: true };
  let t = String(it.title || '').trim().replace(/^\d{1,2}\s+(января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)\s*:\s*/i, ''), paras = it.paras || [];
  const m = t.length > 110 && t.match(/^(.{25,140}?[^\s.!?]{3,})[.!?]\s+([А-ЯЁA-Z«].*)$/s);
  if (m) { t = m[1]; paras = [[m[2]], ...paras]; }
  return { ...it, title: t.charAt(0).toUpperCase() + t.slice(1), paras };
}
function poolPic(data, seed) {
  // 24.12.2026 (Евгений): отсюда уходили ВЕРТИКАЛЬНЫЕ оригиналы, и по бокам были пустые полосы. Берём только горизонтальные копии img-wide.
  // Мост 4 декабря не берём: на этом фото надпись с датой
  const pool = Object.values(data).filter(x => x.img && !x.img.includes('s-15-00-nachinaetsya-most')).map(x => shir(x.img));
  if (!pool.length) return '';
  let h = 0; for (const ch of String(seed)) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return SITE + pool[h % pool.length];
}
// 31.12.2026: в канал шли первые 3–4 абзаца, и «С 1 января… бензин подорожает» вышла без слова о бензине. Свой текст для канала (@телеграм) идёт целиком.
// Без него берём начало и добавляем абзац по каждой теме из заголовка, до которой начало не дошло (не больше 2)
const TEMY = [/бензин|дизел|топлив/i, /пенси/i, /зарплат/i, /электрич|(^|[^а-яё])свет/i, /(^|[^а-яё])газ/i, /аренд/i, /ипотек/i, /внж|вид\S* на жительство/i, /налог/i, /штраф/i, /пособи/i, /ндс/i, /метро/i, /поезд|электричк/i, /рейс|самол[её]т/i, /страхов/i];
export function vyborka(it) {
  const vse = (it.paras || []).map(p => p.join(' ').trim()).filter(Boolean);
  if (it.svoy) return vse;
  const vzyal = []; let len = 0;
  for (let i = 0; i < vse.length; i++) { if ((len + vse[i].length > 1000 || vzyal.length >= 4) && vzyal.length) break; vzyal.push(i); len += vse[i].length; }
  let esche = 2;
  for (const re of TEMY) if (esche && re.test(it.title || '') && !vzyal.some(i => re.test(vse[i]))) { const i = vse.findIndex(x => re.test(x)); if (i >= 0) { vzyal.push(i); esche--; } }
  return vzyal.sort((a, b) => a - b).map(i => vse[i]);
}
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// 02.12.2026 (решение Евгения): реклама под новостью — сначала по теме, иначе по большому кругу. Список и темы — sait/_kg/ads.js
// (раньше здесь были SVC и ROTA: 22.11 по теме, 23.11 по кругу, 26.11 юристы, 02.12 убраны автобусы)
// 20.12.2026 (Евгений): одна строка вместо трёх
const LINKS = [['Новости', 'https://t.me/ispaniya_zakony'], ['Экономика', 'https://t.me/+_I_NsC6SU4U3NDVk'], ['Сайт', SITE]];
// Вид воскресного поста: сначала даты впереди, потом 3 главные новости, низ как у всех
// 24.12.2026 (Евгений, совещание GPT и Muse): перед низом строка с просьбой переслать. Её пишет робот (pereshli в sait/nedelya/_data.json), нет — общая
export const PERESHLI = 'Перешлите этот пост знакомым в Испании, чтобы у них тоже был план на неделю';
export function nedelyaHtml(w, ad, pic) {
  const li = x => `<li>${x}</li>`;
  return `<img src="${pic}"/><h2>🗓 ${esc(w.title)}</h2><p>\u00a0</p><p><b>📅 Что впереди</b></p><ul>` +
    w.budet.map(x => li(`<b>${esc(x.d)}.</b> ${esc(x.t)}`)).join('') + '</ul><p><b>📌 Что было важного</b></p><ul>' +
    w.bylo.map(x => li(`${esc(x.t)} <a href="${SITE}/novosti/${x.slug}?src=nov">Подробнее</a>`)).join('') +
    `</ul><p>📨 <b>${esc(String(w.pereshli || PERESHLI).trim().replace(/\.$/, ''))}</b></p><p>${READ_EMO} <b><a href="${SITE}/novosti/?src=nov">Читать все новости на сайте</a></b><br/><br/>${channelFoot(ad, 'nov', LINKS)}</p>`;
}
export async function onRequestGet(ctx) { try { return await run(ctx); } catch (e) { return stop(e); } }
async function run({ env }) {
  if (!env.TG_TOKEN || !env.NEWS_CHANNEL || !env.BOT_KV) return new Response('нет настроек', { status: 200 });
  const data = await (await fetch(`${SITE}/novosti/_data.json`, { cf: { cacheTtl: 0 } })).json();
  const KV = strogo(env); // отметки «вышло»: сбой хранилища останавливает публикацию
  const now = Date.now();
  const day = new Date(now + 3600e3).toISOString().slice(0, 10); // день по Испании (зима)
  let done = parseInt(await KV.get('nday:' + day) || '0', 10);
  // Перевыложить вручную: в Cloudflare KV (kalmykov-bot) ключ «redo» = слаги через запятую. Выкладывает их сейчас, ключ стирает (17.11.2026)
  // Сменить аватар канала: ключ KV «setphoto» = адрес картинки на сайте (17.11.2026)
  const ph = await env.BOT_KV.get('setphoto');
  if (ph) {
    await env.BOT_KV.delete('setphoto');
    const blob = await (await fetch(ph)).blob();
    const fd = new FormData(); fd.append('chat_id', env.NEWS_CHANNEL); fd.append('photo', blob, 'logo.jpg');
    const rr = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/setChatPhoto`, { method: 'POST', body: fd })).json();
    await env.BOT_KV.put('setphoto-result', JSON.stringify(rr), { expirationTtl: 86400 });
  }
  const redo = ((await env.BOT_KV.get('redo')) || '').split(',').map(x => x.trim()).filter(Boolean);
  // 23.12.2026: разовые переделки ноября и декабря («всё перевыложить», Марагаль, удаление дублей, правка концовок) убраны.
  // Они сработали, а при сбое хранилища могли удалить и заново выложить весь канал. Разовые команды после работы удалять из кода
  if (redo.length) {
    await env.BOT_KV.delete('redo');
    for (const sl of redo) {
      await env.BOT_KV.delete('news:' + sl);
      const old = await env.BOT_KV.get('msg:' + sl);
      if (old) await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/deleteMessage`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, message_id: Number(old) }) });
    }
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
  let lastAt = Math.max(...await Promise.all(['nlast', 'eteaser-at', 'chan:last'].map(async k => parseInt(await KV.get(k) || '0', 10))));
  for (const it0 of items) {
    const it = vid(it0);
    const isRedo = redo.includes(it.slug);
    if (done >= PER_DAY && !isRedo) continue;
    if (await KV.get('news:' + it.slug)) continue;
    const bad = slomano(it.title, it.paras); if (bad) { posted.push('сломана, не выпускаю: ' + it.slug + ' (' + bad + ')'); continue; }
    // 17.11.2026: ждём фото из Facebook (робот публикует в окно слота) — до 4 часов, потом без фото
    if (!isRedo && !it.img && now - Date.parse(it.published) < 4 * 3600e3) continue;
    if (!isRedo && now - lastAt < gapFor(it)) { posted.push('ждёт перерыв: ' + it.slug); continue; } // continue: важная не ждёт за обычной
    // 24.12.2026: ночью (0:00–8:00) обычная новость ждёт утра. 23.12 «Автономы» вышла в 1:53. Сильная (🚨) выходит в любое время
    if (!isRedo && hMad % 24 < 8 && !/🚨/.test((it.title || '') + (it.emo || ''))) { posted.push('ждёт утра: ' + it.slug); continue; }
    const url = `${SITE}/novosti/${it.slug}`;
    // 14.12.2026 (Евгений: «бредовая концовка»): «что делать» подходит не к каждой новости — нейтральная ссылка
    const link = `<a href="${url}?src=nov">Читать полностью на сайте</a>`;
    // 14.12.2026: под новостью о смерти, гибели, трагедии рекламу услуг не ставим
    const sad = /умер|умерл|скончал|ушёл из жизни|ушел из жизни|ушла из жизни|погиб|траур|соболезн|прощани|трагеди|жертв|смерт(?!ност)/i.test(it.title + ' ' + (it.desc || '') + ' ' + (it.paras || []).map(p => p.join(' ')).join(' '));
    const was = await env.BOT_KV.get('adrota');
    let ad = pickAd(it.title + ' ' + (it.desc || ''), await env.BOT_KV.get('adlast'), was, false);
    if (!sad) ad = await livePrice(env, ad, was, 'nov');
    const svcAd = sad ? null : ad;
    const foot = '\n\n' + channelFoot(svcAd, 'nov', LINKS).replace(/<br\/>/g, '\n');
    let r;
    // 17.11.2026 (Евгений: «красивое название, как у Нестеренко»): rich-сообщение — крупный заголовок, фото, текст, ссылка
    const paras = vyborka(it);
    // 17.11.2026 (Евгений выбрал вариант 1): фото 16:9 на всю ширину, крупный заголовок, пустая строка, текст
    // 24.12.2026: только горизонтальная копия. Её нет — ждём или берём горизонтальную из архива, вертикальный оригинал не ставим никогда
    let pic = it.img ? SITE + shir(it.img) : '';
    // 30.11.2026 (Евгений: «чтобы выкладывало всё как полагается»): «Мост в декабре» ушёл текстом — пост в 11:59, картинка на сайте с 12:00.
    // Фото обязательно: картинки ещё нет на сайте — не шлём, ждём следующий проход (20 мин). Через 4 часа без своей — общая og.jpg.
    if (pic && !(await fetch(pic, { method: 'HEAD', cf: { cacheTtl: 0 } })).ok) {
      if (!isRedo && now - Date.parse(it.published) < 4 * 3600e3) { posted.push('ждёт фото на сайте: ' + it.slug); continue; }
      pic = '';
    }
    if (!pic) pic = poolPic(data, it.slug) || SITE + '/og.jpg';
    const pics = [pic, zanovo(pic), poolPic(data, it.slug + '2')];
    const htmlS = p => `<img src="${p}"/><h2>${rubric(it)} ${esc(it.title)}</h2><p>\u00a0</p>` +
      `<p>${paras.map(esc).join('<br/><br/>')}<br/><br/>${READ_EMO} <b>${link}</b><br/><br/>${channelFoot(svcAd, 'nov', LINKS)}</p>`;
    await KV.put('news:' + it.slug, 'идёт'); // отметка до отправки: не записалась — не публикуем
    const tgs = (m, b) => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${m}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, ...b }) }).then(x => x.json());
    r = await sFoto(p => tgs('sendRichMessage', { rich_message: { html: htmlS(p) } }), pics);
    if (!r.ok) { // запасной вид тоже только с фото. Не вышло и так — новость ждёт следующего захода
      posted.push('rich не вышел: ' + r.err.join(' | '));
      const head = `<b>${esc(it.title)}</b>\n\n`;
      const caption = head + esc(short(it.paras || [], 1000 - head.length - 70 - foot.length)) + '\n\n' + READ_EMO + ' <b>' + link + '</b>' + foot;
      r = await sFoto(p => tgs('sendPhoto', { photo: p, caption, parse_mode: 'HTML' }), [pics[2], pics[0]]);
    }
    if (r.ok) { if (!sad) { await env.BOT_KV.put('adlast', ad[3]); await env.BOT_KV.put('adrota', String(ad[2])); await priceShown(env, ad, 'nov'); } if (!isRedo) { lastAt = now; await env.BOT_KV.put('nlast', String(now), { expirationTtl: 2 * 86400 }); } await env.BOT_KV.put('news:' + it.slug, day); await env.BOT_KV.put('msg:' + it.slug, String(r.result.message_id), { expirationTtl: 60 * 86400 }); if (!isRedo) done++; await env.BOT_KV.put('nday:' + day, String(done), { expirationTtl: 3 * 86400 }); posted.push(it.slug); }
    else { await env.BOT_KV.delete('news:' + it.slug); posted.push('ошибка: ' + r.description); }
  }
  // 20.12.2026 (Евгений): «Что важно на неделе» — воскресенье около 11:00 вместо списка всех новостей в 19:00.
  // Текст пишет робот новостей (слот nedelya, tools/novosti_robot.py) в sait/nedelya/_data.json. Нет текста на сегодня — поста нет. Проба: 27.12, 03.01, 10.01
  const wdMad = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Madrid', weekday: 'short' }).format(new Date(now));
  if (wdMad === 'Sun' && hMad >= 11 && hMad < 15 && now - lastAt >= 60 * 60e3 && !(await KV.get('week:' + day))) {
    const w = await fetch('https://raw.githubusercontent.com/kalmykov-montazh/montazh/main/sait/nedelya/_data.json?t=' + now, { cf: { cacheTtl: 0 } }).then(r => r.json()).catch(() => null);
    if (w && w.day === day) {
      const ad = pickAd(w.title, await env.BOT_KV.get('adlast'), await env.BOT_KV.get('adrota'), false);
      // 20.12.2026 (Евгений): фото сверху только горизонтальное 16:9, как у всех постов. Итог 20.12 ушёл с вертикальным и белыми полосами по бокам.
      // Берём копию из /novosti/img-wide/ (1200×675, её режет tools/novosti_build.py), нет её — пробуем другие фото архива
      let wpic = '';
      for (const cand of [w.img ? SITE + w.img : '', poolPic(data, 'week' + day), poolPic(data, 'week2' + day), poolPic(data, 'week3' + day)]) {
        if (!cand) continue;
        const wide = shir(cand);
        if ((await fetch(wide, { method: 'HEAD' })).ok) { wpic = wide; break; }
      }
      wpic = wpic || SITE + '/og.jpg';
      await KV.put('week:' + day, 'идёт', { expirationTtl: 8 * 86400 });
      const r = await sFoto(p => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendRichMessage`, {
        method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, rich_message: { html: nedelyaHtml(w, ad, p) } }),
      }).then(x => x.json()), [wpic, zanovo(wpic), poolPic(data, 'week4' + day)]);
      if (r.ok) {
        await env.BOT_KV.put('week:' + day, '1', { expirationTtl: 8 * 86400 });
        await env.BOT_KV.put('chan:last', String(now), { expirationTtl: 3 * 86400 });
        await env.BOT_KV.put('adlast', ad[3]); await env.BOT_KV.put('adrota', String(ad[2]));
        posted.push('что важно на неделе');
        // 24.12.2026 (Евгений): пост недели висит в закрепе до следующего воскресенья, прошлый пост недели снимаем с закрепа (другие закрепы не трогаем)
        try {
          const tg = (m, b) => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${m}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: env.NEWS_CHANNEL, ...b }) }).then(x => x.json());
          const prev = await env.BOT_KV.get('week:pin'), id = r.result && r.result.message_id;
          if (id && (await tg('pinChatMessage', { message_id: id, disable_notification: true })).ok) {
            await env.BOT_KV.put('week:pin', String(id), { expirationTtl: 30 * 86400 });
            if (prev && prev !== String(id)) await tg('unpinChatMessage', { message_id: Number(prev) });
          } else posted.push('закреп не вышел');
        } catch (e) { posted.push('закреп: ' + e.message); }
      } else { await env.BOT_KV.delete('week:' + day); posted.push('неделя, ошибка: ' + r.description); }
    } else posted.push('неделя: текста на сегодня нет');
  }
  return new Response(JSON.stringify({ day, done, posted }), { headers: { 'content-type': 'application/json; charset=utf-8' } });
}
