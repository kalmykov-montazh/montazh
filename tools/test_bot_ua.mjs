// 22.12.2026: прогон бота без Telegram. Все кнопки и ссылки, русский и украинский режим. Запуск: node tools/test_bot_ua.mjs
// Проверяет: на каждую кнопку бот отвечает; в украинском режиме нет русских строк; PDF на сайте есть; ссылки кнопок ведут на существующие страницы и /go/.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { webcrypto as wc } from 'crypto';
const S = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'sait'), D = fs.mkdtempSync('/tmp/bot-');
fs.mkdirSync(D + '/functions/tg', { recursive: true }); fs.mkdirSync(D + '/_kg'); fs.writeFileSync(D + '/package.json', '{"type":"module"}');
for (const f of fs.readdirSync(S + '/_kg')) fs.copyFileSync(S + '/_kg/' + f, D + '/_kg/' + f);
for (const f of fs.readdirSync(S + '/functions/tg')) fs.copyFileSync(S + '/functions/tg/' + f, D + '/functions/tg/' + f);
globalThis.crypto ??= wc;
const W = await import(D + '/functions/tg/webhook.js'), PAID = (await import(D + '/_kg/paid.js')).PAID, { perevod } = await import(D + '/_kg/ua.js');
const goSrc = fs.readFileSync(S + '/functions/go/[key].js', 'utf8');
let sent = []; globalThis.fetch = async (u, o = {}) => { u = String(u); if (u.includes('api.telegram.org')) { const b = JSON.parse(o.body || '{}'); b._m = u.split('/').pop(); sent.push(b); return new Response('{"ok":true,"result":{"message_id":1}}'); } throw new Error('сеть ' + u); };
const kv = () => { const m = new Map([['admin', '999']]); for (const k of ['arenda', 'pervye', 'pervyeua']) m.set('pf:' + k, 'x'); return { m, get: async (k, t) => { const v = m.get(k); return v == null ? null : t === 'json' ? JSON.parse(v) : v; }, put: async (k, v) => { m.set(k, v); }, delete: async k => { m.delete(k); }, list: async () => ({ keys: [], list_complete: true }) }; };
const RU = /[ыэъё]|(?<![а-яіїєґ’'])(и|или|что|как|если|есть|нет|только|можно|нужно|чтобы|где|когда|вашу квартиру|цена|сюда сразу|после|квартиры для|дешевле|ребёнок|месяц)(?![а-яіїєґ’'])/i;
const bad = new Set(), tok = 'T', enc = new TextEncoder().encode('kalmykov-bot:' + tok);
const sec = [...new Uint8Array(await crypto.subtle.digest('SHA-256', enc))].map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 40);
async function run(env, up) { sent = []; await W.onRequestPost({ request: new Request('https://x/', { method: 'POST', headers: { 'x-telegram-bot-api-secret-token': sec }, body: JSON.stringify(up) }), env }); return sent.filter(b => String(b.chat_id) === '1'); }
const from = { id: 1, first_name: 'Т' };
function url(u, who) {
  if (/t\.me|stripe|wa\.me|hotels\.kalmykov/.test(u)) return;
  const m = u.match(/^https:\/\/kalmykovgroup\.(?:com|pages\.dev)(\/[^?#]*)/); if (!m) { bad.add(who + ' странная ссылка ' + u); return; }
  const g = m[1].match(/^\/go\/([a-z0-9-]+)/); if (g) { if (!new RegExp(`[\\s'{,]${g[1]}'?:|'${g[1]}'`).test(goSrc)) bad.add(who + ' нет /go/' + g[1]); return; }
  const q = S + m[1].replace(/\/$/, ''); if (![q, q + '.html', q + '/index.html'].some(x => fs.existsSync(x) && fs.statSync(x).isFile())) bad.add(who + ' нет страницы ' + u);
}
function look(out, ua, who) {
  if (!out.some(b => b._m.startsWith('send'))) bad.add(who + ' — бот не ответил');
  for (const b of out) { for (const t of [b.text, b.caption, ...((b.reply_markup || {}).inline_keyboard || []).flat().map(x => x.text)]) if (t && ua) for (const l of t.split('\n')) if (RU.test(l) && !/^(По-русски|https?:)/.test(l)) bad.add('RU в украинском: ' + l.slice(0, 160));
    for (const x of ((b.reply_markup || {}).inline_keyboard || []).flat()) if (x.url) { url(x.url, who); if (ua && /kalmykovgroup\.com\/(?!go|yuristy\/zay)[^?]*\/(\?|$)/.test(x.url)) bad.add(who + ' русская страница: ' + x.url); if (ua && /\/go\/.*src=(?!\w*ua)/.test(x.url)) bad.add(who + ' /go без ua: ' + x.url); }
    for (const l of (b.text || '').match(/https:\/\/kalmykovgroup\.com\/[^\s]+/g) || []) url(l, who);
    if (b.document && /kalmykovgroup/.test(b.document)) url(b.document, who); }
}
let n = 0;
for (const ua of [false, true]) {
  const env = { TG_TOKEN: tok, ADMIN_USERNAME: 'z', BOT_KV: kv() }, seen = new Set(), todo = [];
  const step = async (up, who) => { const o = await run(env, up); n++; look(o, ua, (ua ? 'UA ' : 'RU ') + who); for (const b of o) for (const x of ((b.reply_markup || {}).inline_keyboard || []).flat()) if (x.callback_data && !seen.has(x.callback_data) && !/^lang:|^hh:.*:.*:.*:/.test(x.callback_data)) { seen.add(x.callback_data); todo.push(x.callback_data); } };
  const starts = ['', ...Object.keys(W.GUIDES).filter(k => !!W.GUIDES[k].ua === ua).map(k => k + '_site'), ...Object.keys(PAID).filter(k => PAID[k].live).map(k => 'buy-' + k + (ua ? '_siteua' : '_site')), ua ? 'hotel_siteua' : 'hotel_site', ua ? 'srokiua_x' : 'sroki_x', ua ? 'mifua_x' : 'mif_x', 'paid'];
  if (ua) await step({ message: { from, chat: { id: 1 }, text: '/start chekua_site' } }, 'chekua');
  for (const s of starts) await step({ message: { from, chat: { id: 1 }, text: ('/start ' + s).trim() } }, '/start ' + s);
  await step({ message: { from, chat: { id: 1 }, text: 'привет' } }, 'текст');
  while (todo.length) { const c = todo.shift(); await step({ callback_query: { id: '1', from, data: c, message: { chat: { id: 1 } } } }, 'кнопка ' + c); }
  for (const c of ['razbor', 'human', 'stop', 'rev:arenda:y', 'rev:arenda:n', 'seg:rent']) await step({ callback_query: { id: '1', from, data: c, message: { chat: { id: 1 } } } }, 'кнопка ' + c);
}
// тексты после оплаты и напоминания
for (const p of Object.values(PAID)) if (p.live) for (const t of [p.title, p.after, p.upd, ...(p.names || [])]) for (const l of String(t || '').split('\n')) if (RU.test(perevod(l)) && !/^https/.test(l)) bad.add('RU после оплаты: ' + perevod(l).slice(0, 140));
// прогрев через 1 и 3 дня и воскресные подборки по-украински
{ const B = await import(D + '/_kg/botplus.js'), { toUa } = await import(D + '/_kg/ua.js'); const out = [];
  const segs = ['', ...Object.keys(B.SEGS)];
  for (const seg of segs) for (const g of ['chekua', 'vnzhua', 'shtrafyua', 'oshibkiua', 'klimatua']) { const u = { id: 1, ua: 1, seg, guides: [g] };
    const a = B.chainStep1(u, W.GUIDES, W.NEXT); if (a) { out.push(toUa(a)); const k = a.reply_markup.inline_keyboard[0][0].callback_data.slice(2); if (!W.GUIDES[k].ua) bad.add('прогрев: русская шпаргалка ' + k); if (k === g) bad.add('прогрев: та же шпаргалка ' + k); }
    out.push(toUa(B.chainStep3(u))); }
  for (const m of ['2026-12', '2027-01', '2027-02', '2027-03']) { const o = B.digestOffer(m); if (o) { o.msg.reply_markup.inline_keyboard.push([{ text: '🔕 Не присылать подборки', callback_data: 'stop' }]); out.push(toUa(o.msg)); } }
  const nw = fs.readFileSync(S + '/novosti/_data.json', 'utf8'), f0 = globalThis.fetch; globalThis.fetch = async () => new Response(nw);
  const dg = await B.digestText(true); globalThis.fetch = f0; if (dg) out.push(toUa({ text: dg, reply_markup: B.digestKeyboard() }));
  for (const b of out) { b._m = 'sendMessage'; look([b], true, 'прогрев'); }
  if (process.argv.includes('--teksty')) for (const t of new Set(out.map(b => b.text + '\n   [' + b.reply_markup.inline_keyboard.flat().map(x => x.text).join(' | ') + ']'))) console.log(t + '\n———'); }
// 29.12.2026: цена отеля за 1 ночь и перевод её строки
for (const t of ['💶 95 € за 1 ночь', '💶 около 70 € за ночь, 140 € за 2 ночи']) { if (/ноч[ьи]/.test(perevod(t))) bad.add('не переведена цена отеля: ' + t); }
{ const p = (await import(D + '/_kg/hotels.js')).parseDates('16 февраля'); if (!p || (new Date(p[1]) - new Date(p[0])) !== 864e5) bad.add('одна дата в подборе отелей должна давать 1 ночь'); }
console.log('шагов проверено:', n); console.log(bad.size ? [...bad].join('\n') : 'БОТ В ПОРЯДКЕ: все кнопки отвечают, в украинском режиме русского нет, ссылки живые'); process.exit(bad.size ? 1 : 0);
