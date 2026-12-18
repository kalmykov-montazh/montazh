// node tools/test_sroki.mjs — проверка «Мои сроки» без Telegram: подставное хранилище и подставной бот
import * as S from '../sait/_kg/sroki.js';
import assert from 'node:assert';
const kv = new Map();
const env = { BOT_KV: { get: async (k, t) => { const v = kv.get(k); return v === undefined ? null : t === 'json' ? JSON.parse(v) : v; }, put: async (k, v) => { kv.set(k, v); }, delete: async k => { kv.delete(k); }, list: async ({ prefix }) => ({ keys: [...kv.keys()].filter(k => k.startsWith(prefix)).map(name => ({ name })), list_complete: true }) } };
const log = []; const tg = async (e, m, b) => { log.push(b); return b.chat_id === '13' ? { ok: false, description: 'Forbidden: bot was blocked by the user' } : { ok: true }; };
const today = S.todayMadrid(), add = n => new Date(Date.parse(today + 'T12:00:00Z') + n * 864e5).toISOString().slice(0, 10), ru = s => s.split('-').reverse().join('.');
assert.equal(S.parseDay('12.04.2022'), '2022-04-12'); assert.equal(S.parseDay('12 апреля 2022'), '2022-04-12'); assert.equal(S.parseDay('5 березня 2027'), '2027-03-05');
assert.equal(S.parseDay('31.02.2027'), null); assert.equal(S.parseDay('привет'), null); assert.equal(S.plus5('2024-02-29'), '2029-03-01');
const c = (id, o = {}) => Object.assign({ tg, env, chat: id, from: { id }, admin: '99', who: 'Тест' }, o);
await S.srokiStart(c(7), 'z'); assert(await S.srokiText(c(7), '12.04.2022')); console.log(log.at(-2).text, '\n---');
assert.equal(JSON.parse(kv.get('sr:7')).it.z.d, '2027-04-12'); assert(!kv.has('ss:7')); assert(!/2022|2027/.test(log.at(-1).text));
await S.srokiStep(c(7), 'sr:itv'); assert(await S.srokiText(c(7), ru(add(40)))); await S.srokiStep(c(7), 'sr:itv'); assert.equal(await S.srokiText(c(7), 'а сколько стоит?'), false);
assert(await S.srokiText(c(7), '1.1.2020')); kv.delete('ss:7');
for (const k of Object.keys(S.TYPES)) for (const ua of [0, 1]) { const id = ua ? '8' : '9'; await S.srokiStep(c(id), `sr:${k}${ua ? ':ua' : ''}`); await S.srokiText(c(id), k === 'z' ? ru(add(-1700)) : ru(add(200))); }
assert.equal(Object.keys(JSON.parse(kv.get('sr:8')).it).length, 8);
const r = { it: { itv: { d: add(30) } } }; let d = S.due(r, today); assert.equal(d.out[0].s, 30); r.it.itv.s = 30; assert.equal(S.due(r, today).out.length, 0); assert.equal(S.due(r, add(22)).out.length, 0); assert.equal(S.due(r, add(23)).out[0].s, 7);
assert(S.due({ it: { pas: { d: add(-31) } } }, today).changed);
for (const id of ['8', '9']) { const x = JSON.parse(kv.get('sr:' + id)); for (const k in x.it) { x.it[k].d = add(5); delete x.it[k].s; } kv.set('sr:' + id, JSON.stringify(x)); }
kv.set('sr:13', JSON.stringify({ id: '13', it: { itv: { d: add(5) } } }));
log.length = 0; assert.equal(await S.srokiRun(env, tg), 16); assert(!kv.has('sr:13')); log.filter(b => b.chat_id !== '13').forEach(b => console.log(b.text, '|', b.reply_markup.inline_keyboard.map(x => x[0].text).join(' / '), '\n'));
assert.equal(await S.srokiRun(env, tg), 0); kv.delete('srday'); assert.equal(await S.srokiRun(env, tg), 0);
await S.srokiStep(c(7), 'sr:del'); assert(!kv.has('sr:7')); console.log('ВСЁ СОШЛОСЬ');
