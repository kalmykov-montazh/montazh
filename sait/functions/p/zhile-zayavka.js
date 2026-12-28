// /p/zhile-zayavka — форма «Снять, сдать, купить или продать квартиру» (Сергей, WhatsApp +34 643 25 62 58), 21.12.2026.
// Решение Евгения 21.12.2026: Сергей берёт всех (снять, сдать, купить, продать), 10 % с поселения. Страница /zhile/, 5 плашек.
// Номер АР-N (общий со ссылкой в личку /go/arenda, /go/arenda-s) → таблица «Заявки — Аренда (Сергей)» → карточка Сергею в бот + копия админу + копия в BOT_KV.
// Клиент связку с Kalmykov Group не видит (правило 26.11.2026). Имя на «ТЕСТ» — АР-ТЕСТ, только админу.
import { PARTNERS, nomer, kartochka, sheetRow, NE_DOSHLO, NE_V_TABLICE } from '../../_kg/partners.js';

const KEY = 'arenda';
const HOW = ['Telegram', 'WhatsApp'];
const SVC = ['Хочу снять квартиру', 'Хочу сдать квартиру', 'Хочу купить квартиру', 'Хочу продать квартиру', 'Прочее'];
const SUM = ['Валенсия', 'Гандия', 'Провинция Валенсия', 'Другой город'];
const line = (s, n) => String(s || '').replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);

export async function onRequestPost({ request, env, waitUntil }) {
  const json = (o, st = 200) => new Response(JSON.stringify(o), { status: st, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
  let d = {};
  try { d = await request.json(); } catch (e) { return json({ error: 'bad' }, 400); }
  if (d.website) return json({ ok: true, num: '' }); // ловушка для роботов
  const p = PARTNERS[KEY];
  const name = line(d.name, 80), note = line(d.note, 300);
  const phone = String(d.phone || '').replace(/[^0-9+]/g, '').slice(0, 20);
  const how = HOW.includes(d.how) ? d.how : '';
  const tgu = String(d.tgu || '').replace(/^@/, '').replace(/[^a-zA-Z0-9_]/g, '').slice(0, 40);
  const svc = (Array.isArray(d.svc) ? d.svc : []).filter(s => SVC.includes(s));
  const sum = SUM.includes(d.sum) ? d.sum : '';
  const src = String(d.src || 'site').replace(/[^a-z0-9]/gi, '').slice(0, 20) || 'site';
  if (name.length < 2 || phone.replace(/\D/g, '').length < 8 || !how || !svc.length || !sum || !d.ok) return json({ error: 'fields' }, 400);

  const test = /^тест/i.test(name);
  const { num, povtor } = await nomer(env, KEY, [phone, '@' + tgu], test);
  const howFull = how + (how === 'Telegram' && tgu ? ' @' + tgu : '');
  if (!test && env.BOT_KV) { try { await env.BOT_KV.put(`zayavka:${KEY}:${num}${povtor ? ':' + Date.now() : ''}`, JSON.stringify({ num, name, phone, how: howFull, svc, sum, note, src, t: new Date().toISOString() })); } catch (e) { /* хранилище не пишет — заявка всё равно идёт дальше */ } }

  const card = kartochka(povtor, num, `🆕 Заявка ${num} от Kalmykov Group\nТема: недвижимость\n👉 ${svc.join(', ')}\nГде: ${sum}${note ? '\nПожелания: ' + note : ''}\nИмя: ${name}\nТелефон: ${phone}\nСвязь: ${howFull}`);
  const digits = phone.replace(/\D/g, '');
  const kb = [[{ text: 'WhatsApp', url: 'https://wa.me/' + digits }, { text: 'Telegram', url: 'https://t.me/' + (tgu || '+' + digits) }]];
  const send = (chat, text) => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text, reply_markup: { inline_keyboard: kb } }),
  }).then(r => r.ok).catch(() => false);
  const log = sheetRow({ school: KEY, schoolName: p.sheet, num, name, phone, how: howFull, goal: svc.join(', '), note: sum + (note ? '. ' + note : ''), src, test });
  const notify = (async () => {
    const inTab = await log;
    if (!env.TG_TOKEN || !env.BOT_KV) return;
    const pchat = test ? null : await env.BOT_KV.get('pchat3:' + KEY);
    const got = pchat ? await send(pchat, card) : false;
    const admin = await env.BOT_KV.get('admin');
    if (admin) await send(admin, card + (test ? '\n(проба — Сергею не ушло)' : pchat ? (got ? '' : NE_DOSHLO) : '\n⚠️ Сергей не подключён к боту') + (inTab ? '' : NE_V_TABLICE));
  })();
  const all = notify;
  if (typeof waitUntil === 'function') waitUntil(all); else await all;
  const hi = `Здравствуйте, ${p.who}! ${svc.filter(s => s !== 'Прочее').join(', ') || 'У меня вопрос по недвижимости'}, ${sum}. Заявка ${num}`;
  return json({ ok: true, num, wa: `https://wa.me/${p.wa}?text=${encodeURIComponent(hi)}` });
}
