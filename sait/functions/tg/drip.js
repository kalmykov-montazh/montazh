// /tg/drip — прогрев людей в боте. Вызывает задача GitHub novosti-sait.yml каждые ~20 минут.
// Шлёт одно сообщение через 7 дней после первой шпаргалки про аренду (поле u.d7 ставит webhook.js).
// Решение Евгения 18.11.2026: через неделю — предложение разбора договора. Пишем только с 10:00 до 20:00 по Мадриду.
import { GUIDES, NEXT } from './webhook.js';
import { strogo, stop } from '../../_kg/strogo.js';
import { toUa } from '../../_kg/ua.js'; // 22.12.2026: кто пользуется ботом по-украински, получает и напоминания по-украински
import { srokiRun } from '../../_kg/sroki.js'; // 18.12.2026: напоминания «Мои сроки в Испании»
import { PAID, payUrl, promoOn, REMIND_CODE, minus20, PREVIEW } from '../../_kg/paid.js'; // 11.12.2026: напоминание тем, кто смотрел платный гайд
import { chainStep1, chainStep3, digestOffer, digestText, digestKeyboard, weekId } from '../../_kg/botplus.js'; // 03.12.2026: цепочка 1 и 3 день, новости недели
// 11.12.2026: смотрел платный гайд и не купил — через сутки одно сообщение. Включить VIEW_ON = true после «да» Евгения на текст
// 22.12.2026: цепочка 1 и 3 дня и воскресные подборки по-украински.
export const UA_ON = true; // «да» Евгения 22.12.2026 01:09
const VIEW_ON = true; // «да» Евгения 11.12.2026 21:50, со скидкой 20 % на 2 дня
const viewText = (p, disc) => `Добрый день! Вчера вы смотрели ${p.title}. Если хотите понять, подойдёт ли он именно вам, напишите сюда пару слов о своей ситуации, я отвечу лично.\n\n` +
  (disc ? `Если решите взять, для вас скидка 20 % на 2 дня, цена ${minus20(p.price)} вместо ${p.price}. Оплатить можно по кнопке ниже, файл придёт в этот чат сразу после оплаты`
        : `Оплатить можно по кнопке ниже, файл придёт в этот чат сразу после оплаты`);
// 11.12.2026: через 3 дня после покупки — пригодился ли гайд (ответ Евгению, хорошие отзывы ставим в описание)
const REVIEW_ON = true;
const reviewText = p => `Добрый день! Пару дней назад вы купили ${p.title}. Пригодился он вам?`;
const DAY7_ON = true; // «да» Евгения 18.11.2026 01:29
const TEXT7_ON = false; // 20.12.2026 (Евгений «да»): сообщение 7-го дня про разбор договора выключено. DAY7_ON не трогать, он останавливает весь прогрев
const TEXT7 = [
  'Добрый день! Неделю назад вы брали у меня чек-лист по аренде',
  'Если у вас на руках договор аренды, могу его посмотреть, даже если он давно подписан. Разберу по пунктам, где он расходится с законом и что попросить поменять у хозяина',
  'Письменный разбор вашего договора — 80 €. Разбор и сопровождение переписки с арендатором или арендодателем — от 150 €, срок обговариваем заранее. Пишите прямо сюда или в WhatsApp +34 624 916 605',
].join('\n\n');

const SRC = { site: 'сайт', ig: 'Instagram', fb: 'Facebook', tt: 'TikTok', yt: 'YouTube', th: 'Threads', nz: 'канал новостей', tg: 'Telegram', dm: 'личка', menu: 'меню бота' };
async function weekReport(env) {
  const since = Date.now() - 7 * 864e5, src = {}, vsrc = {}; let nu = 0, views = 0, cursor;
  do {
    const list = await env.BOT_KV.list({ prefix: 'u:', cursor });
    for (const k of list.keys) { const u = await env.BOT_KV.get(k.name, 'json'); if (!u) continue;
      if (u.first && Date.parse(u.first) > since) { nu++; const s = SRC[u.src] || u.src || 'без метки'; src[s] = (src[s] || 0) + 1; }
      if (u.vw && u.vw.at > since) { views++; const s = SRC[u.vw.src] || u.vw.src || 'без метки'; vsrc[s] = (vsrc[s] || 0) + 1; } }
    cursor = list.list_complete ? null : list.cursor;
  } while (cursor);
  const sl = await env.BOT_KV.list({ prefix: 'sale:' }); let n = 0, sum = 0; const by = {};
  for (const k of sl.keys) { const x = await env.BOT_KV.get(k.name, 'json'); if (!x || Date.parse(x.at) < since) continue;
    n++; sum += parseFloat(String(x.sum).replace(',', '.')) || 0; const t = PAID[x.key] ? PAID[x.key].title : x.key; by[t] = (by[t] || 0) + 1; }
  const fmt = o => Object.entries(o).sort((a, b) => b[1] - a[1]).map(([a, b]) => `${a} ${b}`).join(', ') || '—';
  return `📊 Бот за неделю\n\nНовых людей: ${nu} (${fmt(src)})\nСмотрели платные гайды: ${views} (${fmt(vsrc)})\nПокупок: ${n} на ${sum.toFixed(2).replace('.', ',')} €\n${fmt(by)}\n\nКто смотрел и не купил — команда /views`;
}

