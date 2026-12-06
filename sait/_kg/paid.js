// STRIPE_WHSEC вписан Евгением 04.12.2026 20:35
// Платные гайды (04.12.2026). Ссылки — Stripe Payment Links, файл — в Telegram (file_id в KV pf:<ключ>).
// Загрузить/заменить файл: Евгений с аккаунта Kalmykov_broker присылает боту PDF с подписью /setfile arenda
export const PAID = {
  arenda: {
    title: 'Гайд «Аренда жилья в Испании»',
    price: '19 €',
    live: true, // true — кнопка появится в меню бота у всех. Включаем, когда PDF загружен и проверена покупка
    plink: 'plink_1Uj1KS3Ip4no8kRhWYpvXz1N',
    url: 'https://buy.stripe.com/28E14gc5y6Ed6Rs7Cq1wY00',
    btn: '📘 Гайд «Аренда жилья в Испании» — 19 €',
    offer: 'Гайд «Аренда жилья в Испании» — всё, что проверить, прежде чем отдать деньги за квартиру.\n\n' +
      'Внутри: сколько денег нужно на заезд, пакет документов, как не попасть на мошенников, как проверить хозяина и квартиру, ' +
      'что должно и чего не должно быть в договоре, день заезда, подорожание и продление, выезд и возврат залога, ' +
      'временные договоры по новым правилам, словарик и чек-лист на одну страницу для печати.\n\n' +
      'Цена 19 €. Оплата картой, Apple Pay или Google Pay. PDF придёт сюда, в этот чат, сразу после оплаты',
    upd: 'Когда поменяются законы по аренде, пришлю обновлённую версию сюда же',
  },
  // 04.12.2026: третий гайд, один товар — два файла (RU и UA). Загрузка: /setfile pervye (RU) и /setfile pervyeua (UA)
  pervye: {
    title: 'Гайд «Приехал в Испанию: что делать по порядку»',
    price: '19 €',
    live: true, // 04.12.2026 23:42 — тест прошёл, «да» Евгения
    plink: 'plink_1Uj53G3Ip4no8kRhuF4GM2Bt',
    url: 'https://buy.stripe.com/4gM5kw7PibYx6Rs3ma1wY01',
    btn: '📗 Гайд «Приехал в Испанию» — 19 €',
    files: ['pervye', 'pervyeua'],
    offer: 'Гайд «Приехал в Испанию: что делать по порядку» — первые шаги от защиты до прописки, на русском и украинском.\n\n' +
      'Внутри: как и где подать на временную защиту (адреса и телефоны по городам), NIE и карта TIE, прописка, испанский номер и интернет, ' +
      'номер соцстраха, врач и медицинская карта, банк, школа и садик, работа, права и машина на украинских номерах, язык, помощь, ' +
      'переход на ВНЖ. Отдельная страница с важными телефонами и консульствами, словарик и чек-лист на первые 30 дней.\n\n' +
      'Цена 19 €. Оплата картой, Apple Pay или Google Pay. Оба файла, русский и украинский, придут сюда сразу после оплаты',
    upd: 'Когда поменяются правила, пришлю обновлённую версию сюда же',
  },
  // 04.12.2026: видеогайд — пока «скоро» (Евгений дозаписывает). Кнопка висит, люди встают в лист ожидания (KV wait:video:<id>).
  // Когда будет готов: товар в Stripe 29 €, plink и url сюда, soon убрать, файл/ссылку — /setfile video
  video: {
    title: 'Видеогайд «Договор аренды без ловушек»',
    price: '29 €',
    live: true,
    soon: true,
    plink: '',
    url: '',
    btn: '🎬 Видеогайд «Договор без ловушек» — скоро',
    offer: 'Видеогайд «Договор аренды без ловушек» — разбираю договор аренды по пунктам на экране: что законно, что нет и что просить поменять до подписи.\n\n' +
      'Выходит на днях, цена 29 €. Нажмите кнопку ниже — пришлю сюда первым, как только выйдет',
  },
  // 06.12.2026: гайд «Фальяс 2027» RU + UA, 9 €, через бота. Файлы: /setfile fallas (RU) и /setfile fallasua (UA)
  fallas: {
    title: 'Гайд «Фальяс 2027 в Валенсии»',
    price: '9 €',
    // 06.12.2026 решение Евгения: ранняя цена до 31.01.2027 — промокод FALLAS2027 (−45 %, 4,95 €) подставляется в ссылку сам.
    // Купон в Stripe сам перестаёт действовать 31.01 23:59; после этой даты кнопка и цена сами возвращаются к 9 €
    promo: 'FALLAS2027', promoUntil: '2027-02-01T00:00:00+01:00', promoPrice: '4,95 €', promoNote: 'до 31 января, потом 9 €',
    live: true,
    plink: 'plink_1UjkXz3Ip4no8kRhVQTby5f2',
    url: 'https://buy.stripe.com/fZu3co3z2aUt2Bcf4S1wY06',
    btn: '🔥 Гайд «Фальяс 2027» — 9 €',
    files: ['fallas', 'fallasua'],
    offer: 'Гайд «Фальяс 2027 в Валенсии» — всё, чтобы не растеряться на самом громком празднике Испании, на русском и украинском.\n\n' +
      'Внутри: откуда взялись Фальяс, календарь 2027 по дням, как смотреть масклету, маршрут по лучшим фальям, Офренда, Ночь огня и ночь сожжения, ' +
      'где жить и как передвигаться, интересные факты и музей фальяс, телефоны и чек-лист. 16 страниц с живыми фото с Фальяс 2026.\n\n' +
      'Цена 9 €. Оплата картой, Apple Pay или Google Pay. Оба файла, русский и украинский, придут сюда сразу после оплаты',
    upd: 'Когда выйдет официальная программа 2027, пришлю обновлённую версию сюда же',
  },
  // 06.12.2026: гайд по аренде на испанском и английском — продаётся на сайте ES/EN без Telegram.
  // Оплата → Stripe возвращает на kalmykovgroup.pages.dev/dl?l=es|en&s=<сессия> → страница отдаёт PDF (functions/dl.js).
  // В меню бота не показываем (live: false). Файлы: /setfile arendaes и /setfile arendaen
  arendaes: {
    title: 'Guía «Alquilar vivienda en España» (ES)',
    price: '19 €', live: false, web: true, lang: 'es',
    plink: 'plink_1Ujjdx3Ip4no8kRhoxg9Nhdy',
    url: 'https://buy.stripe.com/dRmfZa8TmbYx6Rs09Y1wY02',
    file: 'Guia-Alquilar-vivienda-en-Espana-Kalmykov-Group.pdf',
  },
  arendaen: {
    title: 'Guide “Renting a home in Spain” (EN)',
    price: '19 €', live: false, web: true, lang: 'en',
    plink: 'plink_1Ujjg13Ip4no8kRhLMSV1L2R',
    url: 'https://buy.stripe.com/4gMdR24D6bYx3Fg7Cq1wY03',
    file: 'Guide-Renting-a-home-in-Spain-Kalmykov-Group.pdf',
  },
  // 06.12.2026: гайд «Fallas 2027» ES/EN, 9 €, с фото Евгения (Фальяс 2026). Файлы: /setfile fallases и /setfile fallasen
  fallases: {
    title: 'Guía «Fallas 2027 en Valencia» (ES)',
    price: '9 €', live: false, web: true, lang: 'es',
    plink: 'plink_1UjkKH3Ip4no8kRhPJ37e40d',
    url: 'https://buy.stripe.com/fZu8wI4D6geNcbMg8W1wY04?prefilled_promo_code=FALLAS2027',
    file: 'Guia-Fallas-2027-Valencia-Kalmykov-Group.pdf',
  },
  fallasen: {
    title: 'Guide “Las Fallas 2027 in Valencia” (EN)',
    price: '9 €', live: false, web: true, lang: 'en',
    plink: 'plink_1UjkLt3Ip4no8kRhfQUnieyM',
    url: 'https://buy.stripe.com/bJe9AMc5y6Ed5No8Gu1wY05?prefilled_promo_code=FALLAS2027',
    file: 'Guide-Las-Fallas-2027-Valencia-Kalmykov-Group.pdf',
  },
};

