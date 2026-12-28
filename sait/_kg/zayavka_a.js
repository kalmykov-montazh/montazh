// 28.12.2026: две услуги Анастасии — перевод и сопровождение (/perevodchik/, ПЕР-N) и помощь с омологацией диплома (/diplom/, ДИП-N).
// У каждой услуги своя таблица, sheet и sheetKey в partners.js (Apps Script SHEET_SCRIPT, новые сверху), чат бота общий:
// Анастасия подключается один раз ссылкой start=reg_perevodchik (pchat3:perevodchik). Копия админу и в BOT_KV.
// Автотур (/avtotur/, ТУР-N, Александр) идёт через этот же файл: чат бота берётся из поля chat в partners.js, без него — свой ключ услуги.
import { PARTNERS, nomer, kartochka, sheetRow, NE_DOSHLO, NE_V_TABLICE } from './partners.js';

const HOW = ['Telegram', 'WhatsApp'];
const line = (s, n) => String(s || '').replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);

export async function zayavka({ request, env, waitUntil }, o) {
  const json = (x, st = 200) => new Response(JSON.stringify(x), { status: st, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
  let d = {};
  try { d = await request.json(); } catch (e) { return json({ error: 'bad' }, 400); }
  if (d.website) return json({ ok: true, num: '' }); // ловушка для роботов
  const p = PARTNERS[o.key];
  const name = line(d.name, 80), note = line(d.note, 300);
  const phone = String(d.phone || '').replace(/[^0-9+]/g, '').slice(0, 20);
  const how = HOW.includes(d.how) ? d.how : '';
  const tgu = String(d.tgu || '').replace(/^@/, '').replace(/[^a-zA-Z0-9_]/g, '').slice(0, 40);
  const svc = (Array.isArray(d.svc) ? d.svc : []).filter(s => o.SVC.includes(s));
  const sum = o.SUM.includes(d.sum) ? d.sum : '';
  const src = String(d.src || 'site').replace(/[^a-z0-9]/gi, '').slice(0, 20) || 'site';
  if (name.length < 2 || phone.replace(/\D/g, '').length < 8 || !how || !svc.length || !sum || !d.ok) return json({ error: 'fields' }, 400);

  const test = /^тест/i.test(name);
  const { num, povtor } = await nomer(env, o.key, [phone, '@' + tgu], test);
  const howFull = how + (how === 'Telegram' && tgu ? ' @' + tgu : '');
  if (!test && env.BOT_KV) { try { await env.BOT_KV.put(`zayavka:${o.key}:${num}${povtor ? ':' + Date.now() : ''}`, JSON.stringify({ num, name, phone, how: howFull, svc, sum, note, src, t: new Date().toISOString() })); } catch (e) { /* хранилище не пишет — заявка всё равно идёт дальше */ } }

  const card = kartochka(povtor, num, `🆕 Заявка ${num} от Kalmykov Group\nТема: ${o.topic}\n👉 ${svc.join(', ')}\nГде: ${sum}${note ? '\nПодробности: ' + note : ''}\nИмя: ${name}\nТелефон: ${phone}\nСвязь: ${howFull}`);
  const digits = phone.replace(/\D/g, '');
  const kb = [[{ text: 'WhatsApp', url: 'https://wa.me/' + digits }, { text: 'Telegram', url: 'https://t.me/' + (tgu || '+' + digits) }]];
  const send = (chat, text) => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text, reply_markup: { inline_keyboard: kb } }),
  }).then(r => r.ok).catch(() => false);
  const log = sheetRow({ school: p.sheetKey, schoolName: p.sheet, num, name, phone, how: howFull, goal: o.topic + ': ' + svc.join(', '), note: sum + (note ? '. ' + note : ''), src, test }, env);
  const notify = (async () => {
    const inTab = await log;
    if (!env.TG_TOKEN || !env.BOT_KV) return;
    const pchat = test ? null : await env.BOT_KV.get('pchat3:' + (p.chat || o.key));
    const got = pchat ? await send(pchat, card) : false;
    const admin = await env.BOT_KV.get('admin');
    if (admin) await send(admin, card + (test ? `\n(проба — партнёру не ушло: ${p.who})` : pchat ? (got ? '' : NE_DOSHLO) : `\n⚠️ ${p.who}: ещё нет подключения к боту, перешлите заявку вручную`) + (inTab ? '' : NE_V_TABLICE));
  })();
  if (typeof waitUntil === 'function') waitUntil(notify); else await notify;
  const what = svc.filter(s => s !== 'Прочее').join(', ').toLowerCase();
  const hi = `Здравствуйте, ${p.who}! ${o.hello}${what ? ': ' + what : ''}. Заявка ${num}`;
  return json({ ok: true, num, wa: `https://wa.me/${p.wa}?text=${encodeURIComponent(hi)}`, tg: p.tg ? `${p.tg}?text=${encodeURIComponent(hi)}` : '' });
}
