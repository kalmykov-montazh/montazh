// 29.12.2026: продажа гайда на сайте — откуда пришёл покупатель, письмо ему, уведомление Евгению. node tools/test_prodazhi.mjs
import fs from 'fs'; import vm from 'vm'; import path from 'path'; import { fileURLToPath } from 'url'; import { webcrypto as wc } from 'crypto';
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), S = R + '/sait', D = fs.mkdtempSync('/tmp/prod-');
fs.cpSync(S + '/functions', D + '/functions', { recursive: true }); fs.cpSync(S + '/_kg', D + '/_kg', { recursive: true }); fs.writeFileSync(D + '/package.json', '{"type":"module"}');
globalThis.crypto ??= wc; const bad = [], ok = (c, t) => { if (!c) bad.push(t); };
// 1. vis.js в браузере: метка группы доходит до кнопки оплаты и до счётчика
const brauzer = (href, ref, store = {}, UA = '') => { let h, a = { href: 'https://buy.stripe.com/x1?utm_source=site' }; const sent = [], u = new URL(href);
  const c = vm.createContext({ URL, URLSearchParams, location: { search: u.search, pathname: u.pathname, hostname: u.hostname }, document: { referrer: ref, addEventListener: (t, f) => { h = f; } }, sessionStorage: { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v; } }, navigator: { userAgent: UA, sendBeacon: z => sent.push(z) } });
  vm.runInContext(fs.readFileSync(S + '/vis.js', 'utf8'), c); h({ target: { closest: () => a } }); return { sent, id: new URL(a.href).searchParams.get('client_reference_id'), utm: new URL(a.href).searchParams.get('utm_source'), store }; };
const st = 'https://kalmykovgroup.com/es/guias/examen-ccse-2027-como-aprobar';
let b = brauzer(st + '?src=fbg-nacion&fbclid=1', 'https://m.facebook.com/'); ok(b.id === 'web__fbg-nacion__examen-ccse-2027-como-aprobar' && b.utm === 'site' && b.sent[0] === '/p/vis?n=fbg&g=nacion', 'метка группы: ' + JSON.stringify(b));
b = brauzer('https://kalmykovgroup.com/es/', st, b.store); ok(b.id === 'web__fbg-nacion__es' && !b.sent.length, 'метка потерялась при переходе по сайту: ' + b.id);
ok(brauzer(st, 'https://www.google.com/').id === 'web__google__examen-ccse-2027-como-aprobar', 'Google'); ok(brauzer(st, '').id === 'web__direct__examen-ccse-2027-como-aprobar', 'прямой заход');
ok(brauzer(st + '?src=fbgroup', '').sent[0] === '/p/vis?n=fbg', 'старая метка групп'); ok(brauzer(st, '', { kg_pin: 'v1' }).id === null, 'метку Pinterest ставит pin.js');
// 30.12.2026: ссылка в нашем ответе под комментарием — своя сеть плюс отдельная строка
for (const o of ['fb', 'yt', 'th']) ok(brauzer(st + `?src=${o}k`, '').sent[0] === `/p/vis?n=${o}&k=1`, 'метка ответа под комментарием ' + o);
ok(brauzer(st + '?src=fb', '').sent[0] === '/p/vis?n=fb', 'обычная метка fb');
// 30.12.2026: откуда пришёл человек — всё, что раньше терялось в «прямых» и «других сайтах»
const G = 'https://kalmykovgroup.com';
for (const [adr, ref, zhdu, UA] of [['/novosti/x?src=nov', '', 'tg'], ['/ekonomika/?src=ek', '', 'tg'], ['/ob', '', 'tg'], ['/nz', '', 'tg'], ['/ek', '', 'tg'], ['/gm', '', 'gm'], ['/cx', '', 'kat'], ['/hf', '', 'kat'], ['/ig-ua', '', 'ig'], ['/x', '', 'x'], ['/li', '', 'li'],
  ['/?src=bot_zadatok', '', 'bot'], ['/?src=botsroki', '', 'bot'], ['/?src=botua', '', 'bot'], ['/?src=igdm', '', 'ig'], ['/?src=ms', '', 'dm'], ['/?src=gm', '', 'gm'], ['/?src=threads', '', 'th'], ['/?src=pdf', '', 'pdf'], ['/?src=tgmlm', '', 'tg'],
  ['/?utm_source=chatgpt.com', '', 'ai'], ['/?utm_source=facebook', '', 'fb'], ['/', 'android-app://org.telegram.messenger/', 'tg'], ['/', 'https://mail.google.com/', 'mail'], ['/', 'https://www.google.com/', 'google'], ['/', 'https://l.threads.com/', 'th'], ['/', 'https://t.co/a', 'x'], ['/', 'https://yandex.ru/', 'bing'],
  ['/?fbclid=1', '', 'fb'], ['/', '', 'ig', 'Mozilla/5.0 (iPhone) Instagram 400.0'], ['/', '', 'tt', 'Mozilla/5.0 (Linux; Android) musical_ly_2027'], ['/', '', 'fb', 'Mozilla/5.0 [FB_IAB/FB4A;FBAV/490.0;]'], ['/', '', 'direct', 'Mozilla/5.0 (Windows NT 10.0) Chrome/159'], ['/', 'https://www.idealista.com/', 'other']])
  ok(brauzer(G + adr, ref, {}, UA).sent[0] === '/p/vis?n=' + zhdu, `откуда: ${adr} ${ref} ${UA || ''} → ${brauzer(G + adr, ref, {}, UA).sent[0]}, ждали ${zhdu}`);
