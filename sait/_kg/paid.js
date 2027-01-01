import { chistaya } from './zashchita.js';
import { toUa } from './ua.js'; // 22.12.2026
import { paidRows } from './botplus.js'; // 13.12.2026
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
    files: ['arenda', 'arendaua'], // 24.12.2026: украинский файл, /setfile arendaua
    offer: 'Гайд «Аренда жилья в Испании» — всё, что проверить, прежде чем отдать деньги за квартиру, на русском и украинском.\n\n' +
      'Внутри: сколько денег нужно на заезд, пакет документов, как не попасть на мошенников, как проверить хозяина и квартиру, ' +
      'что должно и чего не должно быть в договоре, день заезда, подорожание и продление, выезд и возврат залога, ' +
      'временные договоры по новым правилам, словарик и чек-лист на одну страницу для печати.\n\n' +
      'Цена 19 €. Оплата картой, Apple Pay или Google Pay. Оба файла, русский и украинский, придут сюда сразу после оплаты',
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
  // 08.12.2026: видеогайд готов. 6 видео (файлы /setfile video1 … /setfile video6, присылать видео КАК ФАЙЛ или как видео — оба годятся),
  // после видео — сообщение со ссылками на таблицу и документ (копии делает сам покупатель). Пересылка и сохранение в Telegram запрещены (protect).
  // STRIPE: plink и url вписать сюда, soon убрать
  video: {
    title: 'Видеогайд «Договор без ловушек»',
    price: '29 €',
    live: true, // 08.12.2026 ~02:00 — запуск по «да» Евгения
    plink: 'plink_1UkCYq3Ip4no8kRhjYRjgyS5',
    url: 'https://buy.stripe.com/6oU4gsd9CgeN8ZA7Cq1wY07',
    protect: true,
    btn: '🎬 Видеогайд «Договор без ловушек» — 29 €',
    files: ['video1', 'video2', 'video3', 'video4', 'video5', 'video6'],
    names: ['1. Как устроен видеогайд', '2. Договор на руках и перевод', '3. Разметка договора по 6 пунктам',
      '4. Срок, деньги и досрочный выезд', '5. Чего не может быть в договоре', '6. Просьбы хозяину и что дальше'],
    offer: 'Видеогайд «Договор без ловушек» — проверяете свой договор аренды сами, пункт за пунктом, и понимаете, что в нём работает, а что нет.\n\n' +
      'Что внутри:\n' +
      '• 6 видео по 1,5–3,5 минуты: как получить и перевести договор прямо в телефоне, как разметить его по 6 пунктам, сверка с законом об аренде, чего не может быть в договоре, как написать хозяину\n' +
      '• Таблица: лист разметки, калькулятор залога (сколько с вас имеют право попросить), чек-лист из 14 пунктов, словарик испанских слов из договора и образец заполнения\n' +
      '• Готовые фразы хозяину или агентству на испанском с переводом: по сроку, залогу, гарантии, предоплате, ремонту, выезду, налогу IBI, страховке\n' +
      '• Учебный договор на испанском с ошибками и ответами, чтобы потренироваться до своего\n' +
      '• Бесплатные обновления, когда поменяется закон по аренде\n' +
      '• Письменный разбор вашего договора для покупателей — 40 € вместо 80 €\n\n' +
      'Всё учтено по закону на декабрь 2026, включая новые правила с 8 октября 2026. На всё нужно около 2 часов, можно за один вечер.\n\n' +
      'Цена 29 €. Оплата картой, Apple Pay или Google Pay. Видео и материалы придут сюда, в этот чат, сразу после оплаты',
    upd: 'Когда поменяется закон по аренде, пришлю сюда, что изменилось',
    after: 'Материалы к видеогайду:\n\n' +
      '📊 Таблица — лист разметки, калькулятор залога, чек-лист, словарик, образец. Откройте и нажмите «Сделать копию», копия будет ваша:\n' +
      '{{videotab}}\n\n' +
      '📝 Фразы хозяину на испанском и учебный договор с ответами:\n' +
      '{{videofrazy}}\n\n' +
      'Как проходить: по порядку, с 1-го видео. Подписывать уже завтра? Короткий путь: видео 3, 5 и 6.\n\n' +
      'Остались пункты «Непонятно»? Письменный разбор вашего договора для вас — 40 € вместо 80 €, ответ по-русски. Пришлите договор сюда файлом или фото и напишите «разбор, видеогайд», я отвечу лично',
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
      'Внутри: откуда взялись Фальяс, календарь по официальной программе 2027, как смотреть масклету, маршрут по лучшим фальям, Офренда, Ночь огня и ночь сожжения, ' +
      'где жить и как передвигаться, интересные факты и музей фальяс, телефоны и чек-лист. 16 страниц с живыми фото с Фальяс 2026.\n\n' +
      'Цена 9 €. Оплата картой, Apple Pay или Google Pay. Оба файла, русский и украинский, придут сюда сразу после оплаты',
    upd: 'Даты и часы сверены с официальной программой 2027. Если организаторы что-то перенесут, пришлю обновлённую версию сюда же',
  },
  // 11.12.2026: комплекты (решение Евгения 21:50). parts — какие гайды считаются купленными
  komplekt1: {
    title: 'Комплект «Аренда жилья + Таблица поиска квартиры»',
    price: '21 €',
    live: true,
    plink: 'plink_1Ulaoa3Ip4no8kRh7BzG3iAA',
    url: 'https://buy.stripe.com/5kQfZa9Xq9Qp6Rse0O1wY0i',
    btn: '🎁 Комплект: Аренда + Таблица поиска — 21 € вместо 24 €',
    files: ['arenda', 'arendaua', 'poisk', 'poiskua'],
    parts: ['arenda', 'poisk'],
    offer: 'Комплект для тех, кто ищет квартиру: гайд «Аренда жилья в Испании» и Таблица поиска квартиры, на русском и украинском.\n\n' +
      'Гайд проведёт по всему пути аренды, от денег на заезд и документов до договора, продления и возврата залога. ' +
      'Таблица поможет сравнить до 30 квартир по баллам, посчитать деньги на въезд и не забыть вопросы на просмотре.\n\n' +
      'Отдельно они стоят 24 €, в комплекте 21 €. Оплата картой, Apple Pay или Google Pay. Всё придёт сюда сразу после оплаты',
    upd: 'Когда поменяются законы по аренде, пришлю обновлённую версию сюда же',
    after: 'Таблица поиска квартиры. Откройте ссылку и нажмите «Создать копию», копия будет ваша.\n\n' +
      'На русском:\n{{poisk}}\n\n' +
      'На украинском:\n{{poiskua}}',
  },
  komplekt2: {
    title: 'Комплект «Приехал в Испанию + Испанский для жизни»',
    price: '22 €',
    live: true,
    plink: 'plink_1Ulapy3Ip4no8kRhqZizDCNE',
    url: 'https://buy.stripe.com/14A14g0mQbYx1x85ui1wY0j',
    btn: '🎁 Комплект: Приехал + Испанский — 22 € вместо 25 €',
    files: ['pervye', 'pervyeua', 'ispanskiy', 'ispanskiyua'],
    parts: ['pervye', 'ispanskiy'],
    offer: 'Комплект для тех, кто только переехал, гайд «Приехал в Испанию» и гайд «Испанский для жизни», на русском и украинском.\n\n' +
      'Первый ведёт по шагам от защиты и NIE до прописки, банка, врача и школы. Второй даёт 100 фраз на те же ситуации, с произношением русскими буквами.\n\n' +
      'Отдельно они стоят 25 €, в комплекте 22 €. Оплата картой, Apple Pay или Google Pay. Все файлы придут сюда сразу после оплаты',
    upd: 'Когда поменяются правила, пришлю обновлённую версию сюда же',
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
  // 24.12.2026: три английских PDF, которые раньше были только на Etsy («да» Евгения 23:20, упор под Pinterest).
  // Файлы: /setfile movingen, /setfile phrasesen, /setfile valenciaen
  movingen: {
    title: 'Moving to Spain Checklist and Planner 2027 (EN)',
    price: '7,90 €', live: false, web: true, lang: 'en',
    plink: 'plink_1UqKSc3Ip4no8kRhnFKNiPeB',
    url: 'https://buy.stripe.com/4gM8wI6Le4w51x86ym1wY0k',
    file: 'Moving-to-Spain-Checklist-2027-Kalmykov-Group.pdf',
  },
  phrasesen: {
    title: 'Spanish Cheat Sheet for Living in Spain, 100 phrases (EN)',
    price: '6,90 €', live: false, web: true, lang: 'en',
    plink: 'plink_1UqKTt3Ip4no8kRhJqjs2xuH',
    url: 'https://buy.stripe.com/fZu5kw2uY3s18ZA1e21wY0l',
    file: 'Spanish-Cheat-Sheet-for-Living-in-Spain-Kalmykov-Group.pdf',
  },
  valenciaen: {
    title: 'Valencia in 3 Days Travel Guide 2027 (EN)',
    price: '6,90 €', live: false, web: true, lang: 'en',
    plink: 'plink_1UqKUw3Ip4no8kRhxTKPXVJn',
    url: 'https://buy.stripe.com/5kQbIUc5yfaJb7IaOC1wY0m',
    file: 'Spain-Travel-Guide-Valencia-3-Days-Kalmykov-Group.pdf',
  },
  // 10.12.2026: гайд «Покупка жилья в Испании 2027» RU + UA + калькулятор (Google Таблицы). Файлы: /setfile pokupka (RU) и /setfile pokupkaua (UA)
  pokupka: {
    title: 'Гайд «Покупка жилья в Испании 2027»',
    price: '19 €',
    live: true, // 10.12.2026 21:31 — «да» Евгения, файлы в боте, перепроверено
    plink: 'plink_1Ul9DQ3Ip4no8kRhrY4H7w5S',
    url: 'https://buy.stripe.com/dRm5kwglO6Ed7Vw5ui1wY08',
    btn: '🏠 Гайд «Покупка жилья в Испании 2027» — 19 €',
    files: ['pokupka', 'pokupkaua'],
    offer: 'Гайд «Покупка жилья в Испании 2027» ведёт от первого просмотра до ключей, на русском и украинском.\n\n' +
      'Внутри 17 страниц: покупка за 10 шагов и сроки, что смотреть на просмотре, как торговаться, договор задатка, проверки до оплаты, ' +
      'налоги по всем 17 регионам, новостройки, пример расчёта на 250 000 €, ипотека для резидентов и нерезидентов, покупка из-за границы, ' +
      'день у нотариуса и 15 частых ошибок. К гайду идёт калькулятор расходов в Google Таблицах на 6 листов, он считает налоги, свои деньги на сделку и платёж по ипотеке.\n\n' +
      'Цена 19 €. Оплата картой, Apple Pay или Google Pay. Оба файла и ссылки на калькулятор придут сюда сразу после оплаты',
    upd: 'Когда поменяются ставки налогов, пришлю обновлённую версию сюда же',
    after: 'Калькулятор расходов к гайду. Откройте ссылку и нажмите «Создать копию», копия будет ваша.\n\n' +
      'На русском:\n{{pokupka}}\n\n' +
      'На украинском:\n{{pokupkaua}}',
  },
  // 10.12.2026: таблица поиска квартиры RU + UA. Файлы (PDF «как получить копию»): /setfile poisk (RU) и /setfile poiskua (UA)
  poisk: {
    title: 'Таблица поиска квартиры в Испании',
    price: '5 €',
    live: true, // 10.12.2026 21:31 — «да» Евгения, файлы в боте, перепроверено
    plink: 'plink_1Ul9Ep3Ip4no8kRh8M9X8Mnh',
    url: 'https://buy.stripe.com/aFa14g8Tmd2B1x88Gu1wY09',
    btn: '🔑 Таблица поиска квартиры — 5 €',
    files: ['poisk', 'poiskua'],
    offer: 'Таблица поиска квартиры в Google Таблицах, на русском и украинском.\n\n' +
      'Внутри 9 листов: сравнение до 30 квартир по баллам, цена за метр и сумма в месяц со счетами, деньги на въезд, проверка бюджета, ' +
      '20 вопросов на просмотре, документы арендатора, права арендатора по закону 2027 года, журнал звонков и список на день въезда.\n\n' +
      'Цена 5 €. Оплата картой, Apple Pay или Google Pay. Ссылки на таблицу придут сюда сразу после оплаты',
    upd: '',
    after: 'Таблица поиска квартиры. Откройте ссылку и нажмите «Создать копию», копия будет ваша.\n\n' +
      'На русском:\n{{poisk}}\n\n' +
      'На украинском:\n{{poiskua}}',
  },
  // 10.12.2026: таблица хозяина квартиры RU + UA (Google Таблицы). Файлы (PDF доступа): /setfile hozyain (RU) и /setfile hozyainua (UA)
  hozyain: {
    title: 'Таблица хозяина квартиры в Испании 2027',
    price: '9 €',
    live: true, // 10.12.2026 21:31 — «да» Евгения, файлы в боте, перепроверено
    plink: 'plink_1Ul9cA3Ip4no8kRhJ7A4RQFh',
    url: 'https://buy.stripe.com/6oU5kwglO9Qpb7IaOC1wY0a',
    btn: '🏘 Таблица хозяина квартиры — 9 €',
    files: ['hozyain', 'hozyainua'],
    offer: 'Таблица хозяина квартиры в Испании 2027 в Google Таблицах, на русском и украинском.\n\n' +
      'Внутри 8 листов: до 5 квартир, аренда по месяцам и долги, расходы по категориям, амортизация 3 %, чистый доход и доходность, ' +
      'облагаемая часть для резидентов, налог нерезидента 19 % или 24 % с разбивкой по кварталам, журнал ремонта с отметкой 15 дней ' +
      'и правила 2027 года по залогу, гарантиям и повышению аренды с учётом нового закона.\n\n' +
      'Цена 9 €. Оплата картой, Apple Pay или Google Pay. Ссылки на таблицу придут сюда сразу после оплаты',
    upd: 'Когда поменяются правила, пришлю обновлённую версию сюда же',
    after: 'Таблица хозяина квартиры. Откройте ссылку и нажмите «Создать копию», копия будет ваша.\n\n' +
      'На русском:\n{{hozyain}}\n\n' +
      'На украинском:\n{{hozyainua}}',
  },
  // 10.12.2026: разговорник «Испанский для жизни в Испании» RU + UA. Файлы: /setfile ispanskiy (RU) и /setfile ispanskiyua (UA)
  ispanskiy: {
    title: 'Гайд «Испанский для жизни в Испании»',
    price: '6 €',
    live: true, // 10.12.2026 21:31 — «да» Евгения, файлы в боте, перепроверено
    plink: 'plink_1Ul9dM3Ip4no8kRhdrywuD6j',
    url: 'https://buy.stripe.com/fZu4gs2uY6Ed1x8g8W1wY0b',
    btn: '🗣 Испанский для жизни — 6 €',
    files: ['ispanskiy', 'ispanskiyua'],
    offer: 'Гайд «Испанский для жизни в Испании», на русском и украинском.\n\n' +
      'Внутри 100 фраз по 12 ситуациям: врач, аптека и экстренные случаи, банк, аренда, поломки дома, миграционная служба, мэрия и прописка, ' +
      'школа, звонки, магазины, работа. У каждой фразы есть произношение русскими буквами с ударением, а в конце словарик, числа и дни недели.\n\n' +
      'Цена 6 €. Оплата картой, Apple Pay или Google Pay. Оба файла придут сюда сразу после оплаты',
    upd: '',
  },
  // 10.12.2026: гид «Валенсия за 3 дня» RU + UA. Файлы: /setfile valencia (RU) и /setfile valenciaua (UA)
  valencia: {
    title: 'Гид «Валенсия за 3 дня»',
    price: '6 €',
    live: true, // 10.12.2026 21:31 — «да» Евгения, файлы в боте, перепроверено
    plink: 'plink_1Ul9eY3Ip4no8kRhY3dQ036v',
    url: 'https://buy.stripe.com/5kQcMYfhK9Qp8ZAg8W1wY0c',
    btn: '🌴 Валенсия за 3 дня — 6 €',
    files: ['valencia', 'valenciaua'],
    offer: 'Гид «Валенсия за 3 дня», на русском и украинском.\n\n' +
      'Внутри маршрут по дням (старый город, Город искусств и наук, пляж, Альбуфера и Русафа) с ценами и моими фото, транспорт из аэропорта и по городу, ' +
      'куда пойти в дождь и с детьми, что попробовать, Фальяс 2027, бюджет на 3 дня, список вещей и заметки, которые можно писать прямо в телефоне.\n\n' +
      'Цена 6 €. Оплата картой, Apple Pay или Google Pay. Оба файла придут сюда сразу после оплаты',
    upd: 'Когда выйдет программа Фальяс 2027, пришлю обновлённую версию сюда же',
  },
  // 11.12.2026: гайды ES для латиноамериканцев. Только на сайте (live: false). Файлы: /setfile <ключ>
  nacionalidades: {
    title: 'Guía «La nacionalidad española en 2 años» (ES)',
    price: '19 €', live: false, web: true, lang: 'es',
    plink: 'plink_1UlJ3w3Ip4no8kRhsxfDIlWH',
    url: 'https://buy.stripe.com/aFa9AMfhK1jTejUbSG1wY0d',
    file: 'Guia-Nacionalidad-espanola-en-2-anos-Kalmykov-Group.pdf',
  },
  ccsees: {
    title: 'Guía «Chuleta CCSE 2027» (ES)',
    price: '7 €', live: false, web: true, lang: 'es',
    plink: 'plink_1UlJ5I3Ip4no8kRhqnOORvMS',
    url: 'https://buy.stripe.com/7sY8wId9C0fPdfQf4S1wY0e',
    file: 'Chuleta-CCSE-2027-Kalmykov-Group.pdf',
  },
  // 30.12.2026: шпаргалка DELE A2. Один товар в боте на два языка (RU и UA) и отдельно ES и EN на сайте. Аудио — страница /dele-audio/, ссылка внутри PDF.
  // Файлы: /setfile dele, /setfile deleua, /setfile delees, /setfile deleen. Исходники на Диске, «Etsy — товары (текущие файлы и исходники)»
  dele: {
    title: 'Шпаргалка «Экзамен DELE A2 2027»',
    price: '7 €',
    live: true, // 30.12.2026 — «да» Евгения 29.12 23:42, файлы в боте
    plink: 'plink_1Us9ku3Ip4no8kRhvrY0Yy69',
    url: 'https://buy.stripe.com/7sY5kw3z22nXgs24qe1wY0p',
    btn: '🎓 Экзамен DELE A2 для гражданства — 7 €',
    files: ['dele', 'deleua'],
    offer: 'Шпаргалка «Экзамен DELE A2 2027», на русском и украинском. Это экзамен по испанскому, который сдают для гражданства Испании.\n\n' +
      'Внутри 32 страницы: сколько нужно баллов и все даты 2027 года, полный пробный экзамен на 50 вопросов с ответами и аудио, ' +
      'шаблоны писем, рассказ в трёх вариантах с разбором, 3 фотографии с диалогами для устной части, грамматика, словарик с переводом и план на 28 дней.\n\n' +
      'Ближайший экзамен 5 марта 2027 года, запись на него до 20 января.\n\n' +
      'Цена 7 €. Оплата картой, Apple Pay или Google Pay. Оба файла придут сюда сразу после оплаты',
    upd: 'Аудио к экзамену открывается по коду внутри файла',
  },
  delees: {
    title: 'Guía «Chuleta DELE A2 2027» (ES)',
    price: '7 €', live: false, web: true, lang: 'es',
    plink: 'plink_1Us9gT3Ip4no8kRh8UMIZwdg',
    url: 'https://buy.stripe.com/5kQ7sE3z20fP3Fg6ym1wY0n',
    file: 'Chuleta-DELE-A2-2027-Kalmykov-Group.pdf',
  },
  deleen: {
    title: 'Guide “DELE A2 Cheat Sheet 2027” (EN)',
    price: '7 €', live: false, web: true, lang: 'en',
    plink: 'plink_1Us9hu3Ip4no8kRhZiSxWlgR',
    url: 'https://buy.stripe.com/eVq28k7Pi7Ih1x85ui1wY0o',
    file: 'DELE-A2-Cheat-Sheet-2027-Kalmykov-Group.pdf',
  },
  arraigoes: {
    title: 'Guía «Arraigo 2027, los 5 caminos» (ES)',
    price: '15 €', live: false, web: true, lang: 'es',
    plink: 'plink_1UlJ6S3Ip4no8kRhjDSDmJSk',
    url: 'https://buy.stripe.com/6oUcMYb1u7IhfnY2i61wY0f',
    file: 'Guia-Arraigo-2027-Kalmykov-Group.pdf',
  },
  homologaciones: {
    title: 'Guía «Homologar tu título en España 2027» (ES)',
    price: '12 €', live: false, web: true, lang: 'es',
    plink: 'plink_1UlJ7Y3Ip4no8kRhyCAx3Gc8',
    url: 'https://buy.stripe.com/8x27sEfhK9Qp5No7Cq1wY0g',
    file: 'Guia-Homologar-titulo-Espana-2027-Kalmykov-Group.pdf',
  },
  canjees: {
    title: 'Guía «Canje del carnet de conducir 2027» (ES)',
    price: '9 €', live: false, web: true, lang: 'es',
    plink: 'plink_1UlJ8a3Ip4no8kRhuNOLxfnr',
    url: 'https://buy.stripe.com/3cIcMY5Ha7Ihb7I3ma1wY0h',
    file: 'Guia-Canje-carnet-de-conducir-2027-Kalmykov-Group.pdf',
  },
};
chistaya(PAID); // без служебных имён JavaScript

