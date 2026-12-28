// /p/yuristy-zayavka — форма заявки юристам (Алина, ProSpain), 03.12.2026.
// Решение Евгения 03.12.2026 00:41: в блоке юристов большая кнопка «Получить бесплатную консультацию» → форма /yuristy/zayavka/,
// под ней строка «или написать сразу в WhatsApp». Поля: имя и фамилия*, телефон*, где ответить* (WhatsApp / Telegram + ник),
// вопрос кнопками, почта (необязательно), комментарий (необязательно), согласие. Звонок — добавить, если Алина скажет, что перезванивает.
// Заявка: номер ЮР-N (общий счётчик lead:yuristy с кнопками) → строка в таблицу «Заявки — Юристы (Алина, ProSpain)» → карточка Алине в бот + копия админу.
// Почту Алине не шлём (решение 03.12.2026: ей хватит Telegram). Клиент связку с Kalmykov Group не видит.
// Имя, начинающееся с «ТЕСТ», — проба: без номера, без таблицы, карточка только админу.
// Лежит в /p/, потому что NetX передаёт на Cloudflare только /p/, /go/, /tg/.
import { PARTNERS, nomer, kartochka, NE_DOSHLO, NE_V_TABLICE } from '../../_kg/partners.js';

const HOW = ['WhatsApp', 'Telegram'];
const TOPICS = ['ВНЖ и модификация защиты', 'Аутономо и налоги', 'Покупка жилья', 'Открыть компанию', 'Наследство', 'Другое',
  'ВНЖ і модифікація захисту', 'Автономо і податки', 'Купівля житла', 'Відкрити компанію', 'Спадщина', 'Інше'];
const line = (s, n) => String(s || '').replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);

export async function onRequestPost({ request, env, waitUntil }) {
  const json = (o, st = 200) => new Response(JSON.stringify(o), { status: st, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
  let d = {};
  try { d = await request.json(); } catch (e) { return json({ error: 'bad' }, 400); }
  if (d.website) return json({ ok: true }); // ловушка для роботов
  const name = line(d.name, 80);
  const mail = line(d.mail, 120).toLowerCase();
  const phone = String(d.phone || '').replace(/[^0-9+]/g, '').slice(0, 20);
  const how = HOW.includes(d.how) ? d.how : '';
  const tgu = String(d.tgu || '').replace(/^@/, '').replace(/[^a-zA-Z0-9_]/g, '').slice(0, 40);
  const topic = TOPICS.includes(d.topic) ? d.topic : '';
  const note = String(d.note || '').replace(/\r/g, '').trim().slice(0, 1500);
  const src = String(d.src || 'site').replace(/[^a-z0-9]/gi, '').slice(0, 20) || 'site';
  const lang = ['ua', 'en', 'es'].includes(d.lang) ? d.lang : 'ru';
  if (name.length < 2 || phone.replace(/\D/g, '').length < 8 || !how || !d.ok || (how === 'Telegram' && tgu.length < 3)
      || (mail && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail))) return json({ error: 'fields' }, 400);

  const test = /^тест/i.test(name);
  const { num, povtor } = await nomer(env, 'yuristy', [phone, mail, '@' + tgu], test);
  const howFull = how + (how === 'Telegram' ? ' @' + tgu : '');
  const client = [name, phone, mail].filter(Boolean).join(', ');
  const p = PARTNERS.yuristy;

  const log = test ? Promise.resolve(true) : (() => {
    const b = new URLSearchParams();
    b.set('entry.' + p.e.num, num); b.set('entry.' + p.e.ch, 'Форма → ' + howFull);
    b.set('entry.' + p.e.topic, (topic || 'юристы') + (note ? ' — ' + line(note, 600) : ''));
    b.set('entry.' + p.e.client, client); b.set('entry.' + p.e.src, lang === 'ru' ? src : src + '-' + lang);
    return fetch(`https://docs.google.com/forms/d/e/${p.form}/formResponse`, { method: 'POST', body: b }).then(r => r.ok).catch(() => false);
  })();

  const card = kartochka(povtor, num, `🆕 Заявка ${num} от Kalmykov Group\nТема: юристы${topic ? ' — ' + topic : ''}${lang === 'ru' ? '' : '\nЯзык клиента: ' + lang.toUpperCase()}\nИмя: ${name}\nТелефон: ${phone}${mail ? '\nПочта: ' + mail : ''}\nГде ответить: ${howFull}${note ? '\nСитуация: ' + note : ''}\nКлиент оставил заявку на сайте и ждёт ответа`);
  const kb = [[{ text: 'WhatsApp', url: 'https://wa.me/' + phone.replace(/\D/g, '') }]];
  if (tgu) kb[0].push({ text: 'Telegram', url: 'https://t.me/' + tgu });
  const send = (chat, text) => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text, reply_markup: { inline_keyboard: kb } }),
  }).then(r => r.ok).catch(() => false);
  const notify = (async () => {
    const inTab = await log;
    if (!env.TG_TOKEN || !env.BOT_KV) return;
    const pchat = test ? null : await env.BOT_KV.get('pchat3:yuristy');
    const got = pchat ? await send(pchat, card) : false;
    const admin = await env.BOT_KV.get('admin');
    if (admin) await send(admin, card + (test ? '\n(проба — Алине не ушло, в таблицу не записано)' : pchat ? (got ? '' : NE_DOSHLO) : '\n⚠️ Алина ещё не подключена к боту') + (inTab ? '' : NE_V_TABLICE));
  })();
  if (typeof waitUntil === 'function') waitUntil(notify); else await notify;
  return json({ ok: true });
}
