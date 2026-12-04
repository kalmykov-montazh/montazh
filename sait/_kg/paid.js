// STRIPE_WHSEC вписан Евгением 04.12.2026 20:35
// Платные гайды (04.12.2026). Ссылки — Stripe Payment Links, файл — в Telegram (file_id в KV pf:<ключ>).
// Загрузить/заменить файл: Евгений с аккаунта Kalmykov_broker присылает боту PDF с подписью /setfile arenda
export const PAID = {
  arenda: {
    title: 'Гайд «Аренда жилья в Испании»',
    price: '19 €',
    live: false, // true — кнопка появится в меню бота у всех. Включаем, когда PDF загружен и проверена покупка
    plink: 'plink_1Uj1KS3Ip4no8kRhWYpvXz1N',
    url: 'https://buy.stripe.com/28E14gc5y6Ed6Rs7Cq1wY00',
    btn: '📘 Гайд «Аренда жилья в Испании» — 19 €',
    offer: 'Гайд «Аренда жилья в Испании» — всё, что проверить, прежде чем отдать деньги за квартиру.\n\n' +
      'Внутри: сколько денег нужно на заезд, пакет документов, как не попасть на мошенников, как проверить хозяина и квартиру, ' +
      'что должно и чего не должно быть в договоре, день заезда, подорожание и продление, выезд и возврат залога, ' +
      'временные договоры по новым правилам, словарик и чек-лист на одну страницу для печати.\n\n' +
      'Цена 19 €. Оплата картой, Apple Pay или Google Pay. PDF придёт сюда, в этот чат, сразу после оплаты',
  },
};

async function tg(env, method, body) {
  const r = await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body),
  });
  return r.json();
}

export function payUrl(key, tgId) {
  return PAID[key].url + '?client_reference_id=tg' + tgId;
}

export function offerMsg(key, tgId) {
  const p = PAID[key];
  return { text: p.offer, reply_markup: { inline_keyboard: [[{ text: `💳 Оплатить ${p.price}`, url: payUrl(key, tgId) }]] } };
}

// Отправить купленный гайд человеку. true — ушло
export async function sendPaid(env, chat, key) {
  const fid = await env.BOT_KV.get('pf:' + key);
  if (!fid) return false;
  const r = await tg(env, 'sendDocument', {
    chat_id: chat, document: fid,
    caption: `${PAID[key].title}\n\nОплата прошла, гайд ваш. Сохраните его. Когда поменяются законы по аренде, пришлю обновлённую версию сюда же`,
  });
  return !!(r && r.ok);
}
