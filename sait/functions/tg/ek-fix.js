import { channelFoot } from '../../_kg/ads.js';
// РАЗОВО 24.12.2026 (Евгений): ошибки в вышедших постах канала экономики. Правит на месте по ?ids=. После работы файл удалить
const RAW = 'https://raw.githubusercontent.com/kalmykov-montazh/montazh/main/sait/', SITE = 'https://kalmykovgroup.com';
const LINKS = [['Новости', 'https://t.me/+aEHPp86pHfVkZmI0'], ['Экономика', 'https://t.me/ispaniya_ekonomika'], ['Сайт', SITE]];
const P = [
  [43, '20261216-eur-bor', '🏠 Банк отказал в ипотеке? Поможет брокер', 'ipoteka?src=ek'],
  [46, '20261217-etsb', '💳 Счёт в BBVA и бонус до 450 € по коду приглашения', 'bbva?src=ek'],
  [47, '20261218-eur-bor-v-ch', '🔐 Не открывается сайт? Поможет VPN', 'vpn?src=ek'],
  [54, '20261220-svet-v-ponedelnik', '✈️ Аликанте — Будапешт от 20 €, 21 февраля', 'bilety?src=ek&r=ALC2102BUD1&d=2027-02-21'],
  [55, '20261220-skidku-20', '🎁 Подарок-впечатление: ужин, СПА', 'vpechatleniya?src=ek'],
  [59, '20261221-eur-bor', '🗓 Когда у вас 5 лет для ПМЖ: посчитает бот', 'sroki?src=ek'],
  [60, '20261221-skidki', '🎓 Учебная виза в Испанию через курс языка', 'aip?src=ek']];
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
export function build(data) {
  return P.map(([id, s, ad, go]) => { const f = data.filter(x => x.slug.startsWith(s)); if (f.length !== 1) throw new Error(s); const it = f[0];
    return [id, `<img src="${RAW + it.img}"/><h2>${it.srochno ? '🚨' : it.emo} ${esc(it.title.toUpperCase())}</h2><p>\u00a0</p><p>${it.paras.map(esc).join('<br/><br/>')}<br/><br/><b><a href="${SITE}/go/${esc(go)}">${ad}</a></b><br/><br/>${channelFoot(null, 'ek', LINKS)}</p>`]; });
}
export async function onRequestGet({ env, request }) {
  const ids = (new URL(request.url).searchParams.get('ids') || '').split(',').map(Number), log = [];
  const data = await (await fetch(RAW + 'ekonomika/_data.json?t=' + Date.now(), { cf: { cacheTtl: 0 } })).json();
  if (!JSON.stringify(data).includes('поэтому разница пока совсем маленькая')) return new Response('данные старые');
  for (const [id, html] of build(data)) { if (!ids.includes(id)) continue; let r;
    try { r = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/editMessageText`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ chat_id: '@ispaniya_ekonomika', message_id: id, rich_message: { html } }) })).json(); } catch (e) { r = { description: 'сбой ' + e.message }; }
    log.push(id + ' ' + (r.ok ? 'ок' : r.description)); }
  return new Response(log.join('\n') || 'пусто');
}
