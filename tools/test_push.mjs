// 30.12.2026: уведомления на телефон. Настоящая база SQLite вместо D1, служба уведомлений поддельная
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import assert from 'assert'; import { DatabaseSync } from 'node:sqlite';
const S = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'sait'), D = fs.mkdtempSync('/tmp/push-');
fs.cpSync(S + '/_kg', D + '/_kg', { recursive: true }); fs.cpSync(S + '/functions', D + '/functions', { recursive: true }); fs.writeFileSync(D + '/package.json', '{"type":"module"}');
const P = await import(D + '/_kg/push.js'), H = await import(D + '/functions/p/push.js'), Y = await import(D + '/functions/tg/push-sync.js'), W = await import(D + '/functions/tg/webhook.js');
function d1() { const b = new DatabaseSync(':memory:');
  const st = (q, a = []) => ({ bind: (...x) => st(q, x), q, a,
    sync() { const r = b.prepare(q).run(...a); return { meta: { changes: Number(r.changes), last_row_id: Number(r.lastInsertRowid) } }; }, async run() { return this.sync(); },
    all: async () => ({ results: b.prepare(q).all(...a) }), first: async () => b.prepare(q).get(...a) ?? null });
  return { b, prepare: q => st(q), batch: async l => { b.exec('BEGIN'); try { const r = []; for (const x of l) r.push(x.sync()); b.exec('COMMIT'); return r; } catch (e) { b.exec('ROLLBACK'); throw e; } } }; }
const db = d1(), kv = new Map([['admin', '999'], ['own:kalmykov_broker', '999']]);
const env = { TG_TOKEN: 'T', ADMIN_USERNAME: 'Kalmykov_broker', STAT_DB: db, BOT_KV: { get: async (k, t) => { const v = kv.get(k); return v == null ? null : t === 'json' ? JSON.parse(v) : v; }, put: async (k, v) => { kv.set(k, v); }, delete: async k => { kv.delete(k); }, list: async () => ({ keys: [], list_complete: true }) } };
let bot = [], push = [], kod = () => 201;
const NEWS = fs.readFileSync(S + '/novosti/_data.json', 'utf8');
globalThis.fetch = async (u, o = {}) => { u = String(u);
  if (u.includes('api.telegram.org')) { bot.push({ m: u.split('/').pop(), ...JSON.parse(o.body) }); return new Response('{"ok":true,"result":{"message_id":1}}'); }
  if (u.endsWith('/novosti/_data.json')) return new Response(NEWS);
  if (P.adresOk(u)) { push.push([u, o.headers]); return new Response(null, { status: kod(u) }); }
  throw new Error('лишний запрос ' + u); };
const api = async (b, m = 'POST') => { const r = await H.onRequest({ env, request: new Request('https://x/p/push', { method: m, ...(m === 'POST' ? { body: typeof b === 'string' ? b : JSON.stringify(b) } : {}) }) }); return [r.status, await r.json()]; };
const E = i => 'https://fcm.googleapis.com/fcm/send/' + i;
// ключ один на всех, даже при одновременных запросах
const ks = await Promise.all([1, 2, 3].map(() => api(0, 'GET'))); assert.equal(new Set(ks.map(x => x[1].k)).size, 1); assert.equal(Buffer.from(ks[0][1].k, 'base64url').length, 65);
// чужие адреса не принимаем
for (const e of ['http://fcm.googleapis.com/x', 'https://evil.com/x', 'https://fcm.googleapis.com.evil.com/x', 'https://a@fcm.googleapis.com/x', 'https://push.apple.com.evil.com/', 'https://fcm.googleapis.com:8443/x', 'x', 'https://127.0.0.1/']) assert.equal((await api({ a: 'on', e }))[0], 400, e);
assert(P.adresOk('https://web.push.apple.com/abc') && P.adresOk('https://wns2-par02p.notify.windows.com/w/?token=1') && P.adresOk('https://updates.push.services.mozilla.com/wpush/v2/x'));
for (const x of ['', 'null', '[]', '{"a":"on"}', '{"a":"zz","e":"1"}']) assert.equal((await api(x))[0], 400, x);
// подписка: сразу приветствие, пропуск подписан верно
assert.equal((await api({ a: 'on', e: E(1), l: 'ru' }))[0], 200); assert.equal((await api({ a: 'on', e: E(2), l: 'uk' }))[0], 200);
{ const [, jwt, k] = push[0][1].Authorization.match(/^vapid t=(.+), k=(.+)$/), [h, p, s] = jwt.split('.'); assert.equal(k, ks[0][1].k);
  const key = await crypto.subtle.importKey('raw', Buffer.from(k, 'base64url'), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']);
  assert(await crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, key, Buffer.from(s, 'base64url'), Buffer.from(h + '.' + p)));
  const c = JSON.parse(Buffer.from(p, 'base64url')); assert.equal(c.aud, 'https://fcm.googleapis.com'); assert(c.exp - Date.now() / 1000 < 86400); }
