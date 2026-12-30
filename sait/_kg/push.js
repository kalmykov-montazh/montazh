// 30.12.2026 (да Евгения): уведомления на телефон тем, кто поставил значок сайта и сам их включил.
// Подписка — /p/push (страница /prilozhenie/ и окошко в sait/pwa.js). Отправляет только Евгений: /push в боте, выбор новости, просмотр, «Отправить».
// Ключ для рассылки сайт сам создаёт при первом обращении, лежит в закрытой базе D1 (push_key), в коде и в журналах его нет.
// Потеряется ключ — старые подписки перестанут работать, людям надо будет включить уведомления заново.
// Сам текст в уведомлении не шифруем: телефону уходит пустой сигнал, а sw.js забирает у нас текст последнего уведомления.
const SITE = 'https://kalmykovgroup.com';
export const PACHKA = 35;      // за один заход: у Cloudflare бесплатно 50 обращений на запрос. Остаток — /tg/push-sync
export const MAX_LYUDEY = 20000;
// Адреса только настоящих служб уведомлений, иначе через нас могли бы слать запросы куда угодно
export function adresOk(e) {
  if (typeof e !== 'string' || e.length > 700) return false;
  let u; try { u = new URL(e); } catch (x) { return false; }
  return u.protocol === 'https:' && !u.port && !u.username && (/^(fcm\.googleapis\.com|updates\.push\.services\.mozilla\.com)$/.test(u.hostname) || /\.(push\.apple\.com|notify\.windows\.com|push\.services\.mozilla\.com)$/.test(u.hostname));
}
export async function tablicy(db) {
  await db.batch([
    'CREATE TABLE IF NOT EXISTS push_key (id INTEGER PRIMARY KEY, jwk TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS push_sub (e TEXT PRIMARY KEY, lang TEXT NOT NULL, d TEXT NOT NULL, m INTEGER NOT NULL DEFAULT 0, w INTEGER NOT NULL DEFAULT 1)',
    'CREATE INDEX IF NOT EXISTS push_sub_m ON push_sub(m)',
    'CREATE TABLE IF NOT EXISTS push_msg (id INTEGER PRIMARY KEY AUTOINCREMENT, ru TEXT NOT NULL, uk TEXT NOT NULL, st INTEGER NOT NULL DEFAULT 0, at INTEGER NOT NULL, n INTEGER NOT NULL DEFAULT 0, x INTEGER NOT NULL DEFAULT 0)', // st: 0 черновик, 1 уходит, 2 ушло
  ].map(q => db.prepare(q)));
}
const b64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const izB64 = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
export async function klyuch(db) { // { jwk, pub }. Два запроса разом не создадут два ключа: записывается только первый
  let r = await db.prepare('SELECT jwk FROM push_key WHERE id=1').first();
  if (!r) {
    const k = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
    await db.prepare('INSERT OR IGNORE INTO push_key(id,jwk) VALUES(1,?1)').bind(JSON.stringify(await crypto.subtle.exportKey('jwk', k.privateKey))).run();
    r = await db.prepare('SELECT jwk FROM push_key WHERE id=1').first();
  }
  const jwk = JSON.parse(r.jwk);
  return { jwk, pub: b64(new Uint8Array([4, ...izB64(jwk.x), ...izB64(jwk.y)])) };
}
export async function propuskPush(k, aud) {
  const T = o => b64(new TextEncoder().encode(JSON.stringify(o)));
  const s = T({ typ: 'JWT', alg: 'ES256' }) + '.' + T({ aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: 'mailto:hola@kalmykovgroup.com' });
  const key = await crypto.subtle.importKey('jwk', { kty: 'EC', crv: 'P-256', x: k.jwk.x, y: k.jwk.y, d: k.jwk.d }, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  return s + '.' + b64(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, new TextEncoder().encode(s)));
}
async function signaly(k, adresa) { // пустой сигнал каждому, ответ — код службы
  const t = {};
  for (const a of new Set(adresa.map(e => new URL(e).origin))) t[a] = await propuskPush(k, a);
  return Promise.all(adresa.map(e => fetch(e, { method: 'POST', headers: { TTL: '86400', Urgency: 'normal', Authorization: `vapid t=${t[new URL(e).origin]}, k=${k.pub}` } }).then(r => r.status).catch(() => 0)));
}
const PRIVET = {
  ru: { t: 'Уведомления включены', b: 'Так будут приходить важные новости и законы Испании', u: '/novosti/' },
  uk: { t: 'Сповіщення увімкнено', b: 'Так приходитимуть важливі новини та закони Іспанії', u: '/novosti/ua/' },
};
export async function podpisat(db, e, lang) {
  if (!adresOk(e)) return 400;
  lang = lang === 'uk' ? 'uk' : 'ru';
  if ((await db.prepare('SELECT COUNT(*) AS n FROM push_sub').first()).n >= MAX_LYUDEY) return 503;
  // m — последнее уведомление, которое человеку уже не шлём: новому старые не досылаем
  await db.prepare("INSERT INTO push_sub(e,lang,d,m,w) VALUES(?1,?2,?3,(SELECT COALESCE(MAX(id),0) FROM push_msg WHERE st>0),1) ON CONFLICT(e) DO UPDATE SET lang=?2, w=1").bind(e, lang, new Date().toISOString().slice(0, 10)).run();
  const c = (await signaly(await klyuch(db), [e]))[0];
  if (c === 404 || c === 410) await otpisat(db, e);
  return c >= 200 && c < 300 ? 200 : 502;
}
export const otpisat = (db, e) => db.prepare('DELETE FROM push_sub WHERE e=?1').bind(String(e).slice(0, 700)).run();
export async function tekst(db, e) { // что показать: первый раз приветствие, дальше последнее отправленное
  const s = await db.prepare('SELECT lang, w FROM push_sub WHERE e=?1').bind(String(e || '').slice(0, 700)).first();
  const l = s && s.lang === 'uk' ? 'uk' : 'ru';
  if (s && s.w) { await db.prepare('UPDATE push_sub SET w=0 WHERE e=?1').bind(e).run(); return PRIVET[l]; }
  const m = await db.prepare('SELECT id, ru, uk FROM push_msg WHERE st>0 ORDER BY id DESC LIMIT 1').first();
  return m ? { ...JSON.parse(m[l]), id: m.id } : PRIVET[l];
}
// Одна пачка. Отметку «отправлено» ставим ДО отправки: лучше кому-то не дойдёт, чем придёт дважды
export async function pachka(db) {
  const m = await db.prepare('SELECT id FROM push_msg WHERE st=1 ORDER BY id LIMIT 1').first();
  if (!m) return { pusto: true };
  // одним запросом выбираем и отмечаем: если бот и робот сработают одновременно, людей поделят, а не напишут дважды
  const l = (await db.prepare('UPDATE push_sub SET m=?1, w=0 WHERE e IN (SELECT e FROM push_sub WHERE m<?1 LIMIT ?2) RETURNING e').bind(m.id, PACHKA).all()).results.map(x => x.e);
  if (l.length) {
    const c = await signaly(await klyuch(db), l), net = l.filter((e, i) => c[i] === 404 || c[i] === 410), ok = c.filter(x => x >= 200 && x < 300).length;
    await db.batch([db.prepare('UPDATE push_msg SET n=n+?1, x=x+?2 WHERE id=?3').bind(ok, l.length - ok, m.id), ...net.map(e => db.prepare('DELETE FROM push_sub WHERE e=?1').bind(e))]);
  }
  if (l.length === PACHKA) return { eshche: true };
  if (!(await db.prepare('UPDATE push_msg SET st=2 WHERE id=?1 AND st=1').bind(m.id).run()).meta.changes) return { pusto: true };
  return { gotovo: await db.prepare('SELECT id, n, x, ru FROM push_msg WHERE id=?1').bind(m.id).first() };
}
export const itog = g => `✅ Уведомление ушло: ${JSON.parse(g.ru).t}\nПринято: ${g.n}` + (g.x ? `, не дошло: ${g.x} (люди удалили значок или выключили уведомления)` : '');

