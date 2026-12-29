// 26.12.2026: счётчики кликов в D1. Настоящая SQLite вместо Cloudflare. Запуск: node tools/test_schet.mjs
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { DatabaseSync } from 'node:sqlite'; import { webcrypto } from 'crypto';
globalThis.crypto ??= webcrypto;
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), D = fs.mkdtempSync('/tmp/sch-');
for (const x of ['functions', '_kg']) fs.cpSync(R + '/sait/' + x, D + '/' + x, { recursive: true }); fs.writeFileSync(D + '/package.json', '{"type":"module"}');
const { bump } = await import(D + '/_kg/count.js'), { otchet, denMadrid } = await import(D + '/_kg/schet.js');
const MW = await import(D + '/functions/_middleware.js'), GO = await import(D + '/functions/go/[key].js'), MO = await import(D + '/functions/montazh/start.js'), WH = await import(D + '/functions/tg/webhook.js');
const bad = [], ok = (c, t) => { if (!c) bad.push(t); };
const mem = new Map(); globalThis.caches = { default: { match: async r => mem.has(r.url) ? new Response(mem.get(r.url)) : undefined, put: async (r, x) => { mem.set(r.url, await x.text()); } } };
const base = () => { const s = new DatabaseSync(':memory:'); s.exec(fs.readFileSync(R + '/tools/schet.sql', 'utf8')); let zapr = 0;
  const st = (q, a = []) => ({ q, a, bind: (...b) => st(q, b), run1: () => ({ results: s.prepare(q).all(...a) }), all: async () => { zapr++; return st(q, a).run1(); } });
  return { s, get zapr() { return zapr; }, prepare: q => st(q), batch: async l => { zapr++; s.exec('BEGIN'); try { const r = l.map(x => x.run1()); s.exec('COMMIT'); return r; } catch (e) { s.exec('ROLLBACK'); throw e; } } }; };
const kv = init => { const m = new Map(Object.entries(init)); let puts = 0; return { m, get puts() { return puts; }, get: async (k, t) => { const v = m.get(k); return v == null ? null : t === 'json' ? JSON.parse(v) : v; }, put: async (k, v) => { puts++; m.set(k, String(v)); }, delete: async k => { m.delete(k); }, getWithMetadata: async k => ({ value: m.get(k) ?? null }), list: async ({ prefix = '' } = {}) => ({ keys: [...m.keys()].filter(k => k.startsWith(prefix)).map(name => ({ name })), list_complete: true }) }; };
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile Safari/604.1';
const rq = (url, ip, h = {}) => new Request('https://kalmykovgroup.com' + url, { headers: Object.fromEntries(Object.entries({ 'user-agent': UA, 'accept-language': 'ru', 'x-forwarded-for': ip, ...h }).filter(x => x[1])) });
const row = (db, k) => ({ ...(db.s.prepare('SELECT base,n,s FROM kliki WHERE k=?').get(k) || {}) });
let db = base(), store = kv({ 'go:avto': '7' }); const env = { STAT_DB: db, BOT_KV: store };
const go = async (key, q, ip, h) => { const w = []; const r = await GO.onRequestGet({ params: { key }, env, request: rq('/go/' + key + q, ip, h), waitUntil: p => w.push(p) }); await Promise.all(w); return r; };
const REF = { referer: 'https://kalmykovgroup.com/' };
let r = await go('avto', '?src=nov', '1.1.1.1'); ok(r.status === 302, 'переход сломан'); ok(row(db, 'go:avto').n === 1 && row(db, 'go:avto:nov').n === 1, 'живой клик из Telegram не посчитан');
await go('avto', '?src=nov', '1.1.1.1'); ok(row(db, 'go:avto').n === 1, 'повтор за 30 минут посчитан');
await go('avto', '?src=nov&chk=1', '1.1.1.2'); await go('avto', '?src=nov', '1.1.1.3', { 'user-agent': 'curl/8.0 aaaaaaaaaaaaaaaaaaaa' }); ok(row(db, 'go:avto').n === 1 && !row(db, 'go:avto').s, 'проверка или робот посчитаны');
for (const [i, t] of ['home', 'katalog-pokupki', 'home_es', 'st', 'st_top', 'main-razv', 'art_en', 'siteen', 'st-es', 'stua', 'stsvet'].entries()) { const p = row(db, 'go:avto');
  await go('avto', '?src=' + t, '2.1.1.' + i, REF); ok(row(db, 'go:avto').n === p.n + 1, 'человек со страницы не посчитан: ' + t);
  await go('avto', '?src=' + t, '2.1.2.' + i); ok(row(db, 'go:avto').s === p.s + 1, 'робот без страницы не помечен: ' + t); }