assert.equal((await api({ a: 't', e: E(1) }))[1].t, 'Уведомления включены'); assert.equal((await api({ a: 't', e: E(2) }))[1].t, 'Сповіщення увімкнено');
// бот: посторонний ничего не может, даже с тем же именем
const enc = new TextEncoder().encode('kalmykov-bot:T'), sec = Buffer.from(await crypto.subtle.digest('SHA-256', enc)).toString('hex').slice(0, 40);
const ya = { id: 999, first_name: 'Е', username: 'Kalmykov_broker' }, zlo = { id: 5, first_name: 'Х', username: 'Kalmykov_broker' }, chel = { id: 6, first_name: 'Ч' };
const up = async x => { bot = []; await W.onRequestPost({ env: { ...env }, request: new Request('https://x/', { method: 'POST', headers: { 'x-telegram-bot-api-secret-token': sec }, body: JSON.stringify(x) }) }); return bot.filter(b => b.m === 'sendMessage'); };
const msg = (from, text) => up({ message: { message_id: 1, from, chat: { id: from.id }, text } }), kn = (from, data) => up({ callback_query: { id: '1', from, data, message: { chat: { id: from.id } } } });
for (const f of [zlo, chel]) assert(!(await msg(f, '/push')).some(b => /Включили/.test(b.text)));
let o = await msg(ya, '/push'); assert(/Включили: 2, из них на украинском: 1/.test(o[0].text), o[0] && o[0].text);
const kb = o[0].reply_markup.inline_keyboard; assert(kb.length >= 5); for (const [b] of kb) assert(Buffer.byteLength(b.callback_data) <= 64);
push = []; o = await kn(ya, kb[0][0].callback_data); assert(/Так придёт/.test(o[0].text)); assert.equal(push.length, 0, 'до «Отправить» никому не уходит');
const da = o[0].reply_markup.inline_keyboard[0][0].callback_data;
for (const f of [zlo, chel]) { await kn(f, da); assert.equal(push.length, 0, 'посторонний отправил уведомление'); }
// много людей: по пачке, никому дважды, даже если бот и робот сработали вместе; удалённые подписки чистятся
for (let i = 3; i <= 100; i++) db.b.prepare('INSERT INTO push_sub(e,lang,d,m,w) VALUES(?,?,?,0,0)').run(E(i), 'ru', 'x');
kod = u => (u === E(50) ? 410 : 201);
const [r1] = await Promise.all([kn(ya, da), Y.onRequestGet({ env }), kn(ya, da)]); let t = 'ещё'; while (t === 'ещё') t = await (await Y.onRequestGet({ env })).text();
assert.equal(push.length, 100); assert.equal(new Set(push.map(x => x[0])).size, 100, 'кому-то ушло дважды');
assert.equal(db.b.prepare('SELECT COUNT(*) n FROM push_sub').get().n, 99); assert.equal(db.b.prepare('SELECT n, x FROM push_msg').get().n, 99);
push = []; o = await kn(ya, da); assert(/уже отправлено/.test(o[0].text)); assert.equal(await (await Y.onRequestGet({ env })).text(), 'пусто'); assert.equal(push.length, 0);
{ const a = (await api({ a: 't', e: E(1) }))[1], b = (await api({ a: 't', e: E(2) }))[1]; assert(/^\/novosti\/20.*\?src=push$/.test(a.u)); assert(/^\/novosti\/(ua\/)?20/.test(b.u)); }
// новому человеку старое уведомление не досылаем; выключил — удалили
await api({ a: 'on', e: E(500), l: 'ru' }); push = []; await Y.onRequestGet({ env }); assert.equal(push.length, 0); await api({ a: 'off', e: E(500) }); assert(!db.b.prepare('SELECT 1 FROM push_sub WHERE e=?').get(E(500)));
o = await kn(ya, kb[1][0].callback_data); await kn(ya, o[0].reply_markup.inline_keyboard[0][1].callback_data); assert(!db.b.prepare('SELECT 1 FROM push_msg WHERE st=0').get());
// страница и файлы на месте
for (const f of ['prilozhenie/index.html', 'prilozhenie/ua.html', 'manifest.webmanifest', 'manifest-ua.webmanifest', 'badge-96.png']) assert(fs.existsSync(S + '/' + f), 'нет ' + f);
for (const f of ['index.html', 'ua.html']) { const h = fs.readFileSync(S + '/prilozhenie/' + f, 'utf8'), v = h.match(/pwa\.js\?v=(\d+)/)[1]; assert(fs.readFileSync(S + '/index.html', 'utf8').includes('/pwa.js?v=' + v), 'версия pwa.js на главной и на странице разная'); }
console.log('УВЕДОМЛЕНИЯ В ПОРЯДКЕ');
