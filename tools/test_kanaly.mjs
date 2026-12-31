// 23.12.2026 (Евгений: «чтобы такого больше не было»): каналы Telegram, рассылки бота и ссылки /go/ без настоящего Telegram.
// Запуск: node tools/test_kanaly.mjs. Проверяет: пост выходит один раз; при сбое хранилища не уходит ничего и ничего не удаляется;
// сломанный пост не выходит; все прошлые посты проходят проверку; каждая ссылка /go/ на сайте и в рекламе куда-то ведёт.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { webcrypto as wc } from 'crypto';
const S = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'sait'), D = fs.mkdtempSync('/tmp/kan-');
fs.cpSync(S + '/functions', D + '/functions', { recursive: true }); fs.cpSync(S + '/_kg', D + '/_kg', { recursive: true }); fs.writeFileSync(D + '/package.json', '{"type":"module"}');
globalThis.crypto ??= wc;
const MW = await import(D + '/functions/_middleware.js'), N = await import(D + '/functions/tg/news-sync.js'), E = await import(D + '/functions/tg/econ-sync.js');
const DR = await import(D + '/functions/tg/drip.js'), GO = await import(D + '/functions/go/[key].js'), { slomano } = await import(D + '/_kg/strogo.js');
const { TOPIC_NEWS, TOPIC_ECON, ROTA } = await import(D + '/_kg/ads.js');
const bad = []; const ok = (c, t) => { if (!c) bad.push(t); };
const news = JSON.parse(fs.readFileSync(S + '/novosti/_data.json')), econ = JSON.parse(fs.readFileSync(S + '/ekonomika/_data.json'));

// среда: хранилище с выбором сбоя, Telegram-пустышка, часы
const RealDate = Date; let T0;
const clock = iso => { T0 = RealDate.parse(iso); globalThis.Date = class extends RealDate { constructor(...a) { super(...(a.length ? a : [T0])); } static now() { return T0; } }; };
const kv = (init, fail = '') => { const m = new Map(Object.entries(init)); const f = op => { if (fail.includes(op)) throw new Error('KV ' + op); };
  return { m, get: async (k, t) => { f('get'); const v = m.get(k); return v == null ? null : t === 'json' ? JSON.parse(v) : v; }, put: async (k, v) => { f('put'); m.set(k, String(v)); }, delete: async k => { f('del'); m.delete(k); },
    getWithMetadata: async k => ({ value: m.get(k) ?? null }), list: async ({ prefix = '' } = {}) => { f('list'); return { keys: [...m.keys()].filter(k => k.startsWith(prefix)).map(name => ({ name })), list_complete: true }; } }; };
globalThis.PAUZA_FOTO = 0; let bezFoto = () => false; // bezFoto(тело) — Telegram «не нашёл» фото
let calls = [], tgOk = true, D_NEWS = news, D_ECON = econ, D_WEEK = {};
globalThis.fetch = async (u, o = {}) => { u = String(u);
  if (u.includes('api.telegram.org')) { calls.push([u.split('/').pop(), typeof o.body === 'string' ? JSON.parse(o.body) : {}]); if (/sendRich|sendPhoto/.test(u) && bezFoto(o.body)) return new Response(JSON.stringify({ ok: false, description: 'Bad Request: RICH_MESSAGE_PHOTO_NO_MEDIA_FOUND' })); return new Response(JSON.stringify(tgOk ? { ok: true, result: { message_id: 1000 + calls.length } } : { ok: false, description: 'проба' })); }
  if (o.method === 'HEAD') return new Response(''); if (u.includes('nedelya/_data')) return new Response(JSON.stringify(D_WEEK)); if (u.includes('ekonomika/_data')) return new Response(JSON.stringify(D_ECON)); if (u.includes('novosti/_data')) return new Response(JSON.stringify(D_NEWS)); return new Response('{}', { status: 404 }); };