// ——— Команда /push в боте, только Евгений ———
export const metka = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; return h.toString(36); };
const korotko = (s, n) => { s = String(s || '').replace(/\*\*/g, '').replace(/\s+/g, ' ').trim(); return s.length <= n ? s : s.slice(0, n).replace(/\s+\S*$/, '').replace(/[,.:;–-]+$/, '') + '…'; };
export async function novosti() {
  const d = await (await fetch(SITE + '/novosti/_data.json')).json();
  return Object.values(d).filter(x => x.slug && x.title).sort((a, b) => (a.published < b.published ? 1 : -1)).slice(0, 8);
}
const kto = async db => (await db.prepare("SELECT COUNT(*) AS n, COALESCE(SUM(lang='uk'),0) AS u FROM push_sub").first());
export async function pushMenu({ tg, env, chat }) {
  if (!env.STAT_DB) return tg(env, 'sendMessage', { chat_id: chat, text: 'База D1 не подключена' });
  await tablicy(env.STAT_DB);
  const k = await kto(env.STAT_DB), p = (await env.STAT_DB.prepare('SELECT ru, n, at FROM push_msg WHERE st=2 ORDER BY id DESC LIMIT 3').all()).results, n = await novosti().catch(() => []);
  await tg(env, 'sendMessage', { chat_id: chat, text: `🔔 Уведомления на телефон\nВключили: ${k.n}` + (k.u ? `, из них на украинском: ${k.u}` : '') + (p.length ? '\n\nПоследние:\n' + p.map(x => `${new Date(x.at).toLocaleDateString('ru-RU', { timeZone: 'Europe/Madrid', day: '2-digit', month: '2-digit' })} ${JSON.parse(x.ru).t} (${x.n})`).join('\n') : '') + '\n\nВыберите новость, сначала покажу, как она придёт 👇',
    reply_markup: { inline_keyboard: n.map(x => [{ text: korotko(x.title, 60), callback_data: 'pu:s:' + metka(x.slug) }]) } });
}
export async function pushStep({ tg, env, chat }, data) {
  const db = env.STAT_DB, [, d, a] = data.split(':'); if (!db) return;
  const skazat = (text, kb) => tg(env, 'sendMessage', { chat_id: chat, text, ...(kb ? { reply_markup: { inline_keyboard: kb } } : {}) });
  await tablicy(db);
  if (d === 's') {
    const x = (await novosti()).find(y => metka(y.slug) === a); if (!x) return skazat('Этой новости уже нет в списке, наберите /push ещё раз');
    const ru = { t: korotko(x.title, 90), b: korotko(x.desc, 130), u: `/novosti/${x.slug}?src=push` };
    const uk = x.ua_site && x.ua_site.title ? { t: korotko(x.ua || x.ua_site.title, 90), b: korotko(x.ua_site.desc || '', 130), u: `/novosti/ua/${x.slug}?src=push` } : ru;
    const r = await db.prepare('INSERT INTO push_msg(ru,uk,st,at) VALUES(?1,?2,0,?3)').bind(JSON.stringify(ru), JSON.stringify(uk), Date.now()).run(), id = r.meta.last_row_id, k = await kto(db);
    return skazat(`Так придёт на телефон:\n\n${ru.t}\n${ru.b}`, [[{ text: `✅ Отправить (${k.n})`, callback_data: 'pu:y:' + id }, { text: 'Отмена', callback_data: 'pu:n:' + id }]]);
  }
  if (d === 'n') { await db.prepare('DELETE FROM push_msg WHERE id=?1 AND st=0').bind(Number(a) || 0).run(); return skazat('Отменил, никому не ушло'); }
  if (d === 'y') {
    // второе нажатие на ту же кнопку ничего не отправит; черновик старше суток тоже
    const r = await db.prepare('UPDATE push_msg SET st=1, at=?2 WHERE id=?1 AND st=0 AND at>?3').bind(Number(a) || 0, Date.now(), Date.now() - 864e5).run();
    if (!r.meta.changes) return skazat('Это уведомление уже отправлено или устарело. Новое — /push');
    const p = await pachka(db);
    return skazat(p.gotovo ? itog(p.gotovo) : 'Отправляю. Людей много, остальным уйдёт в течение 20 минут, потом напишу итог');
  }
}
