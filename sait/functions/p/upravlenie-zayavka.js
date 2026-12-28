// /p/upravlenie-zayavka — форма заявки «Управление квартирой» (Сергей и Кристина, Telegram @Scherk, тел. +7 910 478 9169, сайт ihost.homes, канал t.me/Casa_El_Raval), 13.12.2026.
// По образцу мебели: имя, телефон, Telegram или WhatsApp, как сдавать (5 вариантов + «Прочее») и где квартира.
// Заявка: номер УПР-N → строка в таблицу «Заявки — Управление квартирой (Сергей)» → карточка Сергею в бот (после start=reg_upravlenie) + копия админу.
// Клиент связку с Kalmykov Group не видит (правило 26.11.2026). Имя на «ТЕСТ» — УПР-ТЕСТ, без счётчика, только админу.
import { nomer, kartochka, NE_DOSHLO, NE_V_TABLICE } from '../../_kg/partners.js';

const FORM = '1FAIpQLSe2bUdzd-XQ_mtctrNjWqSxelkCTXwV5yT98TD0zOEpSwPLWQ'; // форма 1rgU3hnv5bIUnUrzl4XtURhUdD7Fbaexc6S6GIFd2Mw4, таблица 1Xj7zMY_wUS8_aIe_A2CR2Zoyim6pTEc5S0ikuzNU8f0
const E = { num: '744127141', name: '1070701604', phone: '1763216325', how: '1445868189', svc: '1072425006', src: '1216089740' };
const HOW = ['Telegram', 'WhatsApp'];
const SVC = [
  'Сдавать посуточно туристам',
  'Сдавать на сезон, от 11 дней',
  'Сдавать надолго, от 11 месяцев',
  'Сдавать по комнатам',
  'Подготовить квартиру к сдаче',
  'Прочее',
];
const SUM = ['Валенсия', 'До 40 км от Валенсии', 'Другой город'];

const line = (s, n) => String(s || '').replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);

export async function onRequestPost({ request, env, waitUntil }) {
  const json = (o, st = 200) => new Response(JSON.stringify(o), { status: st, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
  let d = {};
  try { d = await request.json(); } catch (e) { return json({ error: 'bad' }, 400); }
  if (d.website) return json({ ok: true, num: '' }); // ловушка для роботов
  const name = line(d.name, 80);
  const phone = String(d.phone || '').replace(/[^0-9+]/g, '').slice(0, 20);
  const how = HOW.includes(d.how) ? d.how : '';
  const tgu = String(d.tgu || '').replace(/^@/, '').replace(/[^a-zA-Z0-9_]/g, '').slice(0, 40);
  const svc = (Array.isArray(d.svc) ? d.svc : []).filter(s => SVC.includes(s));
  const sum = SUM.includes(d.sum) ? d.sum : '';
  const src = String(d.src || 'site').replace(/[^a-z0-9]/gi, '').slice(0, 20) || 'site';
  if (name.length < 2 || phone.replace(/\D/g, '').length < 8 || !how || !svc.length || !sum || !d.ok) return json({ error: 'fields' }, 400);

  const test = /^тест/i.test(name);
  const { num, povtor } = await nomer(env, 'upravlenie', [phone, '@' + tgu], test);
  const howFull = how + (how === 'Telegram' && tgu ? ' @' + tgu : '');
  const svcTxt = svc.join('; ') + '. Где: ' + sum;

  const b = new URLSearchParams();
  b.set('entry.' + E.num, num); b.set('entry.' + E.name, name); b.set('entry.' + E.phone, phone);
  b.set('entry.' + E.how, howFull); b.set('entry.' + E.svc, svcTxt); b.set('entry.' + E.src, src);
  const log = fetch(`https://docs.google.com/forms/d/e/${FORM}/formResponse`, { method: 'POST', body: b }).then(r => r.ok).catch(() => false);

  const card = kartochka(povtor, num, `🆕 Заявка ${num} от Kalmykov Group\nТема: управление квартирой\nИмя: ${name}\nТелефон: ${phone}\nСвязь: ${howFull}\nГде: ${sum}\nНужно: ${svc.map(s => '\n• ' + s).join('')}`);
  const kb = [[{ text: 'WhatsApp', url: 'https://wa.me/' + phone.replace(/\D/g, '') }]];
  if (tgu) kb[0].push({ text: 'Telegram', url: 'https://t.me/' + tgu });
  else kb[0].push({ text: 'Telegram', url: 'https://t.me/+' + phone.replace(/\D/g, '') });
  const send = (chat, text) => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text, reply_markup: { inline_keyboard: kb } }),
  }).then(r => r.ok).catch(() => false);
  const notify = (async () => {
    const inTab = await log;
    if (!env.TG_TOKEN || !env.BOT_KV) return;
    const pchat = test ? null : await env.BOT_KV.get('pchat3:upravlenie');
    const got = pchat ? await send(pchat, card) : false;
    const admin = await env.BOT_KV.get('admin');
    if (admin) await send(admin, card + (test ? '\n(проба — Сергею не ушло)' : pchat ? (got ? '' : NE_DOSHLO) : '\n⚠️ Сергей ещё не подключён к боту') + (inTab ? '' : NE_V_TABLICE));
  })();
  if (typeof waitUntil === 'function') waitUntil(notify); else await notify;
  return json({ ok: true, num });
}
