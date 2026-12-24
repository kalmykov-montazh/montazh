import { vid, rubric } from './news-sync.js';
import { channelFoot, READ_EMO } from '../../_kg/ads.js';
// РАЗОВО 24.12.2026 (Евгений): вертикальные фото, значки и даты в вышедших постах канала новостей. Правит на месте. После работы файл удалить
const SITE = 'https://kalmykovgroup.com';
const LINKS = [['Новости', 'https://t.me/ispaniya_zakony'], ['Экономика', 'https://t.me/+_I_NsC6SU4U3NDVk'], ['Сайт', SITE]];
const P = [[56, "2026-11-28-transfer", "✈️", "Дешёвые авиабилеты из Испании", "bilety?src=nov", "2026-12-03-snyat-novuyu"], [64, "2026-11-29-vybory", "📝", "Разбор договора аренды или покупки — от 50 €", "razbor?src=nov", "2026-11-26-pochti-8"], [130, "2026-12-15-segodnya-utv", "🥕", "Фрукты и овощи с фермы с доставкой по Испании — Talkual", "talkual?src=nov", ""], [152, "2026-12-20-vo-vtornik", "⚖️", "Бесплатная консультация юриста", "yuristy?src=nov", ""], [155, "2026-12-21-spisok", "✈️", "Валенсия — Рим от 15 €, 23 января", "bilety?src=nov&r=VLC2301ROM1&d=2027-01-23", ""], [156, "2026-12-21-pravit", "⚠️", "Шпаргалка: 5 ошибок при переходе на ВНЖ", "oshibki?src=nov", ""], [157, "2026-12-21-skidka-na-benzin", "🚗", "Своей машины пока нет? Аренда авто", "avto?src=nov", ""], [158, "2026-12-21-pp-i-vox", "🏨", "Ищете отель? 3 варианта на ваши даты", "oteli?src=nov", ""], [159, "2026-12-21-zabastovku", "🎁", "Подарок-впечатление: ужин, СПА", "vpechatleniya?src=nov", ""], [160, "2026-12-21-kiberataka", "🔐", "Не открывается сайт? Поможет VPN", "vpn?src=nov", ""], [161, "2026-12-22-lotereya", "⚠️", "Шпаргалка: 5 ошибок при переходе на ВНЖ", "oshibki?src=nov", ""], [162, "2026-12-22-gordo", "🐶", "Страховка для собаки или кошки", "petplan?src=nov", ""], [163, "2026-12-22-kongress", "✈️", "Аликанте — Варшава от 25 €, 2 февраля", "bilety?src=nov&r=ALC0202WAW1&d=2027-02-02", ""], [165, "2026-12-22-sud", "🔋", "Зарядные станции ALLPOWERS", "zaryad?src=nov", ""], [166, "2026-12-22-avtonomy", "⚖️", "Вопрос по ВНЖ? Первая консультация бесплатно", "yuristy?src=nov", ""], [167, "2026-12-23-galisiya", "📗", "Гайд «Приехал в Испанию» по шагам", "priehal?src=nov", ""], [168, "2026-12-23-benzin", "🚗", "Своей машины пока нет? Аренда авто", "avto?src=nov", ""], [169, "2026-12-23-kongress", "✈️", "Барселона — Париж от 21 €, 23 января", "bilety?src=nov&r=BCN2301PAR1&d=2027-01-23", ""], [171, "2026-12-23-zavtra", "🇪🇸", "Учите испанский? Школа Españolé", "espanole?src=nov", ""]];
const W = [[97, "2026-11-29-vyb", "2026-12-06", "2026-12-05-platit-za-parkovku"], [121, "2026-12-07", "2026-12-13", "2026-11-15-gornichnym"], [151, "2026-12-14", "2026-12-20", "2026-11-14-microsoft"]];
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
export function build(data) {
  const all = Object.values(data), out = [];
  const find = s => { const f = all.filter(x => x.slug.startsWith(s)); if (f.length !== 1) throw new Error(s + ' ' + f.length); return f[0]; };
  const pic = s => { const x = find(s); if (!x.img) throw new Error('нет фото ' + s); return `${SITE}/novosti/img-wide/${x.slug}.jpg`; };
  for (const [id, s, emo, txt, go, ph] of P) {
    const it = vid(find(s)), paras = []; let len = 0;
    for (const p of it.paras) { const t = p.join(' ').trim(); if (!t) continue; if ((len + t.length > 1000 || paras.length >= 4) && paras.length) break; paras.push(t); len += t.length; }
    out.push([id, `<img src="${pic(ph || s)}"/><h2>${rubric(it)} ${esc(it.title)}</h2><p>\u00a0</p><p>${paras.map(esc).join('<br/><br/>')}<br/><br/>${READ_EMO} <b><a href="${SITE}/novosti/${it.slug}">Читать полностью на сайте</a></b><br/><br/>` +
      `<b><a href="${SITE}/go/${esc(go)}">${emo} ${txt}</a></b><br/><br/>${channelFoot(null, 'nov', LINKS)}</p>`]);
  }
  for (const [id, a, b, ph] of W) {
    const li = all.filter(x => x.slug >= a && x.slug.slice(0, 10) <= b).sort((x, y) => Date.parse(x.published) - Date.parse(y.published)).map(x => `<li><a href="${SITE}/novosti/${x.slug}">${esc(vid(x).title)}</a></li>`);
    out.push([id, `<img src="${pic(ph)}"/><h2>🗓 Испания за неделю: главное</h2><ul>${li.join('')}</ul><p>${READ_EMO} <b><a href="${SITE}/novosti/">Читать все новости на сайте</a></b><br/><br/>${channelFoot(null, 'nov', LINKS)}</p>`]);
  }
  return out;
}
export async function onRequestGet({ env, request }) {
  const ids = (new URL(request.url).searchParams.get('ids') || '').split(',').map(Number);
  const data = await (await fetch(`${SITE}/novosti/_data.json?t=` + Date.now(), { cf: { cacheTtl: 0 } })).json(), log = [];
  for (const [id, html] of build(data)) {
    if (!ids.includes(id)) continue;
    let r; try { r = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/editMessageText`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: '@ispaniya_zakony', message_id: id, rich_message: { html } }) })).json(); } catch (e) { r = { description: 'сбой ' + e.message }; }
    log.push(id + ' ' + (r.ok ? 'ок' : r.description));
  }
  return new Response(log.join('\n'), { headers: { 'content-type': 'text/plain; charset=utf-8' } });
}
