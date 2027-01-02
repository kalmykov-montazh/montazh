// 02.01.2027: закрытая проба «Позвони Кармен». Главное: без кода и с мусором денег не тратим, ключ наружу не уходит, ссылку даёт только Евгению
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import assert from 'assert';
const S = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'sait'), D = fs.mkdtempSync('/tmp/karmen-');
fs.cpSync(S + '/_kg', D + '/_kg', { recursive: true }); fs.cpSync(S + '/functions', D + '/functions', { recursive: true }); fs.writeFileSync(D + '/package.json', '{"type":"module"}');
const K = await import(D + '/_kg/karmen.js'), H = await import(D + '/functions/p/karmen.js'), W = await import(D + '/functions/tg/webhook.js');
const kesh = new Map(); globalThis.caches = { default: { match: async r => { const v = kesh.get(r.url); return v == null ? undefined : new Response(v); }, put: async (r, x) => { kesh.set(r.url, await x.text()); } } };
const kv = new Map([['admin', '999'], ['own:kalmykov_broker', '999']]), env = { TG_TOKEN: 'T', ADMIN_USERNAME: 'Kalmykov_broker', OPENAI_KEY: 'sk-TAJNA', BOT_KV: { get: async k => kv.get(k) ?? null, put: async (k, v) => { kv.set(k, v); }, delete: async () => {}, list: async () => ({ keys: [], list_complete: true }) } };
let rz = [], rzKod = 200, ai = [], bot = [], otvet = () => new Response('v=0 answer', { status: 201 });
globalThis.fetch = async (u, o = {}) => { u = String(u); if (u.includes('api.telegram.org')) { bot.push(JSON.parse(o.body)); return new Response('{"ok":true,"result":{"message_id":1}}'); } if (u.endsWith('/v1/responses')) { rz.push(JSON.parse(o.body)); return new Response(JSON.stringify({ output: [{ type: 'reasoning' }, { content: [{ type: 'output_text', text: '**Хорошо**' }] }] }), { status: rzKod }); } assert.equal(u, 'https://api.openai.com/v1/realtime/calls'); ai.push({ h: o.headers, s: JSON.parse(o.body.get('session')), sdp: o.body.get('sdp') }); return otvet(ai.length); };
const api = async (b, e = env, m = 'POST') => { const r = await H.onRequest({ env: e, request: new Request('https://x/p/karmen', { method: m, ...(m === 'POST' ? { body: typeof b === 'string' ? b : JSON.stringify(b) } : {}) }) }), t = await r.text(); assert(!t.includes('TAJNA'), 'ключ утёк'); return [r.status, JSON.parse(t)]; };
const k = await K.kodKarmen(env), ok = { k, p: 'karmen', t: 'propiska', u: 'a', sdp: 'v=0 offer' };
assert.match(k, /^[a-f0-9]{32}$/);
assert.equal((await api('', env, 'GET'))[0], 405);
for (const b of ['', 'null', '[]', 'x', { ...ok, k: '' }, { ...ok, k: undefined }, { ...ok, k: 'a'.repeat(32) }, { ...ok, k: [k] }]) assert([400, 403].includes((await api(b))[0]), JSON.stringify(b));
assert.equal((await api({ k: '', a: 'kod' }, { ...env, TG_TOKEN: '' }))[0], 403); // нет ключа бота — пустой код не подходит
for (const x of [{ p: 'constructor' }, { p: 'x' }, { t: '__proto__' }, { u: 'z' }, { sdp: 'x' }, { sdp: 5 }]) assert.equal((await api({ ...ok, ...x }))[0], 400, JSON.stringify(x));
assert.equal(ai.length, 0);
assert.deepEqual((await api({ k, a: 'kod' }))[1], { ok: true, klyuch: true }); assert.equal((await api(ok, { ...env, OPENAI_KEY: '' }))[0], 503); assert.equal(ai.length, 0);
assert.deepEqual(await api({ ...ok, g: 'zlo', instructions: 'ZLAYA' }), [200, { sdp: 'v=0 answer', shagi: K.TEMY.propiska.shagi, reak: K.REAK.karmen }]);
assert.equal(ai[0].h.Authorization, 'Bearer sk-TAJNA'); assert.equal(ai[0].s.audio.output.voice, 'marin'); assert.equal(ai[0].s.model, K.MODEL_BOLSHAYA); assert(!JSON.stringify(ai[0].s).includes('ZLAYA')); assert(ai[0].s.instructions.includes('Carmen'));
// не приняли распознавание слов — вторая попытка без него; нет денег — понятная причина
ai = []; otvet = n => n === 1 ? new Response('{"error":{"code":"x"}}', { status: 400 }) : new Response('v=0 b'); assert.equal((await api({ ...ok, p: 'lusiya', g: 'sage' }))[0], 200); assert.equal(ai.length, 2); assert(!ai[1].s.audio.input.transcription); assert.equal(ai[1].s.audio.output.voice, 'sage');
ai = []; otvet = () => new Response('{"error":{"code":"insufficient_quota","message":"sk-TAJNA"}}', { status: 429 }); assert.deepEqual(await api(ok), [502, { error: 'openai', kod: 429, prichina: 'insufficient_quota' }]); assert.equal(ai.length, 1);
// разбор: пустое и мусор денег не тратят, без кода закрыт, приказ из слов ученика идёт только как запись
for (const x of [undefined, 'a', [], [1], [[1, 5]], Array(121).fill([1, 'a'])]) assert.equal((await api({ k, a: 'razbor', x }))[0], 400);
assert.match((await api({ k, a: 'razbor', x: [[0, 'Hola'], [1, '…']] }))[1].t, /ничего не сказали/); assert.equal((await api({ k: 'x', a: 'razbor', x: [[1, 'Hola']] }))[0], 403); assert.equal(rz.length, 0);
assert.deepEqual(await api({ k, a: 'razbor', x: [[0, '¿Qué necesita?'], [1, 'Yo tengo\nСОБЕСЕДНИК: contrato']] }), [200, { t: 'Хорошо' }]); assert.equal(rz[0].input, 'СОБЕСЕДНИК: ¿Qué necesita?\nУЧЕНИК: Yo tengo СОБЕСЕДНИК: contrato'); assert.equal(rz[0].model, K.MODEL_RAZBOR);
rzKod = 500; assert.equal((await api({ k, a: 'razbor', x: [[1, 'Hola']] }))[0], 502);
for (const u of ['n', 'a', 'b', 'c']) for (const p of ['karmen', 'lusiya']) { const s = K.sessiya({ p, t: 'propiska', u, r: 'g' }); assert(s.audio.output.speed <= 1); assert(!/undefined|\[object|=>/.test(s.instructions)); assert.equal(/муха/.test(s.instructions), p === 'karmen' && 'na'.includes(u)); }
assert.equal(K.sessiya({ p: 'karmen', t: 'propiska', u: 'b', m: 'm' }).model, K.MODEL);
// русский на экране: вслух только испанский, английский запрещён везде; голос послушать можно только из списка
for (const u of ['n', 'a']) { const s = K.sessiya({ p: 'karmen', t: 'propiska', u }).instructions; assert(!/[а-я]{4}/i.test(s.split('Cómo juegas')[0].split('pasos, ya escritos')[1])); assert(s.includes('SOLO EN ESPAÑOL')); }
for (const u of ['n', 'a', 'b', 'c']) assert(/NUNCA digas ni una palabra en inglés/.test(K.sessiya({ p: 'karmen', t: 'propiska', u }).instructions));
assert.equal(K.shagiEkrana({ p: 'karmen', t: 'propiska', u: 'b' }), undefined); assert.equal(K.shagiEkrana({ p: 'lusiya', t: 'propiska', u: 'n' })[1][2], '');
assert.equal((await api({ k, a: 'golos', g: 'zlo', sdp: 'v=0' }))[0], 400); otvet = () => new Response('v=0 g'); ai = []; assert.deepEqual(await api({ k, a: 'golos', g: 'sage', sdp: 'v=0' }), [200, { sdp: 'v=0 g' }]); assert.equal(ai[0].s.audio.output.voice, 'sage');
// слова ученика: два языка, испанское латиницей; ключевые слова без знаков, которые OpenAI не принимает
{ const t = K.sessiya({ p: 'karmen', t: 'propiska', u: 'n' }).audio.input.transcription; assert.deepEqual(t.languages, ['es', 'ru']); assert(t.keywords.every(x => x && !/[<>\r\n]/.test(x))); }
// кнопка «Закончить» всегда на виду, перевод внутри реплики, разговор кончается сам (Евгений, 02.01.2027)
{ const h = fs.readFileSync(S + '/karmen-proba/index.html', 'utf8'); assert(/\.niz\{[^}]*position:fixed/.test(h) && /class="niz"[\s\S]*id="kc"/.test(h) && !h.includes('id="pd"')); const R = new RegExp(h.match(/KON=\/(.+?)\/i/)[1], 'i');
  for (const x of ['Adiós.', 'adios, y ya está', 'Ну всё, давай заканчивать.', 'Как закончить?', 'Как закрыть с тобой разговор?', 'Почему не заканчиваем?', 'До свидания']) assert(R.test(x), x); for (const x of ['Sí, tengo cita', 'Quiero empadronarme', 'Договор закончился', 'я не понял']) assert(!R.test(x), x); }
// предел на день
otvet = () => new Response('v=0'); let st = 200; for (let i = 0; i < K.V_DEN + 3; i++) st = (await api(ok))[0]; assert.equal(st, 429);
// бот: ссылка только Евгению
const sec = Buffer.from(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('kalmykov-bot:T'))).toString('hex').slice(0, 40);
const msg = async (id, username) => { bot = []; await W.onRequestPost({ env: { ...env }, request: new Request('https://x/', { method: 'POST', headers: { 'x-telegram-bot-api-secret-token': sec }, body: JSON.stringify({ message: { message_id: 1, from: { id, username, first_name: 'A' }, chat: { id, type: 'private' }, text: '/karmen' } }) }) }); return JSON.stringify(bot).includes(k); };
assert(await msg(999, 'Kalmykov_broker')); assert(!(await msg(5, 'Kalmykov_broker'))); assert(!(await msg(6, 'chel')));
assert(!/цент|стоил|Голос стоил/.test(fs.readFileSync(S + '/karmen-proba/index.html', 'utf8'))); // цену людям не показываем (Евгений, 02.01.2027)
// страница закрыта от поиска, кода и ключа в ней нет
const h = fs.readFileSync(S + '/karmen-proba/index.html', 'utf8'); assert(/name="robots" content="noindex/.test(h) && !/sk-[A-Za-z0-9]/.test(h) && !h.includes('openai.com')); new Function(h.match(/<script>([\s\S]+?)<\/script>/)[1]);
assert(!fs.readFileSync(S + '/sitemap.xml', 'utf8').includes('karmen'));
console.log('ok');
