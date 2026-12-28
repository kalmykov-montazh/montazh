// /p/shkola-zayavka — форма заявки в языковую школу (kalmykovgroup.com/shkoly/), 05.12.2026.
// Решение Евгения 30.11.2026: на сайте три школы — AIP, Euroace, Españolé. Контакт школы на сайте не показываем.
// Контакты и поля — «Языковые школы — контакты для заявок по трём школам (05.12.2026)»:
//   AIP      — письмо на reservas@aipidiomas.es, поля: имя, дата рождения, почта (Мартина 05.12.2026)
//   Euroace  — письмо на escuela@euroace.net, поля пока те же, что у AIP (Марсела ещё не прислала; Евгений 05.12: «потом подкорректируем»)
//   Españolé — Любе в WhatsApp +34 650 268 515 (её мобильный из переписки 23.11; Евгений 05.12: «вставляй пока её мобильный»),
//              поля Любы: имя и фамилия, телефон, как связаться (Telegram / WhatsApp / звонок), по желанию возраст 16+
// Заявка: номер ШК-N → Apps Script «Школы — заявки» (письмо школе «Alumno de Kalmykov Group» со студентом в копии + строка в таблицу школы)
// → карточка админу в бот. Españolé с 08.12.2026: письмо уходит Любе на liuba@ihvalencia.com само; кнопка «Отправить Любе в WhatsApp» — запасная.
// Имя, начинающееся с «ТЕСТ», — проба: номер ШК-ТЕСТ, школе письмо не уходит (скрипт пишет только в таблицу с пометкой), карточка админу.
// Лежит в /p/, потому что NetX передаёт на Cloudflare только /p/, /go/, /tg/.
import { nomer, kartochka } from '../../_kg/partners.js';

// Адрес веб-приложения Apps Script «Школы — заявки» (аккаунт evgeniy030982). Пусто — пока не развёрнут: заявка только админу в бот.
const SCRIPT_URL = 'https://script.google.com/macros/s/AKfycbx7YqbieDuLXDAb46pAXBXW7zHEKEcT71p8pVZWC10RoXV064SMiTWcc_mOeCq-uI518g/exec';

const SCHOOLS = {
  aip:      { name: 'AIP Language Institute', mail: 'reservas@aipidiomas.es' },
  euroace:  { name: 'Euroace', mail: 'escuela@euroace.net' },
  espanole: { name: 'Españolé International House', mail: 'liuba@ihvalencia.com', wa: '34650268515' }, // 08.12.2026 Евгений: заявки сразу Любе, не через меня
};
const HOW = ['WhatsApp', 'Telegram', 'Звонок', 'Email'];
// 08.12.2026: цель для школы (письмо и таблица) — по-испански с русским, в карточке админу — по-русски
const GOAL_ES = {
  'Учебная виза / ВНЖ через учёбу': 'Visado de estudiante / Учебная виза',
  'Уже живу в Испании, нужен испанский': 'Ya vive en España, quiere aprender español / Уже живёт в Испании',
  'Экзамен DELE': 'Examen DELE / Экзамен DELE',
  'Летний лагерь для ребёнка': 'Campamento de verano para un niño / Летний лагерь',
  'Пока не знаю, нужна консультация': 'Aún no lo sabe, necesita asesoramiento / Нужна консультация',
};
const GOALS = ['Учебная виза / ВНЖ через учёбу', 'Уже живу в Испании, нужен испанский', 'Экзамен DELE', 'Летний лагерь для ребёнка', 'Пока не знаю, нужна консультация'];
const line = (s, n) => String(s || '').replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);

