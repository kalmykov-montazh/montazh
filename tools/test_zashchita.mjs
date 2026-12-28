// 28.12.2026: защита сайта и бота. node tools/test_zashchita.mjs. Каждая проверка — дырка, которую нашли и закрыли. Нашли новую — добавить сюда
import fs from 'fs'; import vm from 'vm'; import path from 'path'; import { fileURLToPath } from 'url'; import { webcrypto as wc } from 'crypto';
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), S = R + '/sait', D = fs.mkdtempSync('/tmp/zash-');
fs.cpSync(S + '/functions', D + '/functions', { recursive: true }); fs.cpSync(S + '/_kg', D + '/_kg', { recursive: true }); fs.writeFileSync(D + '/package.json', '{"type":"module"}');
globalThis.crypto ??= wc; const bad = [], ok = (c, t) => { if (!c) bad.push(t); };
const kesh = new Map(); globalThis.caches = { default: { match: async r => { const v = kesh.get(r.url); return v == null ? undefined : new Response(v); }, put: async (r, x) => { kesh.set(r.url, await x.text()); } } };
let tgc = []; globalThis.fetch = async (u, o = {}) => { if (String(u).includes('api.telegram.org')) tgc.push({ m: String(u).split('/').pop(), ...JSON.parse(o.body || '{}') }); return new Response('{"ok":true,"result":{"message_id":1}}'); };
const mk = (x = {}) => { const m = new Map(Object.entries(x)); let put = 0; return { m, puts: () => put, get: async (k, t) => { const v = m.get(k); return v == null ? null : t === 'json' ? JSON.parse(v) : v; }, put: async (k, v) => { put++; m.set(k, v); }, delete: async k => { m.delete(k); }, list: async ({ prefix = '' } = {}) => ({ keys: [...m.keys()].filter(k => k.startsWith(prefix)).map(name => ({ name })), list_complete: true }) }; };
const Z = await import(D + '/_kg/zashchita.js'), M = await import(D + '/functions/_middleware.js'), W = await import(D + '/functions/tg/webhook.js'), G = await import(D + '/functions/go/[key].js'), P = await import(D + '/functions/p/[key].js');
// 1. Адрес: заголовку верим только от сервера NetX
const rq = (cf, x, m = 'POST') => new Request('https://kalmykovgroup.com/p/yuristy-zayavka', { method: m, headers: { 'cf-connecting-ip': cf, 'x-forwarded-for': x } });
ok(Z.adres(rq(Z.NETX[0], '5.5.5.5, ' + Z.NETX[0])) === '5.5.5.5', 'посетитель сайта: адрес не его'); ok(Z.adres(rq('6.6.6.6', '5.5.5.5, 6.6.6.6')) === '6.6.6.6', 'поддельный x-forwarded-for принят');
// 2. Заявки: 6 в час с адреса, подделка заголовка не помогает; общий предел — один сигнал Евгению
const env0 = { TG_TOKEN: 'T', BOT_KV: mk({ admin: '900' }) }; let st = [];
for (let i = 0; i < 8; i++) st.push(((await M.stopLimit(rq('6.6.6.6', i + '.1.1.1'), env0)) || { status: 200 }).status); ok(st.join() === '200,200,200,200,200,200,429,429', 'предел заявок обходится: ' + st);
tgc = []; for (let i = 0; i < 80; i++) await M.stopLimit(rq(`7.7.${i}.1`, ''), env0); ok(tgc.length === 1 && /ЗАВАЛИВАЮТ/.test(tgc[0].text), 'сигнал об атаке на формы: ' + tgc.length);
// 3. Имя Евгения с чужим номером прав не даёт
const sec = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('kalmykov-bot:T')))].map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 40);
const kv = mk({ admin: '900', 'sale:1': JSON.stringify({ key: 'arenda', at: '2026-12-01', sum: '19 €', email: 'tajna@x.es' }) }), env = { TG_TOKEN: 'T', BOT_KV: kv, ADMIN_USERNAME: 'Kalmykov_broker' };
const bot = async up => { tgc = []; await W.onRequestPost({ request: new Request('https://x/', { method: 'POST', headers: { 'x-telegram-bot-api-secret-token': sec }, body: JSON.stringify(up) }), env }); return tgc; };
const msg = (id, username, text, x = {}) => bot({ message: { message_id: 1, from: { id, username, first_name: 'A' }, chat: { id, type: 'private' }, text, ...x } });
const est = t => JSON.stringify(t).includes('tajna@x.es');
ok(est(await msg(900, 'Kalmykov_broker', '/sales')), 'Евгений не видит продажи'); ok(!est(await msg(666, 'Kalmykov_broker', '/sales')) && kv.m.get('admin') === '900', 'чужой с именем Kalmykov_broker видит продажи или стал владельцем');
ok(est(await msg(901, 'name_2016', '/sales')) && kv.m.get('own:name_2016') === '901', 'второй аккаунт Евгения не работает'); ok(!est(await msg(667, 'NAME_2016', '/sales')), 'чужой с именем name_2016 видит продажи');
await msg(666, 'Kalmykov_broker', '', { document: { file_id: 'VIRUS' }, caption: '/setfile arenda' }); ok(kv.m.get('pf:arenda') !== 'VIRUS', 'чужой подменил платный гайд');
await msg(900, 'Kalmykov_broker', 'привет', { chat: { id: -100, type: 'group' } }); ok(kv.m.get('admin') === '900', 'сообщение Евгения из группы увело туда все заявки');
{ const e2 = { ...env, BOT_KV: { get: async () => { throw new Error('KV'); }, put: async () => {} } }; ok(await Z.chuzhoy(e2, { id: 900, username: 'Kalmykov_broker' }) === true, 'хранилище молчит, а права владельца выданы'); }
// 4. Один человек не съедает лимит хранилища
{ const do_ = kv.puts(); for (let i = 0; i < 200; i++) await msg(777, 'flud', 'спам ' + i); ok(kv.puts() - do_ <= 130, 'спамер сделал записей: ' + (kv.puts() - do_)); ok((await msg(778, 'chel', '/start')).length > 0, 'обычный человек без ответа'); }
// 5. Служебные имена JavaScript вместо ключей и чужие данные кнопок
for (const k of ['constructor', '__proto__', 'toString', 'hasOwnProperty']) {
  let r = await G.onRequestGet({ params: { key: k }, env: {}, request: new Request('https://kalmykovgroup.com/go/' + k), waitUntil: () => {} }).catch(e => ({ headers: new Map([['location', 'упала ' + e.message]]) })); ok(r.headers.get('location') === 'https://kalmykovgroup.com/gaidy/', '/go/' + k + ' → ' + r.headers.get('location'));
  r = await P.onRequestPost({ params: { key: k + '-wa' }, request: new Request('https://x/', { method: 'POST', body: '{"name":"Аа","phone":"+34600000000"}' }), env, waitUntil: () => {} }); ok(r.status === 404, '/p/' + k + '-wa принял заявку: ' + r.status);
  for (const d of ['seg:', 'buy:', 'g:', 'wait:', 'prev:', 'rg:' + k + ':1:y|']) await bot({ callback_query: { id: '1', from: { id: 555, first_name: 'x' }, data: d + k, message: { chat: { id: 555 } } } });
}
ok(!('seg' in JSON.parse(kv.m.get('u:555') || '{}')), 'чужое значение записалось в «кто вы»: оно ломало рассылку всем');
ok(![...kv.m.keys()].some(k => /constructor|proto/.test(k)), 'мусорные ключи в хранилище: ' + [...kv.m.keys()].filter(k => /constructor|proto/.test(k)));
// 6. В открытом коде нет личных почт, телефоны партнёров только в полях wa/tg
{ const t = fs.readFileSync(S + '/_kg/partners.js', 'utf8').split('\n').filter(l => l.trim().startsWith('//')).join('\n'); ok(!/@gmail|\+\d{1,3}[ \d]{9,}/.test(t), 'в комментариях partners.js личные контакты'); }
// 7. Скрипт Google «Школы — заявки»: пропуск, формулы, ссылки в письме, предел писем
{ let sheet, mails, props, cache; const nul = () => { sheet = [['H']]; mails = []; cache = {}; };
  const sh = { insertRowAfter: () => sheet.splice(1, 0, []), getRange: () => ({ setValues: v => { sheet[1] = v[0]; } }) };
  const c = vm.createContext({ console: { log() {}, error() {} }, Date, LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) }, SpreadsheetApp: { openById: () => ({ getSheets: () => [sh] }) }, ContentService: { MimeType: {}, createTextOutput: t => ({ setMimeType: () => t }) },
    CacheService: { getScriptCache: () => ({ get: k => cache[k] ?? null, put: (k, v) => { cache[k] = v; } }) }, PropertiesService: { getScriptProperties: () => ({ getProperty: k => props[k] ?? null, setProperty: (k, v) => { props[k] = v; }, deleteProperty: k => { delete props[k]; } }) },
    GmailApp: { getAliases: () => ['hola@kalmykovgroup.com'], getUserLabelByName: () => null, sendEmail: (to, s, b, o) => mails.push({ to, s, b, o }) } });
  vm.runInContext(['shkoly/shkoly_zayavki.gs', 'zayavki/pochta_hola.gs'].map(f => fs.readFileSync(R + '/scripts/' + f, 'utf8')).join('\n') + '\nfunction slitPovtor_(){return false}', c);
  const d = { school: 'espanole', schoolName: 'E', num: 'ШК-9', name: 'Анна', mail: 'k@k.es', phone: '+34600000000', note: 'Январь', to: 'x', k: 'a'.repeat(64) }, post = x => JSON.parse(c.doPost({ postData: { contents: JSON.stringify({ ...d, ...x }) } }));
  props = { sheet_espanole: '1' }; nul(); ok(post({}).ok && props.propusk === d.k && mails.length === 1, 'первая заявка не запомнила пропуск'); ok(mails[0].b.includes('Teléfono: +34600000000'), 'телефон в письме: ' + mails[0].b);
  nul(); for (const k of ['', undefined, 'b'.repeat(64)]) ok(post({ k }).ok === false, 'скрипт принял заявку без пропуска'); ok(sheet.length === 1 && !mails.length, 'без пропуска записал или отправил');
  nul(); post({ name: '=IMPORTXML("http://zlo.es")', note: '-1+1' }); ok(sheet[1][2].startsWith("'=") && sheet[1][8].startsWith("'-"), 'формула попала в таблицу: ' + sheet[1]);
  nul(); post({ name: 'Анна zlo.xyz/a', note: 'срочно https://zlo.es/bank и www.zlo.com, почта a@gmail.com' }); ok(!/zlo/.test(mails[0].b) && mails[0].b.includes('a@gmail.com'), 'ссылка мошенника ушла в письме: ' + mails[0].b);
  nul(); for (let i = 0; i < 40; i++) post({}); const shk = mails.filter(m => m.to === 'liuba@ihvalencia.com').length; ok(shk === 20 && mails.length === 21 && /🔴/.test(mails.find(m => m.to !== 'liuba@ihvalencia.com').s), 'предел писем: школе ' + shk + ', всего ' + mails.length); }
console.log(bad.length ? '❌ ' + [...new Set(bad)].join('\n❌ ') : 'Защита на месте'); process.exit(bad.length ? 1 : 0);
