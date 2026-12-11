// /tg/drip — прогрев людей в боте. Вызывает задача GitHub novosti-sait.yml каждые ~20 минут.
// Шлёт одно сообщение через 7 дней после первой шпаргалки про аренду (поле u.d7 ставит webhook.js).
// Решение Евгения 18.11.2026: через неделю — предложение разбора договора. Пишем только с 10:00 до 20:00 по Мадриду.
import { GUIDES, NEXT } from './webhook.js';
import { PAID, payUrl } from '../../_kg/paid.js'; // 11.12.2026: напоминание тем, кто смотрел платный гайд
import { chainStep1, chainStep3, digestText, digestKeyboard, weekId } from '../../_kg/botplus.js'; // 03.12.2026: цепочка 1 и 3 день, новости недели
// 11.12.2026: смотрел платный гайд и не купил — через сутки одно сообщение. Включить VIEW_ON = true после «да» Евгения на текст
const VIEW_ON = false;
const viewText = p => `Добрый день! Вчера вы смотрели ${p.title}. Если хотите понять, подойдёт ли он именно вам, напишите сюда пару слов о своей ситуации, я отвечу лично.\n\nОплатить можно по кнопке ниже, файл придёт в этот чат сразу после оплаты`;
const DAY7_ON = true; // «да» Евгения 18.11.2026 01:29
const TEXT7 = [
  'Добрый день! Неделю назад вы брали у меня чек-лист по аренде',
  'Если уже нашли квартиру или вот-вот подписываете договор, могу посмотреть его до подписи: разберу по пунктам, где он расходится с законом и что попросить поменять у хозяина',
  'Письменный разбор вашего договора — 50 €. Разбор и сопровождение переписки с арендатором или арендодателем — 100 €, срок обговариваем заранее. Пишите прямо сюда или в WhatsApp +34 624 916 605',
].join('\n\n');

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
  const now = Date.now(); let sent = 0, cursor;
  const wd = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Madrid', weekday: 'short' }).format(new Date());
  const wk = weekId(), admin = await env.BOT_KV.get('admin'), digestAll = (await env.BOT_KV.get('digest_on')) === '1';
  // 03.12.2026 (Евгений: «пару раз в месяц»): 1-е воскресенье месяца — 3 новости, 3-е воскресенье — полезное и предложение по теме человека
  const dom = Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Madrid', day: 'numeric' }).format(new Date()));
  const kind = (wd === 'Sun' && h >= 12) ? (dom <= 7 ? 'news' : (dom >= 15 && dom <= 21 ? 'offer' : '')) : '';
  const digest = kind === 'news' ? await digestText() : null;
  do {
    const list = await env.BOT_KV.list({ prefix: 'u:', cursor });
    for (const k of list.keys) {
      const u = await env.BOT_KV.get(k.name, 'json');
      if (!u) continue;
      // 03.12.2026: цепочка — день 1 (следующая шпаргалка) и день 3 (предложение по теме)
      for (const [f, step] of [['c1', chainStep1], ['c3', chainStep3]]) {
        if (sent >= 25 || !u[f] || u[f + 'done'] || u[f] > now) continue;
        if (now - u[f] > 3 * 864e5) { u[f + 'done'] = 'просрочено'; await env.BOT_KV.put(k.name, JSON.stringify(u)); continue; }
        const msg = f === 'c1' ? chainStep1(u, GUIDES, NEXT) : chainStep3(u);
        if (!msg) { u[f + 'done'] = 'нечего'; await env.BOT_KV.put(k.name, JSON.stringify(u)); continue; }
        const rr = await tg(env, 'sendMessage', Object.assign({ chat_id: u.id }, msg));
        u[f + 'done'] = rr.ok ? new Date().toISOString() : 'ошибка: ' + (rr.description || '');
        await env.BOT_KV.put(k.name, JSON.stringify(u));
        if (rr.ok) sent++;
      }
      // касание 2 раза в месяц (воскресенье после 12:00 по Мадриду): пока нет /digest_on — только превью Евгению
      if (kind && sent < 25 && !u.stop && u.dg !== wk && (digestAll || String(u.id) === admin)) {
        let msg = null;
        if (kind === 'news' && digest) msg = { text: digest, reply_markup: digestKeyboard(), disable_web_page_preview: true };
        if (kind === 'offer') { msg = chainStep3(u); msg.text = msg.text.replace('Добрый день! ', 'Добрый день! Пара полезных вещей на этот месяц. '); msg.reply_markup.inline_keyboard.push([{ text: '🔕 Не присылать подборки', callback_data: 'stop' }]); }
        if (msg) {
          if (!digestAll) msg.text = 'ПРЕВЬЮ (сейчас уходит только вам; всем — команда /digest_on)\n\n' + msg.text;
          const rr = await tg(env, 'sendMessage', Object.assign({ chat_id: u.id }, msg)); if (rr.ok) sent++;
        }
        u.dg = wk; await env.BOT_KV.put(k.name, JSON.stringify(u));
      }
      // 11.12.2026: напоминание через сутки тем, кто открыл платный гайд и не купил (один раз на человека и гайд)
      if (VIEW_ON && sent < 25 && u.vw && !u.vwdone && !u.stop && PAID[u.vw.k] && !(u.bought || []).includes(u.vw.k) && now - u.vw.at > 864e5) {
        if (now - u.vw.at > 4 * 864e5) u.vwdone = 'просрочено';
        else { const p = PAID[u.vw.k]; const rr = await tg(env, 'sendMessage', { chat_id: u.id, text: viewText(p), reply_markup: { inline_keyboard: [[{ text: `💳 Оплатить ${p.price}`, url: payUrl(u.vw.k, u.id) }]] } });
          u.vwdone = rr.ok ? new Date().toISOString() : 'ошибка: ' + (rr.description || ''); if (rr.ok) sent++; }
        await env.BOT_KV.put(k.name, JSON.stringify(u));
      }
      if (u.d7 && !u.d7done && u.c3done && !String(u.c3done).startsWith('ошибка') && u.c3done !== 'просрочено') { u.d7done = 'заменён цепочкой 03.12'; await env.BOT_KV.put(k.name, JSON.stringify(u)); }
      if (!u.d7 || u.d7done || u.d7 > now) continue;
      if (now - u.d7 > 14 * 864e5) { u.d7done = 'просрочено'; await env.BOT_KV.put(k.name, JSON.stringify(u)); continue; }
      const r = await tg(env, 'sendMessage', { chat_id: u.id, text: TEXT7 });
      u.d7done = r.ok ? new Date().toISOString() : 'ошибка: ' + (r.description || '');
      await env.BOT_KV.put(k.name, JSON.stringify(u));
      if (r.ok) sent++;
      if (sent >= 25) break; // не больше 25 за проход
    }
    cursor = list.list_complete ? null : list.cursor;
  } while (cursor && sent < 25);
  return new Response('sent ' + sent);
}