globalThis.caches = { default: { match: async () => null, put: async () => {} } };
async function go(mod, url, store) { calls = []; const env = { TG_TOKEN: 'T', NEWS_CHANNEL: '@ispaniya_zakony', ADMIN_USERNAME: 'z', BOT_KV: store };
  const ctx = { env, request: new Request('https://kalmykovgroup.com' + url), waitUntil() {} }; ctx.next = () => mod.onRequestGet(ctx); const r = await MW.onRequest(ctx); return { status: r.status, text: await r.text(), calls }; }
const sends = c => c.filter(x => /^send/.test(x[0])), dels = c => c.filter(x => /^delete|^edit/.test(x[0]));

// 1. новости
const n1 = { ...Object.values(news).filter(x => x.published && x.img).sort((a, b) => RealDate.parse(b.published) - RealDate.parse(a.published))[0], published: '2026-12-22T09:00:00+01:00' };
if (n1.extra) { n1.extra = { ...n1.extra }; delete n1.extra.tg; } // 26.12.2026: у свежей новости бывает свой текст для канала, образцу он не нужен, проверяется отдельно ниже
D_NEWS = { a: n1 }; clock('2026-12-22T14:00:00+01:00');
let st = kv({}), r = await go(N, '/tg/news-sync', st); ok(sends(r.calls).length === 1, 'новость не вышла: ' + r.text);
ok(dels(r.calls).length === 0, 'робот новостей что-то удаляет или правит сам');
clock(new RealDate(T0 + 3 * 3600e3).toISOString()); r = await go(N, '/tg/news-sync', st); ok(sends(r.calls).length === 0, 'новость вышла второй раз');
// то, что уже стоит в канале, остаётся на месте при любом сбое
const full = { ['msg:' + n1.slug]: '5', ['news:' + n1.slug]: 'x', 'msg:drugaya': '6' };
for (const f of ['get', 'put', 'get put', 'list', 'get put del list']) { st = kv(f.includes('get') ? full : { 'msg:drugaya': '6' }, f); r = await go(N, '/tg/news-sync', st);
  if (f !== 'list') ok(sends(r.calls).length === 0, `новости: сбой «${f}», а пост ушёл`); ok(dels(r.calls).length === 0, `новости: сбой «${f}», и робот удаляет посты`); }
tgOk = false; st = kv({}); r = await go(N, '/tg/news-sync', st); ok(!st.m.has('news:' + n1.slug), 'новость не ушла, а отметка осталась'); tgOk = true;
D_NEWS = { a: { ...n1, paras: [['@фото-тема: дом'], ...n1.paras] } }; r = await go(N, '/tg/news-sync', kv({})); ok(sends(r.calls).length === 0, 'вышла новость со служебной строкой');
D_NEWS = { a: { ...n1, extra: { tg: ['Свой заголовок для канала', '@фото-тема: дом', 'Абзац для канала'] } } }; r = await go(N, '/tg/news-sync', kv({})); ok(sends(r.calls).length === 0, 'вышел свой текст для канала со служебной строкой');

// 24.12.2026 (Евгений: «фотография идёт не на всю ширину»): в канал уходит только горизонтальная копия, даже когда своего фото нет
const pics = c => [...JSON.stringify(sends(c)).matchAll(/<img src=\\"([^"\\]+)/g)].map(m => m[1]);
const shirokoe = (c, t) => { const p = pics(c); ok(p.length && p.every(u => !u.includes('/novosti/img/')), t + ': ушло негоризонтальное фото ' + p); };
D_NEWS = { a: n1 }; r = await go(N, '/tg/news-sync', kv({})); shirokoe(r.calls, 'новость со своим фото');
for (const s of ['aa', 'bb', 'cc', 'dd']) { D_NEWS = { ...news, z: { ...n1, img: '', slug: s } }; for (const k in D_NEWS) if (k !== 'z') D_NEWS[k] = { ...D_NEWS[k], published: '2026-11-01T09:00:00+01:00' };
  r = await go(N, '/tg/news-sync', kv({})); shirokoe(r.calls, 'новость без своего фото'); }
