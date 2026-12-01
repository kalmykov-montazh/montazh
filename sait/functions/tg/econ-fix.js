// Разовая правка 01.12.2026 (Евгений: «мясо к посту про свет — ужас, замени»). Меняет картинку в уже вышедшем посте
// «Свет 1 декабря» в канале экономики и, если указан ?news=<номер>, в тизере канала новостей. Текст остаётся тот же.
// ?step=info — только показать номер поста и время тизера; ?step=go — править. Удалить файл после правки.
const ECON = '@ispaniya_ekonomika';
const RAW = 'https://raw.githubusercontent.com/kalmykov-montazh/montazh/main/sait/';
const SITE = 'https://kalmykovgroup.com';
const SLUG = '20261201-svet-1-dekabrya-v-srednem-0-256-za-kvt-ch-vecherom-vdvoe-dor';
const KEY = 'svet0112';
const NEWS_FROM_EK = 'https://t.me/+aEHPp86pHfVkZmI0';
const EK_FROM_NEWS = 'https://t.me/+_I_NsC6SU4U3NDVk';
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
  const out = {};
  out.econ_msg = await env.BOT_KV.get('emsg:' + SLUG);
  out.teaser_today = await env.BOT_KV.get('eteaser:2026-12-01');
  const at = parseInt(await env.BOT_KV.get('eteaser-at') || '0', 10);
  out.teaser_at = at ? new Date(at).toISOString() : null;
  out.ad = await env.BOT_KV.get('eadlast');
  if (u.searchParams.get('step') !== 'go') return Response.json(out);
  const data = await (await fetch(RAW + 'ekonomika/_data.json?t=' + Date.now(), { cf: { cacheTtl: 0 } })).json();
  const it = data.find(x => x.slug === SLUG);
  const pic = RAW + it.img + '?v=2';
  const adKey = u.searchParams.get('ad') || out.ad || 'strahovka';
  const foot = `<a href="${SITE}/go/${adKey}?src=ek">${ROTA[adKey]}</a><br/>` +
    `📰 <a href="${NEWS_FROM_EK}">Новости и законы Испании — каждый день</a><br/>` +
    `🇪🇸 <a href="${SITE}">Всё для жизни в Испании — kalmykovgroup.com</a><br/>` +
    `🔹 <a href="https://t.me/ispaniya_ekonomika">Подписаться на канал</a>`;
  const html = `<img src="${pic}"/><h2>${it.emo || '💶'} ${esc(it.title.toUpperCase())}</h2><p> </p>` +
    `<p>${(it.paras || []).map(md).join('<br/><br/>')}<br/><br/>${foot}</p>`;
  out.econ = await tg(env, 'editMessageText', { chat_id: ECON, message_id: parseInt(out.econ_msg, 10), rich_message: { html } });
  const news = parseInt(u.searchParams.get('news') || '0', 10);
  if (news && env.NEWS_CHANNEL) {
    const teaser = it.teaser || (it.paras || [])[0] || '';
    const th = `<img src="${pic}"/><h2>💶 ${esc(it.title)}</h2><p>${md(teaser)}<br/><br/><b><a href="${EK_FROM_NEWS}">Подробно — в канале «Испания: экономика и цены»</a></b></p>`;
    out.news = await tg(env, 'editMessageText', { chat_id: env.NEWS_CHANNEL, message_id: news, rich_message: { html: th } });
  }
  return Response.json(out);
}