ok(brauzer(G + '/?src=novayaset', '').sent[0] === '/p/vis?n=other&m=novayaset', 'незнакомая метка видна в /sait'); ok(!brauzer(G + '/es/', G + '/').sent.length, 'переход внутри сайта не заход');
{ const zap = new Map(), kv = { get: async k => zap.get(k) ?? null, put: async (k, v) => { zap.set(k, v); }, list: async () => ({ keys: [], list_complete: true }) }, zhd = [];
  const { onRequest } = await import(D + '/functions/p/vis.js');
  await onRequest({ request: new Request('https://kalmykovgroup.com/p/vis?n=fb&k=1', { method: 'POST', headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/159.0 Safari/537.36', 'Accept-Language': 'ru', 'Sec-Fetch-Mode': 'no-cors', 'CF-Connecting-IP': '203.0.113.9', Referer: st } }), env: { BOT_KV: kv }, waitUntil: p => zhd.push(p) });
  await Promise.all(zhd); const k = [...zap.keys()].filter(x => x.startsWith('vis:')).map(x => x.slice(0, -11)).sort().join(); ok(k === 'vis:fb,vis:fb/k', 'счётчик ответа под комментарием: ' + k); }
// 2. Метка → слова для Евгения
const { otkuda } = await import(D + '/_kg/otkuda.js');
ok(/nacionalidad española por residencia \(49k\)», страница examen-ccse/.test(otkuda('web__fbg-nacion__examen-ccse-2027-como-aprobar')), 'имя группы: ' + otkuda('web__fbg-nacion__x'));
ok(/с меткой novaya7/.test(otkuda('web__fbg-novaya7__x')), 'новая группа'); ok(otkuda('') === '' && otkuda('web__<b>__x') === '' && otkuda('tg5') === 'бот в Telegram' && /Pinterest/.test(otkuda('pin_a-1')), 'чужие метки'); ok(/constructor/.test(otkuda('web__constructor__x')), 'служебное имя');
// 3. Вебхук: письмо, источник, уведомление, повтор события
let tgc = [], gs = [], gsOk = true; globalThis.fetch = async (u, o = {}) => { const x = JSON.parse(o.body || '{}'); if (String(u).includes('script.google')) { gs.push(x); return new Response(JSON.stringify({ ok: gsOk })); } tgc.push(x); return new Response('{"ok":true,"result":{}}'); };
const m = new Map([['admin', '900']]), kv = { get: async (k, t) => { const v = m.get(k); return v == null ? null : t === 'json' ? JSON.parse(v) : v; }, put: async (k, v) => { m.set(k, v); } }, env = { TG_TOKEN: 'T', STRIPE_WHSEC: 'w', BOT_KV: kv };
const { onRequestPost } = await import(D + '/functions/tg/stripe.js'), { PAID } = await import(D + '/_kg/paid.js');
const shlem = async x => { tgc = []; gs = []; const raw = JSON.stringify({ type: 'checkout.session.completed', data: { object: { payment_status: 'paid', amount_total: 700, customer_details: { email: 'k@k.es', name: 'Ana P' }, ...x } } }), t = Math.floor(Date.now() / 1000);
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode('w'), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']), v = [...new Uint8Array(await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(t + '.' + raw)))].map(b => b.toString(16).padStart(2, '0')).join('');
  return (await onRequestPost({ env, request: new Request('https://x/', { method: 'POST', body: raw, headers: { 'stripe-signature': `t=${t},v1=${v}` } }) })).text(); };
const ses = 'cs_live_' + 'a'.repeat(40);
await shlem({ id: ses, payment_link: PAID.ccsees.plink, client_reference_id: 'web__fbg-nacion__examen-ccse-2027-como-aprobar' });
ok(gs.length === 1 && gs[0].gaid && gs[0].to === 'k@k.es' && gs[0].link.endsWith(ses) && gs[0].title === 'Guía «Chuleta CCSE 2027»' && /^[0-9a-f]{64}$/.test(gs[0].k), 'письмо: ' + JSON.stringify(gs)); ok(tgc.length === 1 && /Откуда: группа Facebook «nacionalidad/.test(tgc[0].text) && /письмо со ссылкой/.test(tgc[0].text), 'уведомление: ' + JSON.stringify(tgc)); ok(JSON.parse(m.get('sale:' + ses)).ref.includes('nacion'), 'источник не сохранён');
ok(await shlem({ id: ses, payment_link: PAID.ccsees.plink }) === 'dup' && !gs.length && !tgc.length, 'повтор события шлёт второе письмо');
gsOk = false; await shlem({ id: ses + 'b', payment_link: PAID.fallasen.plink }); ok(tgc.length === 1 && /🟡/.test(tgc[0].text) && /метки нет/.test(tgc[0].text), 'сбой письма спрятан'); ok(gs[0].lang === 'en' && !/\(EN\)/.test(gs[0].title), 'английское письмо');
await shlem({ id: ses + 'c', payment_link: PAID.arenda.plink, client_reference_id: 'tg5' }); ok(!gs.length, 'письмо ушло и покупателю в боте');
// 3б. Ссылка из письма: NetX передаёт на Cloudflare только /go/, /p/ и /tg/, поэтому страница скачивания открывается по /p/dl (по /dl на kalmykovgroup.com — 404)
{ await shlem({ id: ses + 'd', payment_link: PAID.ccsees.plink }); const l = new URL(gs[0].link); ok(l.hostname === 'kalmykovgroup.com' && /^\/(go|p|tg)\//.test(l.pathname), 'ссылка в письме мимо NetX: ' + l);
  const { onRequestGet } = await import(D + '/functions' + l.pathname + '.js'), r = await onRequestGet({ request: new Request(l), env }), t = await r.text(); ok(/Pago recibido/.test(t) && t.includes(`href="${l.pathname}?l=es&s=${ses}d&f=1"`), 'страница скачивания: ' + t.slice(-600)); }
// 4. Скрипт Google: текст письма и защита
{ let mails = [], cache = {}; const c = vm.createContext({ console, Date, CacheService: { getScriptCache: () => ({ get: k => cache[k] ?? null, put: (k, v) => { cache[k] = v; } }) }, GmailApp: { getAliases: () => ['hola@kalmykovgroup.com'], getUserLabelByName: () => null, sendEmail: (to, s, b, o) => mails.push({ to, s, b, o }) } });
  vm.runInContext(['shkoly/shkoly_zayavki.gs', 'zayavki/pochta_hola.gs'].map(f => fs.readFileSync(R + '/scripts/' + f, 'utf8')).join('\n'), c);
  const d = { to: 'k@k.es', name: 'MOHAMED Hussein', lang: 'es', title: 'Guía «Chuleta CCSE 2027»', link: 'https://kalmykovgroup.com/p/dl?l=es&s=' + ses };
  ok(c.pismoGaid_(d) === true && mails.length === 1 && mails[0].o.from === 'hola@kalmykovgroup.com' && mails[0].b.startsWith('Hola Mohamed:') && mails[0].b.includes(d.link) && /la guía «Chuleta CCSE 2027»\./.test(mails[0].b), 'письмо ES: ' + JSON.stringify(mails)); if (process.argv[2] === 'pokaz') console.log(mails[0].s + '\n\n' + mails[0].b);
  { const h = mails[0].o.htmlBody || ''; ok(h.includes(`<a href="${d.link.replace(/&/g, '&amp;')}">`) && /Hola Mohamed:<br><br>/.test(h) && !/\n/.test(h) && c.html_('<b>') .includes('&lt;b&gt;'), 'HTML письма: ' + h); }
  ok(c.pismoGaid_(d) === true && mails.length === 1, 'второе письмо за ту же покупку');
  for (const x of [{ link: 'https://zlo.es/dl?l=es&s=' + ses }, { link: d.link + '&x=1' }, { to: 'a@b.es,c@d.es' }, { to: 'a@b.es\nBcc: c@d.es' }]) ok(c.pismoGaid_({ ...d, ...x }) === false && mails.length === 1, 'принял чужое: ' + JSON.stringify(x));
  for (const [k, p] of Object.entries(PAID)) if (p.web) { mails = []; cache = {}; ok(c.pismoGaid_({ ...d, name: 'zlo.xyz', lang: p.lang, title: p.title.replace(/\s*\((ES|EN)\)$/, ''), link: d.link.replace('l=es', 'l=' + p.lang) }) && !/zlo|undefined|\((ES|EN)\)/.test(mails[0].s + mails[0].b), k + ': ' + JSON.stringify(mails)); if (process.argv[2] === 'pokaz') console.log('  ' + mails[0].s); if (k === 'fallasen' && process.argv[2] === 'pokaz') console.log(mails[0].b); } }
console.log(bad.length ? '❌ ' + bad.join('\n❌ ') : 'Продажи: источник, письмо и уведомление работают'); process.exit(bad.length ? 1 : 0);