export async function onRequestPost({ request, env, waitUntil }) {
  const json = (o, st = 200) => new Response(JSON.stringify(o), { status: st, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
  let d = {};
  try { d = await request.json(); } catch (e) { return json({ error: 'bad' }, 400); }
  if (d.website) return json({ ok: true }); // ловушка для роботов
  const key = SCHOOLS[d.school] ? d.school : '';
  const name = line(d.name, 80);
  const mail = line(d.mail, 120).toLowerCase();
  const phone = String(d.phone || '').replace(/[^0-9+]/g, '').slice(0, 20);
  const born = /^\d{4}-\d{2}-\d{2}$/.test(d.born || '') ? d.born : '';
  const how = HOW.includes(d.how) ? d.how : '';
  const tgu = String(d.tgu || '').replace(/^@/, '').replace(/[^a-zA-Z0-9_]/g, '').slice(0, 40);
  const goal = GOALS.includes(d.goal) ? d.goal : '';
  const note = String(d.note || '').replace(/\r/g, '').trim().slice(0, 1000);
  const src = String(d.src || 'site').replace(/[^a-z0-9]/gi, '').slice(0, 20) || 'site';
  const SRC = { site: 'сайт', main: 'главная сайта', tg: 'Telegram', tgnews: 'Telegram — новости', tgeko: 'Telegram — экономика', tgmlm: 'Telegram — «Третий раз с нуля»', bot: 'бот @kalmykov_spain_bot', fb: 'Facebook', fbg: 'Facebook — группы', ig: 'Instagram', igdm: 'Instagram — личка', tt: 'TikTok', yt: 'YouTube', th: 'Threads', wa: 'WhatsApp', ms: 'Messenger', dm: 'личка' };
  const srcName = (SRC[src.toLowerCase()] || src) + (SRC[src.toLowerCase()] ? ' (' + src + ')' : '');
  const okMail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail);
  const okPhone = phone.replace(/\D/g, '').length >= 8;
  // AIP и Euroace: имя, дата рождения, почта. Españolé: имя, телефон (почта по желанию)
  const bad = !key || name.length < 2 || !d.ok
    || (key !== 'espanole' && (!born || !okMail))
    || (key === 'espanole' && !okPhone)
    || (mail && !okMail)
    || (how === 'Telegram' && tgu.length < 3);
  if (bad) return json({ error: 'fields' }, 400);

  const s = SCHOOLS[key];
  const test = /^тест/i.test(name);
  const { num, povtor } = await nomer(env, 'shkoly', [phone, mail, '@' + tgu], test, 'shkoly:' + key);
  const howFull = how ? how + (how === 'Telegram' ? ' @' + tgu : '') : '';
  const bornRu = born ? born.split('-').reverse().join('.') : '';

  const row = { num, school: key, schoolName: s.name, to: s.mail || '', name, born: bornRu, mail, phone, how: howFull.replace('Звонок', 'Llamada / Звонок'), goal: GOAL_ES[goal] || goal, note, src: srcName, test };
  const toScript = SCRIPT_URL ? fetch(SCRIPT_URL, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(row), redirect: 'follow' })
    .then(r => r.ok).catch(() => false) : Promise.resolve(false);

  const card = kartochka(povtor, num, `🆕 Заявка ${num} — языковая школа\nШкола: ${s.name}\nИмя: ${name}${bornRu ? '\nДата рождения: ' + bornRu : ''}${mail ? '\nПочта: ' + mail : ''}${phone ? '\nТелефон: ' + phone : ''}${howFull ? '\nКак связаться: ' + howFull : ''}${goal ? '\nЦель: ' + goal : ''}${note ? '\nКомментарий: ' + note : ''}\nОткуда: ${srcName}`);
  const kb = [];
  if (s.wa) {
    const t = `Hola, Liuba! Новая заявка от Kalmykov Group ${num}\nИмя: ${name}\nТелефон: ${phone}${howFull ? '\nКак связаться: ' + howFull : ''}${goal ? '\nЦель: ' + goal : ''}${note ? '\n' + note : ''}`;
    kb.push([{ text: 'Отправить Любе в WhatsApp', url: 'https://wa.me/' + s.wa + '?text=' + encodeURIComponent(t) }]);
  }
  if (phone) kb.push([{ text: 'WhatsApp клиента', url: 'https://wa.me/' + phone.replace(/\D/g, '') }]);
  const send = (chat, text) => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text, reply_markup: kb.length ? { inline_keyboard: kb } : undefined }),
  }).catch(() => {});
  const notify = (async () => {
    const sent = await toScript;
    if (!env.TG_TOKEN || !env.BOT_KV) return;
    const admin = await env.BOT_KV.get('admin');
    const tail = test ? '\n(проба — школе не ушло)'
      : s.mail ? (sent ? '\n✅ Письмо школе ушло, строка в таблице'  : '\n⚠️ Письмо школе НЕ ушло — переслать вручную на ' + s.mail + (s.wa ? ' или кнопкой в WhatsApp' : ''))
      : '\n👉 Нажмите «Отправить Любе в WhatsApp»';
    // 08.12.2026: Españolé — карточка Любе в Telegram сама (если она подключилась к боту по ссылке reg_espanole)
    let toLiuba = false;
    if (key === 'espanole' && !test) {
      const lchat = await env.BOT_KV.get('pchat3:espanole');
      if (lchat) {
        const lcard = kartochka(povtor, num, `🆕 Новый студент от Kalmykov Group — заявка ${num}\nИмя: ${name}${phone ? '\nТелефон: ' + phone : ''}${howFull ? '\nКак удобно связаться: ' + howFull : ''}${mail ? '\nПочта: ' + mail : ''}${goal ? '\nЦель: ' + goal : ''}${note ? '\nКомментарий: ' + note : ''}\nКопия заявки ушла вам на почту`);
        const lkb = [];
        if (phone) lkb.push([{ text: 'WhatsApp студента', url: 'https://wa.me/' + phone.replace(/\D/g, '') }]);
        if (how === 'Telegram' && tgu) lkb.push([{ text: 'Telegram студента', url: 'https://t.me/' + tgu }]);
        const r = await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
          method: 'POST', headers: { 'content-type': 'application/json' },
          body: JSON.stringify({ chat_id: lchat, text: lcard, reply_markup: lkb.length ? { inline_keyboard: lkb } : undefined }),
        }).then(x => x.ok).catch(() => false);
        toLiuba = r;
      }
    }
    const tgTail = key === 'espanole' && !test ? (toLiuba ? '\n✅ Любе в Telegram ушло' : '\n⚠️ Любе в Telegram НЕ ушло (не подключена к боту) — кнопка WhatsApp ниже') : '';
    if (admin) await send(admin, card + tail + tgTail);
  })();
  if (typeof waitUntil === 'function') waitUntil(notify); else await notify;
  return json({ ok: true });
}