for (const x of Object.values(news).filter(x => x.img)) ok(fs.existsSync(S + x.img.replace('/img/', '/img-wide/')), 'нет горизонтальной копии фото: ' + x.slug);
D_NEWS = { a: n1 }; clock('2026-12-22T01:53:00Z'); D_NEWS.a = { ...n1, published: '2026-12-21T21:47:00+01:00' }; r = await go(N, '/tg/news-sync', kv({})); ok(sends(r.calls).length === 0, 'обычная новость вышла ночью');
D_NEWS.a = { ...D_NEWS.a, emo: '🚨' }; r = await go(N, '/tg/news-sync', kv({})); ok(sends(r.calls).length === 1, 'сильная новость ночью не вышла');
clock('2026-12-22T14:00:00+01:00');
ok(N.vid({ title: '15 декабря: инфляция упала', paras: [] }).title === 'Инфляция упала', 'дата в заголовке канала осталась');
// 26.12.2026: свой текст для канала идёт целиком, вместо текста из Facebook
D_NEWS = { a: { ...n1, extra: { tg: ['Свой заголовок для канала', ...[1, 2, 3, 4, 5, 6].map(i => 'Абзац номер ' + i + ' для канала, он должен дойти до читателя целиком')] } } };
r = await go(N, '/tg/news-sync', kv({})); { const t = JSON.stringify(sends(r.calls)); ok(t.includes('Свой заголовок для канала') && t.includes('Абзац номер 6'), 'свой текст для канала не вышел целиком'); }
// 31.12.2026: заголовок обещал бензин, а абзац о нём отрезался
{ const a = 'Минимальная зарплата растёт, и это видно в расчётном листке. '.repeat(5), v = N.vyborka({ title: 'С 1 января зарплата 1 286 €, бензин подорожает', paras: [[a], [a], [a], [a], ['Скидка на бензин меньше']] });
  ok(v.length < 5 && v.at(-1) === 'Скидка на бензин меньше', 'тема из заголовка не дошла до канала: ' + v.length); }
// 31.12.2026: легализация людей — юристы, легализация денег — перевод денег
{ const { pickAd } = await import(D + '/_kg/ads.js'); for (const ek of [false, true]) { ok(pickAd('На легализацию подали 1,17 млн заявлений', '', 0, ek)[0] === 'yuristy', 'под легализацией людей не юристы');
  ok(pickAd('Легализация денег из Украины', '', 0, ek)[0] === 'legalizaciya', 'под легализацией денег не перевод денег'); } }
const dl = N.vid({ title: 'Список продуктов с ядовитыми семенами снова вырос. ' + 'После курицы добавили смесь перцев. '.repeat(3), paras: [['х']] }); ok(dl.title.length < 60 && dl.paras.length === 2, 'длинный заголовок не делится');
// 24.12.2026: пост недели (воскресенье 11:00): строка «перешлите» от робота или общая, закреп нового, снятие прошлого, второй раз не выходит
{ D_NEWS = { a: { ...n1, published: '2026-12-20T09:00:00+01:00' } }; clock('2026-12-27T11:20:00+01:00');
  D_WEEK = { day: '2026-12-27', title: 'Пенсии и электрички, что важно до 3 января', budet: [{ d: '29 декабря', t: 'Пенсионерам придёт прибавка' }], bylo: [{ slug: n1.slug, t: 'Новость недели' }], img: n1.img, pereshli: 'Перешлите тем, кто едет на праздники.' };
  st = kv({ 'week:pin': '77' }); r = await go(N, '/tg/news-sync', st); const wk = sends(r.calls), html = JSON.stringify(wk);
  ok(wk.length === 1 && html.includes('Перешлите тем, кто едет на праздники<'), 'пост недели: нет строки «перешлите» от робота ' + r.text);
  ok(r.calls.some(c => c[0] === 'pinChatMessage') && r.calls.some(c => c[0] === 'unpinChatMessage' && c[1].message_id === 77), 'пост недели: не закреплён или прошлый не снят');
  r = await go(N, '/tg/news-sync', st); ok(sends(r.calls).length === 0, 'пост недели вышел второй раз');
  D_WEEK = { ...D_WEEK, pereshli: '' }; r = await go(N, '/tg/news-sync', kv({})); ok(JSON.stringify(sends(r.calls)).includes(N.PERESHLI), 'пост недели без строки робота: нет общей «перешлите»');
  D_WEEK = {}; D_NEWS = { a: n1 }; clock('2026-12-22T14:00:00+01:00'); }
