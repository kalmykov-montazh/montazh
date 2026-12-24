// 24.12.2026: заявка клиента не должна теряться молча. Запуск: node tools/test_zayavki.mjs (без настоящего Telegram и Google).
// Проверяет каждую форму sait/functions/p/*-zayavka.js: 1) обычный путь; 2) хранилище не пишет — заявка всё равно ушла;
// 3) партнёр карточку не получил — Евгению 🔴; 4) таблица не приняла строку — Евгению 🔴. И кнопку WhatsApp, и заявку через бота.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { webcrypto as wc } from 'crypto';
const S = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'sait'), D = fs.mkdtempSync('/tmp/zay-');
fs.cpSync(S + '/functions', D + '/functions', { recursive: true }); fs.cpSync(S + '/_kg', D + '/_kg', { recursive: true }); fs.writeFileSync(D + '/package.json', '{"type":"module"}');
globalThis.crypto ??= wc;
const bad = []; const ok = (c, t) => { if (!c) bad.push(t); };
const { PARTNERS, nextNumber } = await import(D + '/_kg/partners.js');
let tgc = [], tab = 0, partnerOk = true, tabOk = true;
globalThis.fetch = async (u, o = {}) => { u = String(u);
  if (u.includes('api.telegram.org')) { const b = JSON.parse(o.body); tgc.push(b); const good = String(b.chat_id) !== 'P' || partnerOk; return new Response(JSON.stringify({ ok: good, result: {} }), { status: good ? 200 : 403 }); }
  if (u.includes('docs.google.com') || u.includes('script.google.com')) { tab++; return new Response('', { status: tabOk ? 200 : 500 }); }
  return new Response('{}'); };
const kv = fail => { const m = new Map([['admin', 'A'], ...Object.keys(PARTNERS).map(k => ['pchat3:' + k, 'P'])]);
  return { get: async (k, t) => { const v = m.get(k); return v == null ? null : t === 'json' ? JSON.parse(v) : v; }, put: async (k, v) => { if (fail) throw new Error('KV put() limit exceeded'); m.set(k, v); }, delete: async () => {}, list: async () => ({ keys: [], list_complete: true }) }; };
const arr = (s, n) => { const x = s.match(new RegExp('const ' + n + ' = (\\[[\\s\\S]*?\\]);')); return x ? eval(x[1]) : []; };
const admin = () => tgc.filter(b => String(b.chat_id) === 'A').map(b => b.text).join('\n'), partner = () => tgc.filter(b => String(b.chat_id) === 'P').length;
const run = async (fn, mk, fail) => { tgc = []; tab = 0; let w = []; const r = await fn({ request: mk(), env: { TG_TOKEN: 'T', BOT_KV: kv(fail) }, params: {}, waitUntil: p => w.push(p) }).catch(e => ({ status: 'упала: ' + e.message })); await Promise.all(w).catch(e => bad.push('фон упал: ' + e.message)); return r; };
const files = fs.readdirSync(S + '/functions/p').filter(f => f.endsWith('-zayavka.js')); ok(files.length >= 10, 'форм меньше 10: ' + files.length);
for (const f of files) {
  const src = fs.readFileSync(S + '/functions/p/' + f, 'utf8'), M = await import(D + '/functions/p/' + f), shk = f.startsWith('shkola');
  const body = { name: 'Проверка Кода', phone: '+34600000000', how: 'WhatsApp', ok: true, src: 'site', mail: 'a@b.es', svc: arr(src, 'SVC').slice(0, 1), sum: arr(src, 'SUM')[0], stage: arr(src, 'STAGES')[0], topic: 'Другое', school: 'espanole', born: '1990-01-01' };
  const mk = () => new Request('https://kalmykovgroup.com/p/x', { method: 'POST', body: JSON.stringify(body) });
  partnerOk = tabOk = true;
  let r = await run(M.onRequestPost, mk, false); ok(r.status === 200 && tab === 1 && partner() === 1 && admin().includes('🆕') && !admin().includes('🔴') && !admin().includes('НЕ ушло'), f + ': обычная заявка, статус ' + r.status + ', таблица ' + tab + ', партнёру ' + partner());
  r = await run(M.onRequestPost, mk, true); ok(r.status === 200 && tab === 1 && partner() === 1 && admin().includes('🆕'), f + ': хранилище не пишет — заявка потерялась, ' + r.status);
  partnerOk = false; await run(M.onRequestPost, mk, false); ok(/НЕ получил|НЕ ушло/.test(admin()), f + ': партнёр не получил, Евгений не узнал');
  partnerOk = true; tabOk = false; await run(M.onRequestPost, mk, false); ok(/НЕ записалась|НЕ ушло/.test(admin()), f + ': строки в таблице нет, Евгений не узнал'); tabOk = true;
}
const W = await import(D + '/functions/tg/webhook.js');
const sec = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('kalmykov-bot:T')))].map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 40);
const upd = () => new Request('https://kalmykovgroup.com/tg/webhook', { method: 'POST', headers: { 'x-telegram-bot-api-secret-token': sec }, body: JSON.stringify({ update_id: 1, message: { message_id: 1, text: '/start p_yuristy_site', chat: { id: 55, type: 'private' }, from: { id: 55, first_name: 'Проверка', username: 'proverka_x' } } }) });
partnerOk = true; await run(W.onRequestPost, upd, true); ok(admin().includes('🆕') && partner() === 1, 'бот: хранилище не пишет — заявка потерялась');
partnerOk = false; await run(W.onRequestPost, upd, false); ok(admin().includes('НЕ получил'), 'бот: партнёр не получил, Евгений не узнал');
// лимит хранилища кончился, обёртка _middleware прячет сбой: у двух клиентов не должен быть один номер из общего счёта
{ const st = { get: async () => '20', put: async () => { throw new Error('limit'); } }, soft = { strict: st, get: st.get, put: async () => {} };
  const n = await nextNumber({ BOT_KV: soft }, 'yuristy'); ok(/^ЮР-\d{10}$/.test(n), 'при сбое хранилища номер из общего счёта, будет повтор: ' + n); }
console.log(bad.length ? '❌ ' + bad.join('\n❌ ') : 'Заявки: ' + files.length + ' форм и бот, всё доходит'); process.exit(bad.length ? 1 : 0);
