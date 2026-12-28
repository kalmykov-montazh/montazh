// /p/mebel-zayavka — форма заявки «Мебель на заказ» (Владимир Гой, Telegram @Volodymyr_Goy, тел. +380 66 942 29 76, insta vgoy.furniture), 13.12.2026.
// По образцу ОАЭ (Яна): имя, телефон, Telegram или WhatsApp, что нужно (5 видов мебели + «Прочее») и где находится.
// Заявка: номер МЕБ-N → строка в таблицу «Заявки — Мебель на заказ (Владимир)» → карточка Владимиру в бот (после start=reg_mebel) + копия админу.
// Клиент связку с Kalmykov Group не видит (правило 26.11.2026). Имя на «ТЕСТ» — МЕБ-ТЕСТ, без счётчика, только админу.
import { nomer, kartochka, NE_DOSHLO, NE_V_TABLICE } from '../../_kg/partners.js';

const FORM = '1FAIpQLSfdJAYuGV1KlgvCXGZKLAP_17Bec0eto5Xin-SAY3FPxZ5qQA'; // форма 1joaLWA9X1aBaJYEOwx69Zfie4SjMrV0-t5qkQXot8SE, таблица 1efv-576-jhBvwHKVbR9TCj9EIZapJmKir0xTKqvQNhE
const E = { num: '744127141', name: '1070701604', phone: '1763216325', how: '1445868189', svc: '1072425006', src: '1216089740' };
const HOW = ['Telegram', 'WhatsApp'];
const SVC = [
  'Кухня',
  'Шкаф или гардеробная',
  'Прихожая',
  'Спальня или гостиная',
  'Мебель в ванную',
  'Прочее',
];
const SUM = ['Валенсия', 'Провинция Валенсия', 'Другой город Испании'];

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
  const { num, povtor } = await nomer(env, 'mebel', [phone, '@' + tgu], test);
  const howFull = how + (how === 'Telegram' && tgu ? ' @' + tgu : '');
  const svcTxt = svc.join('; ') + '. Где: ' + sum;

  const b = new URLSearchParams();
  b.set('entry.' + E.num, num); b.set('entry.' + E.name, name); b.set('entry.' + E.phone, phone);
  b.set('entry.' + E.how, howFull); b.set('entry.' + E.svc, svcTxt); b.set('entry.' + E.src, src);
  const log = fetch(`https://docs.google.com/forms/d/e/${FORM}/formResponse`, { method: 'POST', body: b }).then(r => r.ok).catch(() => false);

  const card = kartochka(povtor, num, `🆕 Заявка ${num} от Kalmykov Group\nТема: мебель на заказ\nИмя: ${name}\nТелефон: ${phone}\nСвязь: ${howFull}\nГде: ${sum}\nНужно: ${svc.map(s => '\n• ' + s).join('')}`);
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
    const pchat = test ? null : await env.BOT_KV.get('pchat3:mebel');
    const got = pchat ? await send(pchat, card) : false;
    const admin = await env.BOT_KV.get('admin');
    if (admin) await send(admin, card + (test ? '\n(проба — Владимиру не ушло)' : pchat ? (got ? '' : NE_DOSHLO) : '\n⚠️ Владимир ещё не подключён к боту') + (inTab ? '' : NE_V_TABLICE));
  })();
  if (typeof waitUntil === 'function') waitUntil(notify); else await notify;
  return json({ ok: true, num });
}