ok(N.rubric({ title: 'Гордо достался номеру', desc: 'Сегодня пропели' }) !== '🚨', 'мигалка ставится по слову «сегодня»');
ok(slomano('Заголовок новости тут', ['т'.repeat(90), 'вычет растёт, потолок с 2 000 до']), 'проверка не видит оборванный текст');

// 2. экономика и анонс
const e1 = { ...econ[econ.length - 1], news: true, added: new RealDate(T0 - 3600e3).toISOString() }; D_ECON = [e1];
st = kv({ nlast: String(T0 - 3 * 3600e3), 'eteaser-at': String(T0 - 9 * 3600e3) }); r = await go(E, '/tg/econ-sync?teaser=1', st);
ok(sends(r.calls).length === 2, 'экономика и анонс: ждали 2 сообщения, ушло ' + sends(r.calls).length + ' ' + r.text);
const tz = sends(r.calls)[1]; ok(tz && /t\.me\/ispaniya_ekonomika\/\d+/.test(JSON.stringify(tz[1])), 'анонс не ведёт на сам пост');
r = await go(E, '/tg/econ-sync?teaser=1', st); ok(sends(r.calls).length === 0, 'экономика вышла второй раз');
for (const f of ['get', 'put', 'get put']) { r = await go(E, '/tg/econ-sync?teaser=1', kv({}, f)); ok(sends(r.calls).length === 0, `экономика: сбой «${f}», а пост ушёл`); }
tgOk = false; st = kv({}); await go(E, '/tg/econ-sync', st); ok(!st.m.has('econ:' + e1.slug), 'экономика не ушла, а отметка осталась'); tgOk = true;
D_ECON = [{ ...e1, paras: ['@фото-тема: дом', ...e1.paras] }]; r = await go(E, '/tg/econ-sync', kv({})); ok(sends(r.calls).length === 0, 'вышла экономика со служебной строкой');

// 26.12.2026: пост про свет вышел без фото (картинка ещё не открылась у Telegram). Один сбой — вторая попытка, полный сбой — пост ждёт, текстом без фото не выходит
const sFotom = c => sends(c).every(x => x[0] === 'sendPhoto' ? x[1].photo : /<img src=/.test((x[1].rich_message || {}).html || ''));
for (const [imya, mod, url, klyuch] of [['экономика', E, '/tg/econ-sync', 'econ:' + e1.slug], ['новость', N, '/tg/news-sync', 'news:' + n1.slug]]) {
  D_ECON = [e1]; D_NEWS = { a: n1 }; let raz = 0; bezFoto = () => raz++ === 0; st = kv({}); r = await go(mod, url, st);
  ok(sends(r.calls).length === 2 && st.m.has(klyuch) && sFotom(r.calls), imya + ': после одного сбоя фото пост не вышел со второй попытки ' + r.text);
  bezFoto = () => true; st = kv({}); r = await go(mod, url, st);
  ok(!st.m.has(klyuch) && sFotom(r.calls), imya + ': фото нет совсем, а пост вышел без него ' + r.text);
  bezFoto = () => false; r = await go(mod, url, st); ok(st.m.has(klyuch), imya + ': после сбоя фото пост не вышел на следующем заходе ' + r.text); }
{ bezFoto = () => false; const e2 = { ...e1, slug: 'vtoroy' }; D_ECON = [e1, e2]; st = kv({ ['efail:' + e1.slug]: '1' }); await go(E, '/tg/econ-sync', st); ok(st.m.has('econ:vtoroy'), 'экономика: пост без фото держит всю очередь'); D_ECON = [e1]; }

