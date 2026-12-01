// Разовая правка 01.12.2026 (Евгений: «позаменяй тоже на виды Валенсии»). Меняет картинку в уже вышедшем посте канала
// экономики, текст тот же. ?slug=<slug>&ad=<реклама>&k=… Удалить файл после правки.
const ECON = '@ispaniya_ekonomika';
const RAW = 'https://raw.githubusercontent.com/kalmykov-montazh/montazh/main/sait/';
const SITE = 'https://kalmykovgroup.com';
const KEY = 'foto0112';
const NEWS_FROM_EK = 'https://t.me/+aEHPp86pHfVkZmI0';
const ROTA = {
  strahovka: '🛡 Страховка квартиры, здоровья, жизни — напишите специалисту',
  yuristy: '⚖️ Бесплатная консультация юриста: налоги, ВНЖ, документы',
  simbye: '📲 eSIM −15% по промокоду KALMYKOV — интернет в поездке',
  oteli: '🏨 Отели по всему миру',
  avto: '🚗 Аренда авто по Испании и Европе',
  bilety: '✈️ Дешёвые авиабилеты из Испании',
};
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const md = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
async function tg(env, method, body) {
  return (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body),
  })).json();
}
export async function onRequestGet({ env, request }) {
  const u = new URL(request.url);
  if (u.searchParams.get('k') !== KEY) return new Response('нет', { status: 403 });
  const slug = u.searchParams.get('slug');
  const mid = await env.BOT_KV.get('emsg:' + slug);
  if (!mid) return Response.json({ slug, err: 'нет номера сообщения' });
  const data = await (await fetch(RAW + 'ekonomika/_data.json?t=' + Date.now(), { cf: { cacheTtl: 0 } })).json();
  const it = data.find(x => x.slug === slug);
  const adKey = ROTA[u.searchParams.get('ad')] ? u.searchParams.get('ad') : 'strahovka';
  const emo = it.srochno ? '🚨' : (it.emo || '💶');
  const foot = `<a href="${SITE}/go/${adKey}?src=ek">${ROTA[adKey]}</a><br/>` +
    `📰 <a href="${NEWS_FROM_EK}">Новости и законы Испании — каждый день</a><br/>` +
    `🇪🇸 <a href="${SITE}">Всё для жизни в Испании — kalmykovgroup.com</a><br/>` +
    `🔹 <a href="https://t.me/ispaniya_ekonomika">Подписаться на канал</a>`;
  const html = `<img src="${RAW + it.img}?v=2"/><h2>${emo} ${esc(it.title.toUpperCase())}</h2><p> </p>` +
    `<p>${(it.paras || []).map(md).join('<br/><br/>')}<br/><br/>${foot}</p>`;
  const r = await tg(env, 'editMessageText', { chat_id: ECON, message_id: parseInt(mid, 10), rich_message: { html } });
  return Response.json({ slug, mid, ok: r.ok, err: r.description || null });
}