for (const [i, t] of ['nov', 'ek', 'fbp1226n', 'fb', 'th', 'yt', 'bot', 'ig-s04', 'pdf', 'storis', 'sait', ''].entries()) { const p = row(db, 'go:avto'); await go('avto', t && '?src=' + t, '2.2.1.' + i); ok(row(db, 'go:avto').n === p.n + 1, 'живой клик извне помечен: ' + t); }
{ const p = row(db, 'go:avto'); await go('avto', '?src=nov', '2.3.1.1', { 'accept-language': '' }); ok(row(db, 'go:avto').s === p.s + 1, 'браузер без языка не помечен'); }
ok(store.puts === 0, 'клик пишет в KV'); ok((await MO.onRequestGet({ env, request: rq('/montazh/start', '3.1.1.1'), waitUntil: p => mem.w = p })).status === 302, 'montazh/start сломан'); await mem.w; ok(row(db, 'dl:montazh').n === 1, 'dl:montazh не посчитан');
// 29.12.2026: отчёт /otel в боте — переходы на отели из постов по сетям
{ const { otelOtchet } = await import(D + '/_kg/otel.js'); for (const [i, t] of ['fbp0105n', 'x', 'igotel', 'ig-s31', 'ttotel', 'gm'].entries()) await go('otel-lp214874-990212-1', '?src=' + t, '2.4.1.' + i);
  const o = await otelOtchet(db); for (const x of ['Facebook: 1 за 7', 'X: 1 за 7', 'Instagram, шапка: 1', 'Instagram, сторис: 1', 'TikTok, шапка: 1', 'Google-карточка: 1', 'Всего: 6']) ok(o.includes(x), 'отчёт /otel: нет «' + x + '» ' + o); }