// 3. бот: напоминания людям
clock('2026-12-22T11:00:00Z'); const chel = { 'u:1': JSON.stringify({ id: '1', guides: ['chek'], c1: T0 - 1000, first: '2026-12-01' }) };
st = kv(chel); r = await go(DR, '/tg/drip', st); ok(sends(r.calls).length === 1, 'напоминание бота не ушло: ' + sends(r.calls).length); r = await go(DR, '/tg/drip', st); ok(sends(r.calls).length === 0, 'напоминание бота ушло второй раз');
r = await go(DR, '/tg/drip', kv(chel, 'put')); ok(sends(r.calls).length === 0, 'бот шлёт людям, хотя хранилище не пишет');
globalThis.Date = RealDate;

// 4. все прошлые посты проходят проверку
for (const x of Object.values(news).filter(x => x.published)) { const b = slomano(x.title, x.paras); if (b) bad.push('новость ' + x.slug + ': ' + b); }
for (const x of econ) { const b = slomano(x.title, x.paras); if (b) bad.push('экономика ' + x.slug + ': ' + b); }
ok(slomano('Самый дорогой час с 18 до 19', ['@фото-тема: дома, вечерние улицы города', 'т'.repeat(90)]), 'проверка не видит служебную строку');

// 5. ссылки /go/
const keys = new Set([...ROTA.map(x => x[0]), ...TOPIC_NEWS.map(x => x[1]), ...TOPIC_ECON.map(x => x[1])]);
for (const f of fs.readdirSync(S, { recursive: true })) if (String(f).endsWith('.html')) for (const m of fs.readFileSync(path.join(S, String(f)), 'utf8').matchAll(/(?:href="|kalmykovgroup\.com)\/go\/([A-Za-z0-9_-]+)["?&]/g)) keys.add(m[1]);
for (const key of keys) { const e = { BOT_KV: kv({}) }; const x = await GO.onRequestGet({ params: { key }, env: e, request: new Request('https://kalmykovgroup.com/go/' + key + '?src=site'), waitUntil() {} }); const l = x.headers.get('location') || '';
  if (x.status !== 302 || !/^https:\/\//.test(l) || (l === 'https://kalmykovgroup.com/gaidy/')) bad.push('ссылка /go/' + key + ' никуда не ведёт: ' + x.status + ' ' + l); }
// 29.12.2026: пост «один отель, две цены» — ссылка из Facebook открывает сам отель с датами, а не бот; дата прошла — тот же отель на будущие дни
{ const x = await GO.onRequestGet({ params: { key: 'otel-lp214874-990212-2' }, env: { BOT_KV: kv({}) }, request: new Request('https://kalmykovgroup.com/go/otel-lp214874-990212-2?src=fbp1229n'), waitUntil() {} }); const l = x.headers.get('location') || '';
  ok(l.startsWith('https://hotels.kalmykovgroup.com/hotels/lp214874?checkin=2099-02-12&checkout=2099-02-14&'), 'ссылка на отель из поста: ' + l);
  ok(GO.otelUrl('lp1d813', '270205', 2, 'ru', new Date('2027-02-06T10:00:00Z')).includes('checkin=2027-02-20&checkout=2027-02-22'), 'ссылка на отель: прошедшая дата'); }
{ const { pickAd, channelFoot } = await import(D + '/_kg/ads.js'); const f = channelFoot(pickAd('квартира', 'avto', '3', true, 'otel-lp214874-990212-1'), 'ek', []);
  ok(f.includes('/go/otel-lp214874-990212-1?src=ek') && f.includes('Этот отель сразу с датами'), 'канал экономики: нет ссылки на отель из поста ' + f); }
// 24.12.2026: Sputnik8 вёл на удалённую страницу Испании
{ const { strana } = await import(D + '/functions/go/tp/[[path]].js');
  { ok(/%2Fru%2Fvalencia/.test(strana('https://tp.media/r?marker=809770&u=https%3A%2F%2Fwww.sputnik8.com%2Fru%2Fspain')), 'Sputnik8 ведёт на удалённую страницу'); ok(strana('https://tp.media/r?marker=809770&u=https%3A%2F%2Fwww.airalo.com%2Fru%2Fspain').includes('spain'), 'чужая ссылка изменилась'); } }
// 24.12.2026: ES-ссылки ведут на испанский сайт партнёра; ссылка, застрявшая на tpk.ro (Avast), на страницы не возвращается
{ const { espanol } = await import(D + '/functions/go/tp/[[path]].js');
  ok(espanol('https://kiwitaxi.com/?tpo=1', '4SiOYekY') === 'https://kiwitaxi.com/es?tpo=1', 'Kiwitaxi ES не на испанском'); ok(espanol('https://x.sjv.io/c?u=https%3A%2F%2Fyesim.app%2F', 'yAGmI4AL').includes('yesim.app%2Fes%2F'), 'Yesim ES не на испанском'); ok(espanol('https://kiwitaxi.com/?tpo=1', 'MxN3zjHJ') === 'https://kiwitaxi.com/?tpo=1', 'чужой язык изменился');
  const ua = 'https://kalmykovgroup.com/ua', y = 'https://x.sjv.io/c?u=https%3A%2F%2Fyesim.app%2F';
  ok(espanol('https://yesim.tech/?pid=1', 'laKWgO1o') === 'https://yesim.tech/es/?pid=1', 'Yesim −20% ES не на испанском'); ok(espanol(y, 'PINKVK34').includes('yesim.app%2Fru%2F'), 'Yesim RU не на русском'); ok(espanol(y, 'PINKVK34', ua).includes('yesim.app%2Fuk%2F'), 'Yesim UA не на украинском'); ok(espanol('https://kiwitaxi.com/?tpo=1', 'MxN3zjHJ', ua) === 'https://kiwitaxi.com/ua?tpo=1', 'Kiwitaxi UA не на украинском'); }
// 26.12.2026: общая ссылка партнёра открывает город и язык статьи, метки на месте
{ const { gorod } = await import(D + '/_kg/goroda.js'); const { espanol } = await import(D + '/functions/go/tp/[[path]].js');
  const K = 'https://kalmykovgroup.com';
  for (const [loc, ref, zhdu] of [
    ['https://radicalstorage.com/?track_id=1-809770', '/en/guides/luggage-storage-valencia', 'https://radicalstorage.com/luggage-storage/valencia?track_id=1-809770'],
    ['https://radicalstorage.com/es?track_id=1', '/es/guias/aeropuerto-de-barcelona-al-centro', 'https://radicalstorage.com/es/consigna-equipaje/barcelona?track_id=1'],
    ['https://radicalstorage.com/?track_id=1', '/polezno/ua/kamery-hraneniya-v-valensii', 'https://radicalstorage.com/ru/kamery-hranenija/valensiya?track_id=1'],
    ['https://radicalstorage.com/?track_id=1', '/poezdki/', 'https://radicalstorage.com/ru/?track_id=1'],
    ['https://kiwitaxi.com/?tpo=1', '/en/guides/alicante-airport-to-benidorm', 'https://kiwitaxi.com/en/spain/alicante?tpo=1'],
    ['https://kiwitaxi.com/?tpo=1', '/polezno/kak-dobratsya-iz-aeroporta-valensii-v-tsentr', 'https://kiwitaxi.com/?tpo=1'],
    ['https://www.getyourguide.com/?partner_id=1', '/polezno/maskleta-na-falyas-v-valensii-gde-vstat', 'https://www.getyourguide.com/ru-ru/valencia-l49/?partner_id=1'],
    ['https://www.getyourguide.es/?partner_id=1', '/es/guias/aeropuerto-de-barcelona-al-centro', 'https://www.getyourguide.es/barcelona-l45/?partner_id=1'],
    ['https://www.awin1.com/cread.php?a=1&ued=https%3A%2F%2Fwww.viator.com%2Fes-ES%2F', '/es/guias/espana-en-10-dias-ruta-en-tren', 'https://www.awin1.com/cread.php?a=1&ued=https%3A%2F%2Fwww.viator.com%2Fes-ES%2FSpain%2Fd67-ttd'],
    ['https://tp.media/r?marker=809770&u=https%3A%2F%2Fwww.airalo.com%2F', '/en/guides/luggage-storage-valencia', 'https://tp.media/r?marker=809770&u=https%3A%2F%2Fwww.airalo.com%2F'],
    ['https://www.getyourguide.com/valencia-l49/-t965730/', '/en/guides/madrid', 'https://www.getyourguide.com/valencia-l49/-t965730/'],
    ['https://airalo.pxf.io/c/1?u=https%3A%2F%2Fwww.airalo.com%2Fspain-esim', '/poezdki/ua', 'https://airalo.pxf.io/c/1?u=https%3A%2F%2Fwww.airalo.com%2Fuk%2Fspain-esim'],
    ['https://airalo.pxf.io/c/1?u=https%3A%2F%2Fwww.airalo.com%2Fspain-esim', '/en/travel/', 'https://airalo.pxf.io/c/1?u=https%3A%2F%2Fwww.airalo.com%2Fspain-esim'],
    ['https://www.welcomepickups.com/?aff_track_id=1', '/es/viajes/', 'https://www.welcomepickups.com/es/?aff_track_id=1'],
    ['https://www.welcomepickups.com/?aff_track_id=1', '/es/guias/aeropuerto-de-madrid-al-centro', 'https://www.welcomepickups.com/es/madrid/?aff_track_id=1'],
    ['https://www.compensair.com/?sub_id=1', '/en/guides/spain-strikes-calendar', 'https://www.compensair.com/en/?sub_id=1'],
    ['https://www.economybookings.com/?btag=1', '/poezdki/', 'https://www.economybookings.com/ru?btag=1'],
    ['https://www.economybookings.com/?btag=1', '/en/travel/', 'https://www.economybookings.com/en?btag=1'],
    ['https://www.economybookings.com/?btag=1', '/es/viajes/', 'https://www.economybookings.com/es?btag=1'],
    ['https://radicalstorage.com/?track_id=1', '', 'https://radicalstorage.com/?track_id=1'],
  ]) { const x = gorod(loc, ref && K + ref); ok(x === zhdu, 'город партнёра: ' + ref + ' → ' + x + ', ждали ' + zhdu); }
}
// 29.12.2026: старые акционные ссылки Booking теряли нашу метку, на сайте только новые; украинские статьи не ведут на английский Simbye
for (const f of fs.readdirSync(S, { recursive: true })) if (/\.(html|md)$/.test(String(f)) && fs.statSync(path.join(S, String(f))).isFile()) { const x = fs.readFileSync(path.join(S, String(f)), 'utf8');
  if (/^en\//.test(String(f)) && /a=987640&(amp;)?c=3472925(?!&(amp;)?u=)/.test(x)) bad.push('Fit2Trip с английской страницы открывается по-испански, нужно &u=…/en: ' + f);
  if (/booking\/(GqE9VXhx|vxhWYW6W)/.test(x)) bad.push('Booking: старая ссылка без нашей метки: ' + f);
  if (/^polezno\//.test(String(f)) && /simbye\.com%2Fdiscount%2FKALMYKOV(?!%3F)/.test(x)) bad.push('Simbye открывается по-английски, нужно ?redirect=/ru: ' + f); }
// 24.12.2026: Yesim обещали «код покажется после перехода» и срок до 28.02, на сайте партнёра этого нет. Код пишем сами
for (const f of fs.readdirSync(S, { recursive: true })) if (/\.html$/.test(String(f)) && /code is shown after you click|código aparece al hacer clic/.test(fs.readFileSync(path.join(S, String(f)), 'utf8'))) bad.push('Yesim: код по ссылке не показывается, писать YESIMX: ' + f);
for (const f of fs.readdirSync(S, { recursive: true })) if (/\.(html|json)$/.test(String(f)) && fs.statSync(path.join(S, String(f))).isFile() && fs.readFileSync(path.join(S, String(f)), 'utf8').includes('kiwitaxi/BZ25O3ly')) bad.push('ссылка остаётся на tpk.ro (Avast): ' + f);
// 24.12.2026: робот и проверки накручивали клики в Travelpayouts (Omio, 837 за день). Человек всегда попадает к партнёру
{ const TP = await import(D + '/functions/go/tp/[[path]].js'), bylo = globalThis.caches, f0 = globalThis.fetch, M = new Map(); let kl = 0;
  globalThis.caches = { default: { match: async r => M.has(r.url) ? new Response(M.get(r.url)) : undefined, put: async (r, x) => { M.set(r.url, await x.text()); } } };
  globalThis.fetch = async () => { kl++; return new Response(null, { status: 302, headers: { Location: 'https://www.omio.com/?clickid=' + kl } }); };
  const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/140.0 Safari/537.36';
  const hod = async (ip, code = 'scakTqoP', q = '', ua = UA) => (await TP.onRequestGet({ params: { path: ['omio', code] }, request: new Request('https://kalmykovgroup.com/go/tp/omio/' + code + q, { headers: { 'User-Agent': ua, 'X-Forwarded-For': ip } }) })).headers.get('location') || '';
  let vse = true; const est = l => { if (!l.startsWith('https://www.omio.com/?clickid=')) vse = false; };
  est(await hod('1.1.1.1')); est(await hod('1.1.1.1')); ok(kl === 1, 'Travelpayouts: повтор одного человека дал новый клик');
  est(await hod('1.1.1.2')); ok(kl === 2, 'Travelpayouts: второй живой человек не засчитан');
  for (let i = 0; i < 20; i++) { est(await hod('2.2.2.' + i, 'scakTqoP', '?chk=1')); est(await hod('3.3.3.' + i, 'scakTqoP', '', 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)')); }
  ok(kl === 2, 'Travelpayouts: проверка ?chk=1 или робот дали клик: ' + kl);
  for (let i = 0; i < 837; i++) est(await hod('10.0.' + (i >> 8) + '.' + (i & 255))); ok(kl <= 12, 'Travelpayouts: накрутка со сменой адреса прошла, кликов ' + kl);
  for (let i = 0; i < 30; i++) est(await hod('4.4.4.4', 'code' + i)); for (let i = 0; i < 30; i++) est(await hod('5.5.5.5', 'code' + i)); ok(kl <= 12 + 30 + 8, 'Travelpayouts: обход всех ссылок с одного адреса дал кликов ' + kl);
  ok(vse, 'Travelpayouts: человек не попал к партнёру');
  { const zap = []; const zh = []; await TP.onRequestGet({ params: { path: ['omio', 'scakTqoP'] }, waitUntil: x => zh.push(x), env: { BOT_KV: { get: async () => '0', put: async k => { zap.push(k); } } }, request: new Request('https://kalmykovgroup.com/go/tp/omio/scakTqoP', { headers: { 'User-Agent': UA, 'X-Forwarded-For': '7.7.7.7' } }) }); await Promise.all(zh);
    ok(zap.length === 1 && zap[0] === 'go:tp-omio', 'Travelpayouts: живой переход не попал в наш счётчик: ' + zap); } console.log('Travelpayouts: 837 заходов робота и обходы ссылок, новых кликов', kl);
  globalThis.caches = bylo; globalThis.fetch = f0; }
const st2 = async (src, ua) => { let k = []; const x = await GO.onRequestGet({ params: { key: 'yuristy' }, env: { BOT_KV: kv({}) }, request: new Request('https://kalmykovgroup.com/go/yuristy?src=' + src, { headers: { 'User-Agent': ua } }), waitUntil() {} }); return x.headers.get('location'); };
ok(/ig-?s03/.test(await st2('ig-s03', 'Instagram 300')), 'сторис Instagram: метка потерялась'); ok(/fb-?s03/.test(await st2('ig-s03', '[FB_IAB/FB4A;FBAV/490.0;]')), 'сторис Facebook: метка не поменялась');
console.log('ссылок /go/ проверено:', keys.size); console.log(bad.length ? 'НАЙДЕНО ' + bad.length + ':\n' + bad.join('\n') : 'КАНАЛЫ, РАССЫЛКИ И ССЫЛКИ В ПОРЯДКЕ'); process.exit(bad.length ? 1 : 0);