// Все ключи файлов, которые можно загрузить через /setfile
export const FILE_KEYS = Object.entries(PAID).flatMap(([k, p]) => p.files || [k]);

async function tg(env, method, body) {
  const r = await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body),
  });
  return r.json();
}

// 06.12.2026: акции. Пока действует ранняя цена — показываем её и подставляем промокод в ссылку оплаты
export function promoOn(p) {
  return !!(p.promo && p.promoUntil && Date.now() < Date.parse(p.promoUntil));
}
export function curPrice(p) {
  return promoOn(p) ? p.promoPrice : p.price;
}
export function btnText(p) {
  return promoOn(p) ? p.btn.replace(p.price, `${p.promoPrice} вместо ${p.price}`) : p.btn;
}
// 06.12.2026: после любой покупки — код на второй гайд со скидкой 50 % (купон «Второй гайд — скидка 50 %» в Stripe)
export const SECOND_CODE = 'VTOROY50';

export function payUrl(key, tgId) {
  const p = PAID[key];
  return p.url + '?client_reference_id=tg' + tgId + (promoOn(p) ? '&prefilled_promo_code=' + p.promo : '');
}

export function offerMsg(key, tgId) {
  const p = PAID[key];
  if (p.soon) return { text: p.offer, reply_markup: { inline_keyboard: [[{ text: '🔔 Сообщить, когда выйдет', callback_data: 'wait:' + key }]] } };
  const text = promoOn(p) ? p.offer.replace(`Цена ${p.price}.`, `Ранняя цена ${p.promoPrice} вместо ${p.price}, ${p.promoNote}.`) : p.offer;
  return { text, reply_markup: { inline_keyboard: [[{ text: `💳 Оплатить ${curPrice(p)}`, url: payUrl(key, tgId) }]] } };
}

// Отправить купленный гайд человеку (все его файлы). true — ушло всё
export async function sendPaid(env, chat, key) {
  const p = PAID[key], keys = p.files || [key];
  let ok = true;
  for (let i = 0; i < keys.length; i++) {
    const fid = await env.BOT_KV.get('pf:' + keys[i]);
    if (!fid) { ok = false; continue; }
    const r = await tg(env, 'sendDocument', {
      chat_id: chat, document: fid,
      caption: i === 0 ? `${p.title}\n\nОплата прошла, гайд ваш. Сохраните его. ${p.upd || ''}`.trim() +
        `\n\n🎁 Код на второй наш гайд со скидкой 50 %: ${SECOND_CODE}. Введите его при оплате любого другого гайда` : undefined,
    });
    if (!(r && r.ok)) ok = false;
  }
  return ok;
}
