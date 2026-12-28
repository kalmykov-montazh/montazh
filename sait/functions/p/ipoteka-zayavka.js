// /p/ipoteka-zayavka — форма заявки по ипотеке (Максим Жосан, Harbor One), 02.12.2026.
// Поля как у Максима на harborone.es: имя, почта, телефон с кодом, как связаться (звонок / email / WhatsApp / Telegram),
// ник Telegram, этап покупки, доп. информация, согласие. Решение Евгения 02.12.2026 23:20: «плюс-минус как он просит».
// Заявка: номер ИП-N → строка в таблицу «Заявки — Ипотека (Максим)» (Google-форма) → карточка Максиму в бот + копия админу.
// Лежит в /p/, потому что сайт на NetX передаёт на Cloudflare только /p/, /go/, /tg/ (см. «Сайт на хостинге NetX»).
// Клиент связку с Kalmykov Group не видит (правило 26.11.2026). Имя, начинающееся с «ТЕСТ», — проба: номер ИП-ТЕСТ, без счётчика, карточка только админу.
import { nomer, kartochka, NE_DOSHLO, NE_V_TABLICE } from '../../_kg/partners.js';

const FORM = '1FAIpQLSe5IkGJs8SVUV64qdAv_sGUyalnEXqAOzk5Obmjrg1G3pi1DQ';
const E = { num: '2048081941', name: '1049196704', phone: '323642330', mail: '1765673987', how: '1560353282', stage: '1908617925', note: '1531919482', src: '568949582' };
const HOW = ['Звонок', 'Email', 'WhatsApp', 'Telegram'];
const STAGES = [
  'Пока изучаю рынок и оцениваю возможности',
  'Активно ищу объект',
  'Уже выбрал подходящий объект',
  'Согласовываю цену с продавцом',
  'Направил предложение продавцу',
  'Внёс резерв за объект',
  'Подписал договор arras',
  'Уже обращался в банк за ипотекой',
  'Другое',
];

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
  const stage = STAGES.includes(d.stage) ? d.stage : '';
  const note = String(d.note || '').replace(/\r/g, '').trim().slice(0, 1500);
  const src = String(d.src || 'site').replace(/[^a-z0-9]/gi, '').slice(0, 20) || 'site';
  // 03.12.2026: форма на 4 языках (ipoteka/ua.html, en/mortgage/, es/hipoteca/) — язык клиента в карточку и в «Откуда»
  const LN = { ua: 'украинский', en: 'английский', es: 'испанский' };
  const lang = LN[d.lang] ? d.lang : 'ru';
  if (name.length < 2 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail) || phone.replace(/\D/g, '').length < 8 || !stage || !d.ok
      || (how === 'Telegram' && tgu.length < 3)) return json({ error: 'fields' }, 400);

  const test = /^тест/i.test(name);
  const { num, povtor } = await nomer(env, 'ipoteka', [phone, mail, '@' + tgu], test);
  const howFull = how ? how + (how === 'Telegram' ? ' @' + tgu : '') : 'не выбрал';

  const b = new URLSearchParams();
  b.set('entry.' + E.num, num); b.set('entry.' + E.name, name); b.set('entry.' + E.phone, phone); b.set('entry.' + E.mail, mail);
  b.set('entry.' + E.how, howFull); b.set('entry.' + E.stage, stage); b.set('entry.' + E.note, note); b.set('entry.' + E.src, lang === 'ru' ? src : src + ' · ' + lang.toUpperCase());
  const log = fetch(`https://docs.google.com/forms/d/e/${FORM}/formResponse`, { method: 'POST', body: b }).then(r => r.ok).catch(() => false);

  const card = kartochka(povtor, num, `🆕 Заявка ${num} от Kalmykov Group\nТема: ипотека${lang === 'ru' ? '' : '\nЯзык клиента: ' + LN[lang]}\nИмя: ${name}\nТелефон: ${phone}\nПочта: ${mail}\nКак связаться: ${howFull}\nЭтап: ${stage}${note ? '\nКомментарий: ' + note : ''}`);
  const kb = [[{ text: 'WhatsApp', url: 'https://wa.me/' + phone.replace(/\D/g, '') }]];
  if (tgu) kb[0].push({ text: 'Telegram', url: 'https://t.me/' + tgu });
  const send = (chat, text) => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text, reply_markup: { inline_keyboard: kb } }),
  }).then(r => r.ok).catch(() => false);
  const notify = (async () => {
    const inTab = await log;
    if (!env.TG_TOKEN || !env.BOT_KV) return;
    const pchat = test ? null : await env.BOT_KV.get('pchat3:ipoteka');
    const got = pchat ? await send(pchat, card) : false;
    const admin = await env.BOT_KV.get('admin');
    if (admin) await send(admin, card + (test ? '\n(проба — Максиму не ушло)' : pchat ? (got ? '' : NE_DOSHLO) : '\nℹ️ Максиму заявка идёт письмом на почту, Telegram-бот у него не подключён') + (inTab ? '' : NE_V_TABLICE));
  })();
  if (typeof waitUntil === 'function') waitUntil(notify); else await notify;
  return json({ ok: true });
}