async function tg(env, method, body) {
  const r = await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body),
  });
  return r.json();
}

export async function onRequestGet({ env }) {
  if (!env.TG_TOKEN || !env.BOT_KV) return new Response('no env', { status: 500 });
  const h = Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Madrid', hour: 'numeric', hour12: false }).format(new Date()));
  if (!DAY7_ON) return new Response('day7 off');
  if (h < 10 || h >= 20) return new Response('quiet hours');
  // 23.12.2026: хранилище не пишет (например, кончился суточный лимит) — людям ничего не шлём, иначе одно и то же ушло бы им каждые 20 минут
  try { await strogo(env).put('probe:drip', String(Date.now()), { expirationTtl: 86400 }); } catch (e) { return stop(e); }
  try { await srokiRun(env, tg); } catch (e) { /* остальной прогрев идёт дальше */ }
  const now = Date.now(); let sent = 0, cursor;
  const wd = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Madrid', weekday: 'short' }).format(new Date());
  const wk = weekId(), admin = await env.BOT_KV.get('admin'), digestAll = (await env.BOT_KV.get('digest_on')) === '1';
  // 03.12.2026 (Евгений: «пару раз в месяц»): 1-е воскресенье месяца — 3 новости, 3-е воскресенье — полезное и предложение по теме человека
  const dom = Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Madrid', day: 'numeric' }).format(new Date()));
  const kind = (wd === 'Sun' && h >= 12) ? (dom <= 7 ? 'news' : (dom >= 15 && dom <= 21 ? 'offer' : '')) : '';
  const dgKey = digestAll ? wk : wk + ':p3'; // у превью своя метка: после правки текста Евгению приходит новое превью (сменить p3 на p4)
  const digest = kind === 'news' ? await digestText() : null, digestUa = kind === 'news' && UA_ON ? await digestText(true) : null;
  // 11.12.2026: понедельник после 10:00 — Евгению отчёт по воронке за неделю (один раз)
  if (wd === 'Mon' && admin && !(await env.BOT_KV.get('rep:' + wk))) {
    await env.BOT_KV.put('rep:' + wk, '1');
    try { await tg(env, 'sendMessage', { chat_id: admin, text: await weekReport(env) }); } catch (e) {}
  }
  do {
    const list = await env.BOT_KV.list({ prefix: 'u:', cursor });
    for (const k of list.keys) {
      try { // 28.12.2026: сломанная запись одного человека не останавливает рассылку всем
      const u = await env.BOT_KV.get(k.name, 'json');
      if (!u) continue;
      // 03.12.2026: цепочка — день 1 (следующая шпаргалка) и день 3 (предложение по теме)
      for (const [f, step] of [['c1', chainStep1], ['c3', chainStep3]]) {
        if ((u.ua && !UA_ON) || sent >= 25 || !u[f] || u[f + 'done'] || u[f] > now) continue;
        if (now - u[f] > 3 * 864e5) { u[f + 'done'] = 'просрочено'; await env.BOT_KV.put(k.name, JSON.stringify(u)); continue; }
        const msg = f === 'c1' ? chainStep1(u, GUIDES, NEXT) : chainStep3(u);
        if (!msg) { u[f + 'done'] = 'нечего'; await env.BOT_KV.put(k.name, JSON.stringify(u)); continue; }
        const rr = await tg(env, 'sendMessage', Object.assign({ chat_id: u.id }, u.ua ? toUa(msg) : msg));
        if (rr.ok && f === 'c3' && JSON.stringify(msg.reply_markup).includes('"sr:"')) u.srs = 1;
        u[f + 'done'] = rr.ok ? new Date().toISOString() : 'ошибка: ' + (rr.description || '');
        await env.BOT_KV.put(k.name, JSON.stringify(u));
        if (rr.ok) sent++;
      }
      // касание 2 раза в месяц (воскресенье после 12:00 по Мадриду): пока нет /digest_on — только превью Евгению
      if (kind && sent < 25 && !u.stop && u.dg !== dgKey && (digestAll || String(u.id) === admin)) {
        let msg = null;
        if (kind === 'news' && digest) msg = { text: digest, reply_markup: digestKeyboard(), disable_web_page_preview: true };
        if (kind === 'offer') {
          const o = digestOffer(new Date().toISOString().slice(0, 7));
          // «Мои сроки» не шлём тем, кто даты уже записал или получил это же сообщение на 3-й день
          const has = o && o.sroki && digestAll && (u.srs || await env.BOT_KV.get('sr:' + u.id));
          if (o && !has) { msg = o.msg; msg.reply_markup.inline_keyboard.push([{ text: '🔕 Не присылать подборки', callback_data: 'stop' }]); }
        }
        if (msg && u.ua && UA_ON) { if (kind === 'news' && digestUa) msg.text = digestUa; msg = toUa(msg); }
        if (msg) {
          if (!digestAll) msg.text = 'ПРЕВЬЮ (сейчас уходит только вам; всем — команда /digest_on)\n\n' + msg.text;
          const rr = await tg(env, 'sendMessage', Object.assign({ chat_id: u.id }, msg)); if (rr.ok) sent++;
        }
        u.dg = dgKey; await env.BOT_KV.put(k.name, JSON.stringify(u));
      }
      // 11.12.2026: напоминание через сутки тем, кто открыл платный гайд и не купил (один раз на человека и гайд)
      // 11.12.2026: отзыв через 3 дня после покупки, один раз на покупку
      if (REVIEW_ON && sent < 25 && u.bt && !u.stop) {
        let ch = false;
        for (const [bk, at] of Object.entries(u.bt)) {
          u.rv = u.rv || {};
          if (u.rv[bk] || !PAID[bk] || now - at < 3 * 864e5) continue;
          if (now - at > 10 * 864e5) { u.rv[bk] = 'просрочено'; ch = true; continue; }
          const rm = { chat_id: u.id, text: reviewText(PAID[bk]), reply_markup: { inline_keyboard: [[{ text: '👍 Да, пригодился', callback_data: 'rev:' + bk + ':y' }, { text: '🤔 Есть замечания', callback_data: 'rev:' + bk + ':n' }]] } }; const rr = await tg(env, 'sendMessage', u.ua ? toUa(rm) : rm);
          u.rv[bk] = rr.ok ? new Date().toISOString() : 'ошибка: ' + (rr.description || ''); ch = true; if (rr.ok) sent++;
        }
        if (ch) await env.BOT_KV.put(k.name, JSON.stringify(u));
      }
      if (VIEW_ON && sent < 25 && u.vw && !u.vwdone && !u.stop && PAID[u.vw.k] && !(u.bought || []).includes(u.vw.k) && now - u.vw.at > 864e5) {
        if (now - u.vw.at > 4 * 864e5) u.vwdone = 'просрочено';
        else { const p = PAID[u.vw.k], disc = !promoOn(p); const vm = { chat_id: u.id, text: viewText(p, disc), reply_markup: { inline_keyboard: [[{ text: `💳 Оплатить ${disc ? minus20(p.price) : p.price}`, url: payUrl(u.vw.k, u.id, disc ? REMIND_CODE : '') }]].concat(PREVIEW[u.vw.k] ? [[{ text: '📄 Посмотреть 3 страницы бесплатно', callback_data: 'prev:' + u.vw.k }]] : []) } }; const rr = await tg(env, 'sendMessage', u.ua ? toUa(vm) : vm);
          u.vwdone = rr.ok ? new Date().toISOString() : 'ошибка: ' + (rr.description || ''); if (rr.ok) sent++; }
        await env.BOT_KV.put(k.name, JSON.stringify(u));
      }
      if (u.d7 && !u.d7done && u.c3done && !String(u.c3done).startsWith('ошибка') && u.c3done !== 'просрочено') { u.d7done = 'заменён цепочкой 03.12'; await env.BOT_KV.put(k.name, JSON.stringify(u)); }
      if (!TEXT7_ON || !u.d7 || u.d7done || u.d7 > now) continue;
      if (now - u.d7 > 14 * 864e5) { u.d7done = 'просрочено'; await env.BOT_KV.put(k.name, JSON.stringify(u)); continue; }
      const r = await tg(env, 'sendMessage', { chat_id: u.id, text: TEXT7 });
      u.d7done = r.ok ? new Date().toISOString() : 'ошибка: ' + (r.description || '');
      await env.BOT_KV.put(k.name, JSON.stringify(u));
      if (r.ok) sent++;
      if (sent >= 25) break; // не больше 25 за проход
      } catch (e) { console.log('drip ' + k.name + ': ' + (e && e.message)); }
    }
    cursor = list.list_complete ? null : list.cursor;
  } while (cursor && sent < 25);
  return new Response('sent ' + sent);
}