// робот по списку ссылок с одного адреса; накрутка со сменой адресов
db = env.STAT_DB = base(); mem.clear(); for (let i = 0; i < 20; i++) await bump(env, rq('/go/x' + i, '4.4.4.4'), ['go:x' + i]);
let q = db.s.prepare('SELECT SUM(n) n, SUM(s) s FROM kliki').get(); ok(q.n === 5 && q.s === 15, 'обход ссылок: ' + JSON.stringify(q));
const RD = Date; globalThis.Date = class extends RD { constructor(...a) { super(...(a.length ? a : [RD.now() + 3600e3])); } static now() { return RD.now() + 3600e3; } };
db = env.STAT_DB = base(); mem.clear(); for (let i = 0; i < 900; i++) await bump(env, rq('/go/avto', '5.' + (i >> 8) + '.1.' + (i & 255)), ['go:avto']);
q = row(db, 'go:avto'); ok(q.n === 100 && q.s === 100, 'наплыв: ' + JSON.stringify(q)); globalThis.Date = RD;
// чтение: перенесённое плюс новое; остальные ключи по-прежнему в KV; база упала — сайт жив
db = base(); db.s.exec("INSERT INTO kliki VALUES('go:avto',7,2,5),('go:avto:nov',3,1,0),('go:robot',0,0,4),('vis:fb:2026-12-26',4,1,0),('dl:chek',88,0,0)");
const ctx = { env: { STAT_DB: db, BOT_KV: kv({ admin: '9', 'go:avto': '7', 'u:5': '{"id":5}' }) }, request: rq('/x', '1'), next: () => new Response('') }; await MW.onRequest(ctx); const W = ctx.env.BOT_KV;
ok(await W.get('go:avto') === '9' && await W.get('go:net') === null && await W.get('dl:chek') === '88', 'чтение счётчиков'); ok(await W.get('admin') === '9' && (await W.get('u:5', 'json')).id === 5 && (await W.list({ prefix: 'u:' })).keys.length === 1 && W.strict, 'обычные ключи');
ok((await W.list({ prefix: 'go:' })).keys.map(k => k.name).join() === 'go:avto,go:avto:nov', 'список: ' + JSON.stringify(await W.list({ prefix: 'go:' })));
const upal = { prepare: () => { throw new Error('нет базы'); }, batch: async () => { throw new Error('нет базы'); } }, c2 = { ...ctx, env: { STAT_DB: upal, BOT_KV: kv({ admin: '9' }) } }; await MW.onRequest(c2);
ok(await c2.env.BOT_KV.get('go:avto') === null && await c2.env.BOT_KV.get('admin') === '9', 'база упала, и сломалось чтение'); const e3 = env.STAT_DB; env.STAT_DB = upal; ok((await go('avto', '?src=nov', '8.8.8.8')).status === 302, 'база упала, и сломался переход'); env.STAT_DB = e3;
// нет привязки — старый путь через KV
{ const s = kv({ 'go:avto': '7' }); await bump({ BOT_KV: s }, rq('/go/avto', '9.9.9.9'), ['go:avto']); ok(s.m.get('go:avto') === '8', 'без D1 счётчик не работает'); }
// отчёты бота: цифры из D1 и не больше 50 запросов
const said = []; globalThis.fetch = async (u, o = {}) => { if (String(u).includes('api.telegram')) said.push(JSON.parse(o.body || '{}').text || ''); return new Response('{"ok":true,"result":{}}'); };
const seg = denMadrid(), big = base(); for (let i = 0; i < 25; i++) for (let j = 0; j < 28; j++) big.s.prepare('INSERT INTO kliki VALUES(?,1,1,0)').run('vis:n' + i + ':' + new Date(RD.now() - j * 864e5).toISOString().slice(0, 10));
for (let i = 0; i < 60; i++) big.s.prepare('INSERT INTO kliki VALUES(?,2,1,0)').run(`go:u${i}:fbp1226n`); big.s.exec(`INSERT INTO kliki VALUES('go:yt-abcdefghijk:nov',4,1,0),('go:avto:ig-s04',2,1,0),('go:trainline:ig-stories',3,0,0),('go:trainline:fb-stories',1,0,0),('go:ipoteka:ig-stories',1,0,0),('go:oteli:igstories',2,0,0); INSERT INTO dni VALUES('${seg}','go:avto',6,3),('${seg}','go:avto:nov',5,1),('${seg}','vis:fb:x',9,0); INSERT INTO prichiny VALUES('${seg}','браузер без языка',3),('${seg}','пустая причина',0)`);
for (const [cmd, zhdu] of [['/sait', '1400 за 30'], ['/posty', ': 3'], ['/video', 'канал новостей: 5'], ['/storis', ': 3'], ['/storis', 'сторис 01, Instagram → trainline: 3\nсторис 01, Facebook → trainline: 1\nсторис 02, Instagram → ipoteka: 1\nсторис 04, Instagram → avto: 3\nсторис 23.12, Instagram → oteli: 2'], ['/kliki', 'Сегодня: живых 6, подозрительных 3'], ['/stat', 'Людей в боте']]) { said.length = 0; const z = big.zapr;
  const c = { env: { TG_TOKEN: 'T', ADMIN_USERNAME: 'z', STAT_DB: big, BOT_KV: kv({ admin: '9' }) }, waitUntil() {}, request: new Request('https://kalmykovgroup.com/tg/webhook', { method: 'POST', headers: { 'x-telegram-bot-api-secret-token': await tok() }, body: JSON.stringify({ message: { message_id: 1, text: cmd, chat: { id: 9 }, from: { id: 9, username: 'z' } } }) }) };
  c.next = () => WH.onRequestPost(c); const x = await MW.onRequest(c); ok(said.join('\n').includes(zhdu), cmd + ' → ' + x.status + ' ' + said.join(' ').slice(0, 200)); ok(big.zapr - z < 50, cmd + ': запросов ' + (big.zapr - z)); }
async function tok() { return [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('kalmykov-bot:T')))].map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 40); }
{ const t = await otchet(big); ok(t.includes('кнопки главной:\nСегодня: живых 9, подозрительных 0') && !t.includes('пустая причина'), '/kliki: заходы или нулевая причина ' + t); }
if (bad.length) { console.log('ОШИБКИ:\n' + bad.join('\n')); process.exit(1); } console.log('ок: счётчики в D1');