// Все ключи файлов, которые можно загрузить через /setfile
// wait: новый файл ещё не в продаже, но /setfile его уже принимает (24.12.2026). Загрузили — перенести ключ в files
export const FILE_KEYS = Object.entries(PAID).flatMap(([k, p]) => (p.files || [k]).concat(p.wait || []));

async function tg(env, method, body) {
  if (body && body.chat_id && env.BOT_KV) { const u = await env.BOT_KV.get('u:' + body.chat_id, 'json').catch(() => null); if (u && u.ua) body = toUa(body); }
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

export function payUrl(key, tgId, code) {
  const p = PAID[key];
  const c = promoOn(p) ? p.promo : code;
  return p.url + '?client_reference_id=tg' + tgId + (c ? '&prefilled_promo_code=' + c : '');
}
// 11.12.2026: скидка в напоминании тем, кто смотрел гайд и не купил (купон «Напоминание в боте — 20 % на 2 дня» в Stripe)
export const REMIND_CODE = 'DVADNYA20';
export function minus20(price) {
  const n = parseFloat(String(price).replace(',', '.')); if (!n) return price;
  return (Math.round(n * 80) / 100).toFixed(2).replace('.', ',').replace(',00', '') + ' €';
}

// 11.12.2026: бесплатный отрывок (3 страницы) — файлы sait/gaidy/otryvok-<ключ>.pdf, открытые, это реклама
export const PREVIEW = { dele: 'dele', arenda: 'arenda', pervye: 'pervye', pokupka: 'pokupka', ispanskiy: 'ispanskiy', valencia: 'valencia', fallas: 'fallas', komplekt1: 'arenda', komplekt2: 'pervye' };
export const PREVIEW_V = 30121; // 28.12.2026 (Фальяс, программа 2027): поменяли отрывки — поднять число, иначе Telegram отдаёт старый файл
export const PREVIEW_UA = { dele: 'deleua', arenda: 'arendaua', komplekt1: 'arendaua', pervye: 'pervyeua', komplekt2: 'pervyeua', pokupka: 'pokupkaua', ispanskiy: 'ispanskiyua', valencia: 'valenciaua', fallas: 'fallasua' }; // 24.12.2026: в украинском боте отдаём украинский отрывок
export const previewUrl = (k, ua) => `https://kalmykovgroup.pages.dev/gaidy/otryvok-${(ua && PREVIEW_UA[k]) || PREVIEW[k]}.pdf?v=${PREVIEW_V}`;

export function offerMsg(key, tgId) {
  const p = PAID[key];
  if (p.soon) return { text: p.offer, reply_markup: { inline_keyboard: [[{ text: '🔔 Сообщить, когда выйдет', callback_data: 'wait:' + key }]] } };
  const text = promoOn(p) ? p.offer.replace(`Цена ${p.price}.`, `Ранняя цена ${p.promoPrice} вместо ${p.price}, ${p.promoNote}.`) : p.offer;
  const kb = [[{ text: `💳 Оплатить ${curPrice(p)}`, url: payUrl(key, tgId) }]];
  if (PREVIEW[key]) kb.push([{ text: '📄 Посмотреть 3 страницы бесплатно', callback_data: 'prev:' + key }]);
  return { text, reply_markup: { inline_keyboard: kb } };
}

// 28.12.2026: ссылки на платные Google Таблицы в открытый код НЕ писать, их скачивали бы бесплатно. В тексте метка {{poisk}}, сами ссылки в KV,
// ключ ssyl: {"poisk":"https://…/copy", …}. Сменили таблицу — поменять там же (dash.cloudflare.com → KV → kalmykov-bot → ssyl) и в PDF доступа.
// Ссылки нет — ничего не отправляем, Евгений получит «НЕ ОТПРАВЛЕНО»
export async function sSsylkami(env, text) {
  if (!text.includes('{{')) return text;
  const m = await env.BOT_KV.get('ssyl', 'json').catch(() => null) || {}; let net = false;
  const t = text.replace(/\{\{(\w+)\}\}/g, (_, k) => Object.hasOwn(m, k) ? m[k] : (net = true, ''));
  return net ? null : t;
}

// 01.01.2027 (да Евгения): одна строка с Telegram-каналом после покупки. Только RU и UA гайды (у них есть кнопки по теме),
// покупателям на испанском и английском канал на русском не нужен. Перевод строк на украинский — ua.js, меняешь здесь — меняй и там
export const kanalStroka = key => ['arenda', 'pokupka', 'hozyain', 'poisk', 'video', 'valencia'].includes(key)
  ? 'Сколько всё стоит в Испании на самом деле, каждый день пишу в Telegram: https://kalmykovgroup.com/go/ekonomika?src=gaid'
  : 'Что меняется в законах Испании и с какой даты, каждый день пишу в Telegram: https://kalmykovgroup.com/go/novosti?src=gaid';
// Отправить купленный гайд человеку (все его файлы). true — ушло всё
export async function sendPaid(env, chat, key) {
  const p = PAID[key], keys = p.files || [key];
  let ok = true;
  for (let i = 0; i < keys.length; i++) {
    const raw = await env.BOT_KV.get('pf:' + keys[i]);
    if (!raw) { ok = false; continue; }
    // 08.12.2026: «v:<file_id>» — файл пришёл как видео, иначе — как документ
    const isV = raw.startsWith('v:'), fid = isV ? raw.slice(2) : raw;
    const first = i === 0 ? `${p.title}\n\nОплата прошла, ${p.parts ? 'комплект' : p.protect ? 'видеогайд' : 'гайд'} ваш. ${p.protect ? '' : 'Сохраните его. '}${p.upd || ''}`.trim() +
      `\n\n🎁 Код на второй наш гайд со скидкой 50 %: ${SECOND_CODE}. Введите его при оплате любого другого гайда` : '';
    const cap = [first, p.names ? p.names[i] : ''].filter(Boolean).join('\n\n') || undefined;
    const body = { chat_id: chat, caption: cap };
    if (p.protect) body.protect_content = true;
    const r = isV ? await tg(env, 'sendVideo', Object.assign(body, { video: fid, supports_streaming: true }))
                  : await tg(env, 'sendDocument', Object.assign(body, { document: fid }));
    if (!(r && r.ok)) ok = false;
  }
  if (p.after) {
    const t = await sSsylkami(env, p.after);
    const r = t && await tg(env, 'sendMessage', { chat_id: chat, text: t, disable_web_page_preview: true }); if (!(r && r.ok)) ok = false;
  }
  // 13.12.2026 (Евгений): под каждым гайдом — реклама по теме
  const rows = paidRows(key); if (rows.length) await tg(env, 'sendMessage', { chat_id: chat, text: kanalStroka(key) + '\n\nПригодится по теме гайда 👇', link_preview_options: { is_disabled: true }, reply_markup: { inline_keyboard: rows } });
  return ok;
}
