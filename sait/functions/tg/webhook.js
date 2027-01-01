import { otkuda, gruppaImya } from '../../_kg/otkuda.js'; // 29.12.2026: какая группа или сеть принесла продажу
import { take, chuzhoy, chistaya, OWN } from '../../_kg/zashchita.js'; // 28.12.2026: защита
import { otchet } from '../../_kg/schet.js';
import { PARTNERS, nomer, kartochka, logLead, NE_DOSHLO } from '../../_kg/partners.js';
import { PAID, FILE_KEYS, offerMsg, sendPaid, btnText, payUrl, PREVIEW, PREVIEW_UA, previewUrl, curPrice } from '../../_kg/paid.js'; // 04.12.2026: платные гайды через Stripe
import { srokiStart, srokiStep, srokiText } from '../../_kg/sroki.js'; // 18.12.2026: «Мои сроки в Испании» — даты и напоминания
import { hotelStep, hotelText, hotelDebug, askCity, askFallas } from '../../_kg/hotels.js'; // 16.12.2026: автоподборка отелей
import { toUa, uaLink } from '../../_kg/ua.js'; // 22.12.2026: украинский режим бота
import { SEGS, segQuestion, segAnswer, guideRows, shareRow, humanRow, RAZBOR_TEXT, HUMAN_TEXT, vnzhStatusQ, vnzhStatusA } from '../../_kg/botplus.js'; // 03.12.2026: доработка бота
import { otelOtchet } from '../../_kg/otel.js'; // 29.12.2026: переходы на отели из постов
import { otkryt, gaidyOtchet } from '../../_kg/gaidy.js'; // 29.12.2026: гайды на главной по кругу
import { pushMenu, pushStep } from '../../_kg/push.js'; // 30.12.2026: уведомления на телефон
import { kodKarmen } from '../../_kg/karmen.js'; // 02.01.2027: закрытая проба «Позвони Кармен»
import { MIF_ROW, mifStart, mifStep, mifOtchet } from '../../_kg/mif.js'; // 28.12.2026: игра «Правда или миф»
// Публичный бот: выдаёт PDF-шпаргалки с сайта и запоминает людей (лиды).
// Переменные в Cloudflare Pages: TG_TOKEN (секрет, вносит Евгений), ADMIN_USERNAME (Kalmykov_broker). Секрет вебхука выводится из токена.
// Хранилище KV с привязкой BOT_KV.
export const GUIDES = {
  chek:     { slug: 'chek-list-arenda', title: 'Чек-лист: 10 пунктов проверить до подписи договора аренды', rent: true, nopage: true, v: 5, btn: '✅ Чек-лист: 10 пунктов до подписи договора' },
  chekua:   { slug: 'chek-list-arenda-ua', title: 'Чек-лист: 10 пунктів перевірити до підпису договору оренди', rent: true, nopage: true, ua: true, hidden: true, v: 5, btn: '✅ Чек-лист: 10 пунктів до підпису договору' },
  shtrafy:  { slug: 'shtrafy-v-ispanii', title: 'Штрафы в Испании: 15 самых частых для приезжих', rent: false, v: 7 },
  vnzh:     { slug: 'vnzh-posle-vremennoy-zashchity', title: 'Временная защита → ВНЖ на 4 года', rent: false, v: 5 },
  // 13.12.2026 (Евгений): главный упор — модификация защиты в ВНЖ, шпаргалка греет к юристам
  oshibki:  { slug: 'oshibki-perehod-s-zashchity-na-vnzh', title: 'Переход с защиты на ВНЖ: 5 ошибок, на которых теряют месяцы', rent: false, v: 5, btn: '⚠️ Защита → ВНЖ: 5 ошибок при переходе' },
  oshibkiua: { slug: 'oshibki-perehod-s-zashchity-na-vnzh-ua', title: 'Перехід із захисту на ВНЖ: 5 помилок, на яких втрачають місяці', rent: false, ua: true, hidden: true, v: 5, btn: '⚠️ Захист → ВНЖ: 5 помилок при переході' },
  // 22.12.2026: украинские версии остальных шпаргалок (tools/gaidy_ua.py и tools/shpargalki_pdf.py). Новая русская шпаргалка — сразу и ключ …ua
  shtrafyua:  { slug: 'shtrafy-v-ispanii-ua', title: 'Штрафи в Іспанії: 15 найчастіших для приїжджих', rent: false, v: 7, ua: true, hidden: true },
  vnzhua:     { slug: 'vnzh-posle-vremennoy-zashchity-ua', title: 'Тимчасовий захист → ВНЖ на 4 роки', rent: false, v: 5, ua: true, hidden: true },
  lovushkiua: { slug: 'lovushki-arendy-v-ispanii-ua', title: 'Оренда в Іспанії: 17 пасток і шахрайств', rent: true, v: 7, ua: true, hidden: true },
  otkazyua:   { slug: 'pochemu-slozhno-snyat-kvartiru-v-ispanii-ua', title: 'Як зняти квартиру в Іспанії: 7 причин відмов', rent: true, v: 6, ua: true, hidden: true },
  klimatua:   { slug: 'gde-zhit-v-ispanii-klimat-i-arenda-ua', title: 'Де жити в Іспанії: клімат і оренда по регіонах', rent: true, v: 6, ua: true, hidden: true },
  uchebaua:   { slug: 'ucheba', title: 'Навчання в Іспанії через курс іспанської', rent: false, ua: true, hidden: true, nopage: true, btn: '🎓 Навчання і віза через курс іспанської', text: "Навчання в Іспанії через курс іспанської: шпаргалка\n\n1. Для візи потрібен повний курс, 20 годин на тиждень, у школі з акредитацією Інституту Сервантеса\n2. Консульство просить показати 600 € на кожен місяць навчання. За 9 місяців це 5 400 €, за рік 7 200 €\n3. Сам курс на 9 місяців коштує приблизно 5 000–5 300 €\n4. Кімната у Валенсії 400–500 € на місяць, а всього на життя без курсу йде близько 730–950 €\n5. Документи подають у консульстві своєї країни щонайменше за 2 місяці до початку курсу. Туристом з Іспанії подати під мовний курс не можна\n6. Працювати під час курсу можна тільки з окремим дозволом\n7. Після мови зазвичай ідуть до коледжу або університету, там уже дозволяють працювати до 30 годин на тиждень\n\nЦифри на грудень 2026 року. Увесь розрахунок по місяцях: https://kalmykovgroup.com/polezno/ua/skolko-stoit-uchitsya-9-mesyatsev-v-valensii?src=bot\n\nТочну ціну на ваші дати назве спеціаліст школи, заявка безкоштовна: https://kalmykovgroup.com/shkoly/ua?src=botua" },
  zadatokua:  { slug: 'pered-zadatkom', title: 'Купівля в Іспанії: 5 пунктів перевірити до завдатку', rent: false, ua: true, hidden: true, nopage: true, btn: '🏠 Купівля: 5 пунктів до завдатку', text: "Купівля квартири в Іспанії: 5 пунктів перевірити до завдатку\n\n1. Витяг із реєстру (nota simple). Хто реальний власник, чи немає іпотеки, арешту або інших обтяжень. Замовляється онлайн у Реєстрі власності. Дивіться свіжий, а не той, що продавець приніс місяць тому\n\n2. Довідка від спільноти будинку, що боргів немає. Борги перед спільнотою за поточний рік і 3 попередні переходять разом із квартирою на нового власника. Довідку підписує адміністратор або голова спільноти\n\n3. Податок на нерухомість (IBI). Попросіть останню квитанцію про оплату: несплачений податок теж лишається на квартирі\n\n4. Документи на саму квартиру: енергетичний сертифікат і дозвіл на заселення (у Валенсійській спільноті це ліцензія другого заселення). Без них бувають проблеми і з угодою, і з підключенням води та світла\n\n5. Який договір завдатку підписуєте. Найчастіше це arras penitenciales: передумали ви, і завдаток лишається продавцю, передумав продавець, і він повертає вам подвійну суму. У договорі мають бути ціна, строк угоди, хто платить витрати і що буде, якщо банк не дасть іпотеку\n\nДоговір завдатку до підпису краще показати юристу, бо купівлю я сам не розбираю. Перша консультація в юристів, з якими я працюю, безкоштовна: https://kalmykovgroup.com/yuristy/zayavka/?src=bot_zadatok&lang=ua" },
  lovushki: { slug: 'lovushki-arendy-v-ispanii', title: 'Аренда в Испании: 17 ловушек и мошенничеств', rent: true, v: 7 },
  otkazy:   { slug: 'pochemu-slozhno-snyat-kvartiru-v-ispanii', title: 'Как снять квартиру в Испании: 7 причин отказов', rent: true, v: 6 },
  klimat:   { slug: 'gde-zhit-v-ispanii-klimat-i-arenda', title: 'Где жить в Испании: климат и аренда по регионам', rent: true, v: 6 },
  // 18.12.2026: школы — главный упор, шпаргалка ведёт к заявке в школу. Ссылка: ?start=ucheba_<метка>
  ucheba:   { slug: 'ucheba', title: 'Учёба в Испании через курс испанского', rent: false, nopage: true, btn: '🎓 Учёба и виза через курс испанского', text: "Учёба в Испании через курс испанского: шпаргалка\n\n1. Для визы нужен полный курс, 20 часов в неделю, в школе с аккредитацией Института Сервантеса\n2. Консульство просит показать 600 € на каждый месяц учёбы. За 9 месяцев это 5 400 €, за год 7 200 €\n3. Сам курс на 9 месяцев стоит примерно 5 000–5 300 €\n4. Комната в Валенсии 400–500 € в месяц, а всего на жизнь без курса уходит около 730–950 €\n5. Документы подают в консульстве своей страны минимум за 2 месяца до начала курса. Туристом из Испании подать под языковой курс нельзя\n6. Работать во время курса можно только с отдельным разрешением\n7. После языка обычно идут в колледж или университет, там уже разрешают работать до 30 часов в неделю\n\nЦифры на декабрь 2026 года. Весь расчёт по месяцам: https://kalmykovgroup.com/polezno/skolko-stoit-uchitsya-9-mesyatsev-v-valensii?src=bot\n\nТочную цену на ваши даты назовёт специалист школы, заявка бесплатная: https://kalmykovgroup.com/shkoly/?src=bot" },
  zadatok:  { slug: 'pered-zadatkom', title: 'Покупка в Испании: 5 пунктов проверить до задатка', rent: false, nopage: true, btn: '🏠 Покупка: 5 пунктов до задатка', text: "Покупка квартиры в Испании: 5 пунктов проверить до задатка\n\n1. Выписка из реестра (nota simple). Кто реальный собственник, нет ли ипотеки, ареста или других обременений. Заказывается онлайн в Регистре собственности. Смотрите свежую, а не ту, что продавец принёс месяц назад\n\n2. Справка от общины дома, что долгов нет. Долги перед общиной за текущий год и 3 прошлых переходят вместе с квартирой на нового хозяина. Справку подписывает администратор или председатель общины\n\n3. Налог на недвижимость (IBI). Попросите последнюю квитанцию об оплате: неоплаченный налог тоже остаётся на квартире\n\n4. Документы на саму квартиру: энергетический сертификат и разрешение на заселение (в Валенсийском сообществе — лицензия второго заселения). Без них бывают проблемы и со сделкой, и с подключением воды и света\n\n5. Какой договор задатка подписываете. Чаще всего это arras penitenciales: передумали вы — задаток остаётся продавцу, передумал продавец — возвращает вам двойную сумму. В договоре должны быть цена, срок сделки, кто платит расходы и что будет, если банк не даст ипотеку\n\nДоговор задатка до подписи лучше показать юристу, потому что покупку я сам не разбираю. Первая консультация у юристов, с которыми я работаю, бесплатная: kalmykovgroup.com/yuristy/zayavka/?src=bot_zadatok" },
};
chistaya(GUIDES); // без служебных имён JavaScript
const SITE = 'https://kalmykovgroup.com';
// Прогрев (решение Евгения 18.11.2026): сразу после PDF — следующая шпаргалка по теме первой кнопкой
export const NEXT = { chek: 'lovushki', lovushki: 'chek', otkazy: 'chek', klimat: 'otkazy', shtrafy: 'vnzh', vnzh: 'oshibki', oshibki: 'vnzh' }; chistaya(NEXT);

// 10.12.2026 (решение Евгения): меню короткое — 3 бесплатные шпаргалки и 2 платных гайда, чередуются по дням и людям; остальное за кнопками «Все…»
const FREE_ROWS = Object.entries(GUIDES).filter(([k, g]) => !g.hidden).map(([k, g]) => [{ text: g.btn || g.title, callback_data: 'g:' + k }]);
const FREE_ROWS_UA = Object.keys(GUIDES).filter(k => !GUIDES[k].hidden && GUIDES[k + 'ua']).map(k => [{ text: GUIDES[k + 'ua'].btn || GUIDES[k + 'ua'].title, callback_data: 'g:' + k + 'ua' }]);
const GUIDES_UA = Object.fromEntries(Object.keys(GUIDES).filter(k => GUIDES[k + 'ua']).map(k => [k, GUIDES[k + 'ua']]));
const freeRows = env => env.UA ? FREE_ROWS_UA : FREE_ROWS;
const PAID_ROWS = () => Object.entries(PAID).filter(([k, p]) => p.live).map(([k, p]) => [{ text: btnText(p), callback_data: 'buy:' + k }]);
const NEWS_ROW = [{ text: '📰 Новости Испании каждый день', url: 'https://t.me/+DF-daga43CM5MzVk' }];
const LANG_ROW = env => [{ text: '📰 Новости', url: 'https://t.me/+DF-daga43CM5MzVk' }, { text: '📲 На телефон', url: SITE + '/prilozhenie/' + (env.UA ? 'ua' : '') + '?src=bot' }, env.UA ? { text: 'По-русски', callback_data: 'lang:ru' } : { text: 'Українською', callback_data: 'lang:ua' }]; // 22.12.2026: язык — в той же строке, меню не длиннее
// 16.12.2026 (Евгений): автоподборка отелей — кнопками город, даты, люди, бюджет; бот сам ищет в LiteAPI (sait/_kg/hotels.js)
const HOTEL_ROW = [{ text: '🏨 Подобрать отель на ваши даты', callback_data: 'hh' }];
const SROKI_ROW = [{ text: '📅 Мои сроки: напомню заранее', callback_data: 'sr:' }];
async function hotelAsk(env, chat, from, src, fallas) {
  await remember(env, from, '', src || '');
  await tg(env, 'sendMessage', Object.assign({ chat_id: chat }, (fallas && askFallas()) || askCity()));
  const admin = env.BOT_KV && await env.BOT_KV.get('admin');
  if (admin && String(chat) !== admin) await tg(env, 'sendMessage', { chat_id: admin, text: `🏨 Открыл подборку отелей${fallas ? ' на Фальяс' : ''}: ${[from.first_name, from.last_name].filter(Boolean).join(' ')}${from.username ? ' @' + from.username : ''}${src ? ', откуда: ' + src : ''}` });
}
function shortMenu(chat, env) {
  const paid = PAID_ROWS();
  // 18.12.2026 (Евгений: «опять огромный список»): не больше 5 строк — одна шпаргалка дня, две кнопки «все», отель, сроки, новости. Новое не добавлять строкой, а менять местами
  // 28.12.2026 («да» Евгения): на месте «шпаргалки дня» игра «Правда или миф», все шпаргалки за своей кнопкой
  return [MIF_ROW].concat([[{ text: '📚 Шпаргалки (' + freeRows(env).length + ')', callback_data: 'allfree' }, { text: '🛒 Гайды (' + paid.length + ')', callback_data: 'allpaid' }]],
    [HOTEL_ROW, SROKI_ROW, LANG_ROW(env)]);
}

async function hookSecret(env) {
  const h = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('kalmykov-bot:' + env.TG_TOKEN));
  return [...new Uint8Array(h)].map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 40);
}

async function tg(env, method, body) {
  if (env.UA && body && String(body.chat_id) === env.UA) body = toUa(body); // сообщения Евгению и партнёрам (другой chat_id) не трогаем
  const r = await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body),
  });
  return r.json();
}

async function sendGuide(env, chat, key, u) {
  if (env.UA && GUIDES[key + 'ua']) key += 'ua';
  const g = GUIDES[key], base = g && g.ua ? key.slice(0, -2) : key;
  if (!g) return sendMenu(env, chat);
  if (g.text) { await tg(env, 'sendMessage', { chat_id: chat, text: g.text }); } else
  await tg(env, 'sendDocument', {
    chat_id: chat,
    document: `${SITE}/gaidy/${g.slug}.pdf${g.v ? '?v=' + g.v : ''}`, // 13.12.2026: ?v= — чтобы Telegram не отдавал старую версию PDF
    caption: g.ua ? `${g.title}\n\nЗбережіть, щоб був під рукою${g.nopage ? '' : `. Докладніше на сайті: ${SITE}/gaidy/${g.slug}?src=bot`}` : g.nopage ? `${g.title}\n\nСохраните, чтобы был под рукой` : `${g.title}\n\nСохраните, чтобы была под рукой. Подробнее на сайте: ${SITE}/gaidy/${g.slug}?src=bot`,
  });
  // 05.12.2026 (решение Евгения): коротко — следующая шпаргалка, один канал, 4 кнопки, без большой карточки. Экономика — в цепочке через день
  const nk = NEXT[base] && (g.ua ? NEXT[base] + 'ua' : NEXT[base]);
  const nx = nk && GUIDES[nk] ? (GUIDES[nk].btn || GUIDES[nk].title).replace(/^[^А-Яа-яЁёІіЇїЄє]+/, '') : '';
  const text = (nx ? `Следом пригодится шпаргалка «${nx}» 👇\n\n` : '') + 'Новости и законы Испании каждый день — в канале https://t.me/+DF-daga43CM5MzVk';
  await tg(env, 'sendMessage', {
    chat_id: chat, text, link_preview_options: { is_disabled: true },
    reply_markup: { inline_keyboard: (nx ? [[{ text: '👉 ' + nx, callback_data: 'g:' + nk }]] : []).concat(guideRows(base), [[{ text: '📚 Все шпаргалки и гайды', callback_data: 'menu' }]]) },
  });
  // 16.12.2026: после шпаргалки «Защита → ВНЖ» — вопрос о статусе и переход к юристам (вместо общего вопроса)
  if (key === 'oshibki' || key === 'oshibkiua') { await tg(env, 'sendMessage', Object.assign({ chat_id: chat }, vnzhStatusQ(!!g.ua))); return; }
  // 03.12.2026: первый раз — вопрос «Вы сейчас…», дальше шпаргалки и партнёры под человека
  if (u && !u.seg && !u.segq) { await tg(env, 'sendMessage', Object.assign({ chat_id: chat }, segQuestion())); u.segq = 1; if (env.BOT_KV) await env.BOT_KV.put('u:' + u.id, JSON.stringify(u)); }
}

async function sendMenu(env, chat) {
  await tg(env, 'sendMessage', {
    chat_id: chat,
    text: 'Добрый день! Здесь бесплатные шпаргалки и гайды по жизни в Испании. Выберите, что прислать 👇',
    reply_markup: { inline_keyboard: shortMenu(chat, env) },
  });
}

async function remember(env, from, key, src) {
  if (!env.BOT_KV || !from) return;
  const id = String(from.id);
  // 23.12.2026: хранилище не ответило — человека не трогаем. Раньше сбой читался как «новый», и запись с его покупками затиралась
  let old; try { old = await (env.BOT_KV.strict || env.BOT_KV).get('u:' + id, 'json'); } catch (e) { return; }
  const now = new Date().toISOString();
  const u = old || { id, first: now, name: [from.first_name, from.last_name].filter(Boolean).join(' '), username: from.username || '', lang: from.language_code || '', guides: [] };
  if (env.UA) u.ua = 1; // 22.12.2026: язык человека, дальше бот пишет по-украински сам
  if (key && !u.guides.includes(key)) u.guides.push(key);
  if (src && !u.src) u.src = src; // откуда пришёл впервые: site, ig, fb, tt, yt…
  // Прогрев: через 7 дней после первой шпаргалки про аренду — одно сообщение (отправляет /tg/drip)
  if (key && GUIDES[key] && GUIDES[key].rent && !GUIDES[key].ua && !u.d7) u.d7 = Date.now() + 7 * 864e5;
  // 03.12.2026: цепочка — через 1 день следующая шпаргалка, через 3 дня предложение по теме (/tg/drip)
  if (key && GUIDES[key] && !u.c1) { u.c1 = Date.now() + 864e5; u.c3 = Date.now() + 3 * 864e5; }
  u.last = now;
  await env.BOT_KV.put('u:' + id, JSON.stringify(u));
  // Евгению — уведомление о каждом новом человеке
  if (!old && env.ADMIN_USERNAME && from.username !== env.ADMIN_USERNAME) {
    const admin = await env.BOT_KV.get('admin');
    if (admin) await tg(env, 'sendMessage', { chat_id: admin, text: `🆕 Новый в боте: ${u.name}${u.username ? ' @' + u.username : ''}, взял: ${key || 'меню'}${src ? ', откуда: ' + src : ''}` });
  }
  // 03.12.2026: пришёл по ссылке друга (?start=…_ref<id>) — счётчик приглашённых
  if (!old && src && /^ref\d+$/.test(src) && src.slice(3) !== id) { const rk = 'ref:' + src.slice(3); await env.BOT_KV.put(rk, String(Number(await env.BOT_KV.get(rk) || 0) + 1)); }
  return u;
}


// 11.12.2026: человек открыл платный гайд — запоминаем (для /views и напоминания через сутки) и пишем Евгению, какой гайд и откуда
const SRC_NAMES = { site: 'сайт', ig: 'Instagram', fb: 'Facebook', tt: 'TikTok', yt: 'YouTube', th: 'Threads', nz: 'канал новостей', tg: 'Telegram', dm: 'личка', bot: 'меню бота', menu: 'меню бота' };
async function paidView(env, u, from, k, src) {
  if (!env.BOT_KV || !u) return;
  const p = PAID[k] || {};
  const bought = (u.bought || []).map(b => PAID[b] ? PAID[b].title : b);
  u.vw = { k, at: Date.now(), src: src || 'menu' }; delete u.vwdone;
  await env.BOT_KV.put('u:' + u.id, JSON.stringify(u));
  const admin = await env.BOT_KV.get('admin');
  if (!admin || String(from.id) === admin) return;
  const who = [from.first_name, from.last_name].filter(Boolean).join(' ') + (from.username ? ' @' + from.username : '');
  const sn = s => SRC_NAMES[s] || (/ua$/.test(s || '') && SRC_NAMES[s.slice(0, -2)] ? SRC_NAMES[s.slice(0, -2)] + ' (UA)' : s) || 'без метки';
  await tg(env, 'sendMessage', { chat_id: admin, text:
    `👀 Смотрит платный гайд: ${who}\n` +
    `Гайд: ${p.title || k}, ${p.price || ''}\n` +
    `Открыл: ${sn(src || 'menu')}${u.src ? ', в боте с ' + (u.first || '').slice(0, 10) + ', пришёл из: ' + sn(u.src) : ''}\n` +
    (bought.length ? `Уже покупал: ${bought.join(', ')}\n` : '') +
    `Это ещё не покупка. Оплатит — придёт «💶 Продажа»` });
}

// Заявки партнёрам через бот (22.11.2026): /start p_<партнёр>_<откуда> — клиент; /start reg_<партнёр> — партнёр один раз подключается
// 26.11.2026: язык клиента (ru/ua/en/es) — ответ бота на его языке, в карточке партнёру язык виден
// 26.11.2026 22:36 (Евгений): клиенту коротко — без номера заявки и «от Kalmykov Group», только кнопка к специалисту
const PL = {
  ru: () => ['Вы попали к специалисту. Нажмите кнопку «Написать специалисту» 👇', 'Написать специалисту'],
  ua: () => ['Ви потрапили до фахівця. Натисніть кнопку «Написати фахівцю» 👇', 'Написати фахівцю'],
  en: () => ['You are in touch with the specialist. Tap «Message the specialist» 👇', 'Message the specialist'],
  es: () => ['Ya estás con el especialista. Pulsa «Escribir al especialista» 👇', 'Escribir al especialista'],
};
chistaya(PL); // без служебных имён JavaScript
async function partnerLead(env, m, key, src, lang) {
  lang = PL[lang] ? lang : 'ru';
  const p = PARTNERS[key]; const chat = m.chat.id; const f = m.from || {};
  // 26.11.2026 22:45: пробные нажатия Евгения (его аккаунты) — без номера, таблицы и карточки партнёру, только тот же ответ клиенту
  if (OWN.includes((f.username || '').toLowerCase()) || (env.ADMIN_USERNAME && f.username === env.ADMIN_USERNAME)) {
    const [t0, b0] = PL[lang]('', p);
    await tg(env, 'sendMessage', { chat_id: chat, text: t0, reply_markup: { inline_keyboard: [[{ text: b0, url: p.tg }]] } });
    await tg(env, 'sendMessage', { chat_id: chat, text: 'ТЕСТ: это ваш аккаунт — заявку не создаю, партнёру не отправляю' });
    return;
  }
  const { num, povtor } = await nomer(env, key, ['@' + (f.username || 'id' + f.id)]);
  const name = [f.first_name, f.last_name].filter(Boolean).join(' ');
  const who = name + (f.username ? ' @' + f.username : '');
  await logLead(key, num, 'Telegram', who, lang === 'ru' ? src : src + '-' + lang, env);
  try { await remember(env, f, '', src); } catch (e) { /* хранилище не пишет — заявка важнее */ }
  const card = kartochka(povtor, num, `🆕 Заявка ${num} от Kalmykov Group\nТема: ${p.topic}${lang === 'ru' ? '' : '\nЯзык клиента: ' + lang.toUpperCase()}\nКлиент: ${who}\nОн сейчас напишет вам в Telegram${f.username ? '' : ' (ника нет — ждите его сообщения)'}`);
  const btn = f.username ? { reply_markup: { inline_keyboard: [[{ text: 'Написать клиенту', url: 'https://t.me/' + f.username }]] } } : {};
  const pchat = env.BOT_KV && await env.BOT_KV.get('pchat3:' + key);
  const got = pchat ? ((await tg(env, 'sendMessage', Object.assign({ chat_id: pchat, text: card }, btn))) || {}).ok : false;
  const admin = env.BOT_KV && await env.BOT_KV.get('admin');
  if (admin) await tg(env, 'sendMessage', { chat_id: admin, text: card + (pchat ? (got ? '' : NE_DOSHLO) : '\n⚠️ Партнёр ещё не подключён к боту') });
  const [txt, bt] = PL[lang](num, p);
  await tg(env, 'sendMessage', { chat_id: chat, text: txt, reply_markup: { inline_keyboard: [[{ text: bt, url: p.tg }]] } });
}
async function partnerReg(env, m, key) {
  const chat = String(m.chat.id); const f = m.from || {};
  // 22.11.2026: второй аккаунт Евгения тоже не подключаем как партнёра
  if ((env.ADMIN_USERNAME && f.username === env.ADMIN_USERNAME) || OWN.includes((f.username || '').toLowerCase())) { await tg(env, 'sendMessage', { chat_id: chat, text: 'Ссылка работает. Это ссылка для партнёра — вас не подключаю, заявки пойдут партнёру, вам копия' }); return; }
  const old = await env.BOT_KV.get('pchat3:' + key);
  const admin = await env.BOT_KV.get('admin');
  if (admin && chat === admin) { await tg(env, 'sendMessage', { chat_id: chat, text: 'Ссылка работает. Это ссылка для партнёра — этот аккаунт не подключаю, сюда и так приходят копии заявок' }); return; }
  if (old && old !== chat) { await tg(env, 'sendMessage', { chat_id: chat, text: 'Этот раздел уже подключён. Если это ошибка — напишите Евгению' }); if (admin) await tg(env, 'sendMessage', { chat_id: admin, text: `⚠️ Попытка подключиться к заявкам «${key}» с другого аккаунта: ${f.first_name || ''} @${f.username || '—'}` }); return; }
  if (old === chat) { await tg(env, 'sendMessage', { chat_id: chat, text: 'Вы уже подключены, всё работает. Заявки от Kalmykov Group будут приходить сюда' }); return; }
  // 28.12.2026: ссылка подключения видна в открытом коде, и посторонний мог подключиться вместо партнёра и получать телефоны клиентов.
  // Теперь подключает только Евгений кнопкой. Партнёр нажал «Старт» несколько раз — Евгению один вопрос в 5 минут (повтор помним в кэше)
  await tg(env, 'sendMessage', { chat_id: chat, text: 'Запрос отправлен. Как только Евгений подтвердит, сюда начнут приходить заявки от Kalmykov Group' });
  if (!admin || !(await take('reg|' + key + '|' + chat, 1, 300))) return;
  await tg(env, 'sendMessage', { chat_id: admin, text: `🔴 НУЖЕН ВАШ ОТВЕТ\nК заявкам «${PARTNERS[key].topic}» (${PARTNERS[key].who}) хочет подключиться ${[f.first_name, f.last_name].filter(Boolean).join(' ')}, ${f.username ? '@' + f.username : 'ника нет'}.\nОн будет получать имена и телефоны клиентов. Это ${PARTNERS[key].who}?`,
    reply_markup: { inline_keyboard: [[{ text: '✅ Да, подключить', callback_data: `rg:${key}:${chat}:y` }, { text: '🚫 Нет, чужой', callback_data: `rg:${key}:${chat}:n` }]] } });
}
// ответ Евгения на запрос партнёра. Кнопку может прислать и чужая программа, поэтому проверяем, кто нажал
async function regOtvet(env, q, data) {
  const m = /^rg:([a-z]+):(\d+):([yn])$/.exec(data), qc = q.message.chat.id;
  if (!m || !PARTNERS[m[1]] || !svoy(env, q.from) || !env.BOT_KV) return;
  const [, key, chat, yn] = m;
  if (yn === 'n') { await tg(env, 'sendMessage', { chat_id: qc, text: '🚫 Не подключил. Заявки этому человеку не пойдут' }); return; }
  const old = await env.BOT_KV.get('pchat3:' + key);
  if (old && old !== chat) { await tg(env, 'sendMessage', { chat_id: qc, text: `Раздел «${PARTNERS[key].topic}» уже подключён к другому аккаунту, ничего не менял. Партнёр сменил аккаунт — напишите Claude` }); return; }
  await env.BOT_KV.put('pchat3:' + key, chat);
  await tg(env, 'sendMessage', { chat_id: chat, text: 'Готово! Сюда будут приходить заявки от Kalmykov Group с номером и контактом клиента' });
  await tg(env, 'sendMessage', { chat_id: qc, text: `✅ Подключил: ${PARTNERS[key].topic}, ${PARTNERS[key].who}` });
}

// 22.12.2026: язык человека. Украинская ссылка главнее, иначе — что запомнили. env общий на все запросы, поэтому кладём в свою копию
async function langEnv(env, from, chat, pl) {
  const e = Object.create(env);
  const u = env.BOT_KV && from && await env.BOT_KV.get('u:' + from.id, 'json');
  if (uaLink(pl) || (u && u.ua)) e.UA = String(chat);
  return e;
}
const svoy = (env, f) => !!f && (f.username === env.ADMIN_USERNAME || OWN.includes((f.username || '').toLowerCase()));   // свои нажатия в счёт игры не идут
export async function onRequestPost({ request, env }) {
  if (!env.TG_TOKEN || request.headers.get('x-telegram-bot-api-secret-token') !== await hookSecret(env)) return new Response('no', { status: 403 });
  const up = await request.json();
  try {
    // 28.12.2026: с одного аккаунта не больше 60 нажатий за 10 минут и 300 в сутки. Иначе один человек съел бы суточный лимит хранилища
    // (1000 записей), и бот с каналами встали бы до утра. Чужой под именем Евгения прав не получает (zashchita.js)
    const kto = (up.message || up.callback_query || {}).from;
    if (kto) {
      if (kto.is_bot) return new Response('ok');
      const t = Date.now();
      if (await chuzhoy(env, kto)) kto.username = '';
      if (!svoy(env, kto) && (!(await take('bot|' + kto.id + '|' + Math.floor(t / 6e5), 60, 600)) || !(await take('botd|' + kto.id + '|' + Math.floor(t / 864e5), 300, 86400)))) return new Response('ok');
    }
    // 14.12.2026 (Евгений): любой пост в канале новостей (анонс эфира, ручной пост) — запоминаем время, роботы ждут 2 часа
    if (up.channel_post && env.BOT_KV && env.NEWS_CHANNEL && ('@' + (up.channel_post.chat.username || '')).toLowerCase() === String(env.NEWS_CHANNEL).toLowerCase()) {
      await env.BOT_KV.put('chan:last', String(Date.now()), { expirationTtl: 3 * 86400 });
      return new Response('ok');
    }
    if (up.message) {
      const m = up.message, chat = m.chat.id, text = (m.text || '').trim();
      if (m.from && env.ADMIN_USERNAME && m.from.username === env.ADMIN_USERNAME && env.BOT_KV && chat === m.from.id && await env.BOT_KV.get('admin') !== String(chat)) await env.BOT_KV.put('admin', String(chat)); // 28.12.2026: только из лички, не из группы
      // 04.12.2026: Евгений присылает PDF платного гайда с подписью «/setfile arenda» — бот запоминает файл
      if ((m.document || m.video) && m.from && (m.from.username === env.ADMIN_USERNAME || OWN.includes((m.from.username || '').toLowerCase())) && /^\/setfile\s+\w+/.test(m.caption || '')) {
        const k = (m.caption.split(/\s+/)[1] || '').toLowerCase();
        if (FILE_KEYS.includes(k)) { const t = (PAID[k] || Object.values(PAID).find(p => [].concat(p.files || [], p.wait || []).includes(k))).title; await env.BOT_KV.put('pf:' + k, m.video ? 'v:' + m.video.file_id : m.document.file_id); { const ok = Object.keys(PAID).find(pk => PAID[pk] === (PAID[k] || Object.values(PAID).find(p => [].concat(p.files || [], p.wait || []).includes(k)))); if (ok && PREVIEW[ok]) await tg(env, 'sendMessage', { chat_id: chat, text: `⚠️ Гайд обновлён. У него есть бесплатный отрывок из 3 страниц, он остался от старой версии. Скажите Claude «перережь отрывок ${ok}», и он вырежет его из нового файла` }); } await tg(env, 'sendMessage', { chat_id: chat, text: `✅ Файл ${k} для «${t}» сохранён. Покупатели получат именно его` }); }
        else await tg(env, 'sendMessage', { chat_id: chat, text: 'Не знаю такой гайд. Есть: ' + FILE_KEYS.join(', ') });
        return new Response('ok');
      }
      const pl = text.startsWith('/start') ? (text.split(' ')[1] || '') : '';
      env = await langEnv(env, m.from, chat, pl);
      const bm = pl.match(/^buy(?:-([a-z0-9]+))?(?:_([a-z0-9]*))?$/i);
      if (bm) {
        const k = PAID[(bm[1] || 'arenda').toLowerCase()] ? (bm[1] || 'arenda').toLowerCase() : 'arenda';
        const u = await remember(env, m.from, '', bm[2] || '');
        await tg(env, 'sendMessage', Object.assign({ chat_id: chat }, offerMsg(k, m.from.id)));
        if (!svoy(env, m.from)) await otkryt(env, k, (bm[2] || '').toLowerCase());
        await paidView(env, u, m.from, k, bm[2] || 'link');
        return new Response('ok');
      }
      if (pl === 'paid') {
        const u = await remember(env, m.from, '');
        const got = u && (u.bought || []).length;
        await tg(env, 'sendMessage', { chat_id: chat, text: got ? 'Оплата прошла, гайд уже выше в этом чате. Сохраните его, чтобы был под рукой' : 'Оплата прошла. Гайд придёт сюда в течение минуты. Если не пришёл, напишите сюда, пришлю лично', reply_markup: { inline_keyboard: shortMenu(chat, env) } });
        return new Response('ok');
      }
      const pm = pl.match(/^p_([a-z]+)(?:_([a-z0-9]*))?(?:_(ru|ua|en|es))?$/i), rm = pl.match(/^reg_([a-z]+)$/i);
      if (pm && PARTNERS[pm[1]]) { await partnerLead(env, m, pm[1], pm[2] || 'site', (pm[3] || 'ru').toLowerCase()); }
      else if (rm && PARTNERS[rm[1]] && env.BOT_KV) { await partnerReg(env, m, rm[1]); }
      else if (/^srokiu?a?(-[a-z]+)?(_|$)/i.test(pl) && env.BOT_KV) {
        const [sk = '', ssrc = ''] = pl.toLowerCase().split('_'); await remember(env, m.from, '', ssrc);
        await srokiStart({ tg, env, chat, from: m.from }, sk.split('-')[1] || '', sk.startsWith('srokiua') || !!env.UA);
      }
      else if (/^mif(ua)?(_|$)/i.test(pl)) { await remember(env, m.from, '', pl.toLowerCase().split('_')[1] || ''); await mifStart({ tg, env, chat, svoy: svoy(env, m.from) }); }
      else if (/^hotel-fallas(_|$)/i.test(pl)) { await hotelAsk(env, chat, m.from, pl.split('_')[1] || '', true); }
      else if (/^hotel(_|$)/i.test(pl)) { await hotelAsk(env, chat, m.from, pl.split('_')[1] || ''); }
      else if (text.startsWith('/start')) {
        // ?start=<ключ>_<метка источника>, например chek_site, shtrafy_ig
        const [key = '', src = ''] = (text.split(' ')[1] || '').split('_');
        const u = await remember(env, m.from, key, src);
        if (GUIDES[key]) await sendGuide(env, chat, key, u); else { await sendMenu(env, chat); if (u && !u.seg && !u.segq) { await tg(env, 'sendMessage', Object.assign({ chat_id: chat }, segQuestion())); u.segq = 1; await env.BOT_KV.put('u:' + u.id, JSON.stringify(u)); } }
      } else if (text === '/hoteltest' && m.from && m.from.username === env.ADMIN_USERNAME) {
        await tg(env, 'sendMessage', { chat_id: chat, text: await hotelDebug(env) });
      } else if (text === '/partners' && m.from && m.from.username === env.ADMIN_USERNAME) {
        const lines = [];
        for (const k of Object.keys(PARTNERS)) { const c = await env.BOT_KV.get('pchat3:' + k); lines.push(`${PARTNERS[k].topic} (${PARTNERS[k].who}): ${c ? 'подключён, чат ' + c : 'не подключён'}`); }
        await tg(env, 'sendMessage', { chat_id: chat, text: lines.join('\n') });
      } else if ((text === '/digest_on' || text === '/digest_off') && m.from && m.from.username === env.ADMIN_USERNAME) {
        await env.BOT_KV.put('digest_on', text === '/digest_on' ? '1' : '0');
        await tg(env, 'sendMessage', { chat_id: chat, text: text === '/digest_on' ? 'Новости недели будут уходить всем по воскресеньям' : 'Новости недели — только вам превью' });
      } else if ((text === '/waitlist' || text === '/waitsend') && m.from && (m.from.username === env.ADMIN_USERNAME || OWN.includes((m.from.username || '').toLowerCase()))) {
        // 08.12.2026: лист ожидания видеогайда. /waitlist — сколько и кто; /waitsend — разослать (каждому один раз, потом ключ wait: удаляется)
        const wl = await env.BOT_KV.list({ prefix: 'wait:video:' }); const who = []; let sent = 0, fail = 0;
        for (const k of wl.keys) {
          const id = k.name.split(':')[2]; const u = await env.BOT_KV.get('u:' + id, 'json') || {};
          who.push(`${[u.first_name, u.last_name].filter(Boolean).join(' ') || u.name || id}${u.username ? ' @' + u.username : ''}`);
          if (text === '/waitsend') {
            const r = await tg(env, 'sendMessage', { chat_id: id, text: 'Видеогайд «Договор без ловушек» вышел, вы просили сообщить первым.\n\n6 коротких видео, таблица с калькулятором залога, фразы хозяину на испанском и учебный договор. Проверяете свой договор сами, за один вечер.\n\nЦена 29 €, всё придёт сюда сразу после оплаты', reply_markup: { inline_keyboard: [[{ text: '💳 Оплатить 29 €', url: payUrl('video', id) }]] } });
            if (r && r.ok) { sent++; await env.BOT_KV.put('waitsent:video:' + id, new Date().toISOString()); await env.BOT_KV.delete(k.name); } else fail++;
          }
        }
        await tg(env, 'sendMessage', { chat_id: chat, text: text === '/waitlist' ? `Ждут видеогайд: ${who.length}\n${who.join('\n')}` : `Разослано: ${sent}, не дошло: ${fail}\n${who.join('\n')}` });
      } else if (text === '/views' && m.from && (m.from.username === env.ADMIN_USERNAME || OWN.includes((m.from.username || '').toLowerCase()))) {
        // 11.12.2026: кто за 7 дней смотрел платные гайды и не купил
        const list = await env.BOT_KV.list({ prefix: 'u:' }); const rows = []; let bought = 0;
        for (const k of list.keys) { const u = await env.BOT_KV.get(k.name, 'json'); if (!u || !u.vw || Date.now() - u.vw.at > 7 * 864e5) continue;
          if ((u.bought || []).includes(u.vw.k)) { bought++; continue; }
          rows.push(`${new Date(u.vw.at).toISOString().slice(5, 10)} ${u.name || u.id}${u.username ? ' @' + u.username : ''} — ${PAID[u.vw.k] ? PAID[u.vw.k].title : u.vw.k}${u.vwdone ? ' (напоминание ушло)' : ''}`); }
        await tg(env, 'sendMessage', { chat_id: chat, text: `Смотрели платные гайды за 7 дней и не купили: ${rows.length}\nКупили из смотревших: ${bought}\n\n${rows.sort().reverse().join('\n') || '—'}` });
      } else if (text === '/sales' && m.from && (m.from.username === env.ADMIN_USERNAME || OWN.includes((m.from.username || '').toLowerCase()))) {
        const sl = await env.BOT_KV.list({ prefix: 'sale:' }); const rows = [];
        for (const k of sl.keys) { const x = await env.BOT_KV.get(k.name, 'json'); if (x) rows.push(`${x.at.slice(0, 10)} ${PAID[x.key] ? PAID[x.key].title : x.key} ${x.sum} ${x.name || ''} ${x.email || ''}${x.sent ? '' : PAID[x.key] && PAID[x.key].web ? ' (на сайте)' : ' (вручную)'}${otkuda(x.ref) ? '\n   откуда: ' + otkuda(x.ref) : ''}`); }
        const files = []; for (const k of FILE_KEYS) files.push(`${k}: ${(await env.BOT_KV.get('pf:' + k)) ? 'файл есть' : 'ФАЙЛА НЕТ'}`);
        await tg(env, 'sendMessage', { chat_id: chat, text: `Продаж: ${rows.length}\n${rows.sort().join('\n')}\n\nФайлы: ${files.join(', ')}` });
      } else if (text === '/posty' && m.from && (m.from.username === env.ADMIN_USERNAME || OWN.includes((m.from.username || '').toLowerCase()))) {
        // 18.12.2026: какие посты Facebook дали клики по рекламе — метки fbp<ММДД><буква>
        const rows = []; let cur;
        do { const l = await env.BOT_KV.list({ prefix: 'go:', cursor: cur }); for (const k of l.keys) { const x = k.name.match(/^go:([^:]+):(fbp\d{4}[a-z]\d*)$/); if (x) rows.push([x[2], x[1], k.name]); } cur = l.list_complete ? null : l.cursor; } while (cur);
        rows.sort((a, b) => a[0] < b[0] ? 1 : -1); const out = [];
        for (const [tag, key, name] of rows.slice(0, 40)) out.push(`${tag.slice(5, 7)}.${tag.slice(3, 5)} ${({ n: 'новость', s: 'вечерний пост', l: 'ночной пост' })[tag[7]] || ''} (${tag}) → ${key}: ${await env.BOT_KV.get(name) || 0}`);
        await tg(env, 'sendMessage', { chat_id: chat, text: 'Клики по рекламе под постами Facebook\n\n' + (out.join('\n') || 'Пока пусто, метки работают с 18.12.2026') });
      } else if (text === '/storis' && m.from && (m.from.username === env.ADMIN_USERNAME || OWN.includes((m.from.username || '').toLowerCase()))) {
        // 23.12.2026: переходы из сторис (ig-sNN, ig-stories) и каналов «Третий раз с нуля», Instagram и Facebook отдельно
        // 26.12.2026 (да Евгения): две первые сторис стоят с общей меткой ig-stories, различаем их по ключу ссылки. Сами метки и счётчики не трогаем
        const STARYE = { trainline: 's01', ipoteka: 's02' }, summa = new Map();
        const rows = []; let cur;
        do { const l = await env.BOT_KV.list({ prefix: 'go:', cursor: cur }); for (const k of l.keys) { const x = k.name.match(/^go:([^:]+):(ig|fb)-?(s\d+|stories|kanal)$/); if (x) rows.push([x[3] === 'stories' && Object.hasOwn(STARYE, x[1]) ? STARYE[x[1]] : x[3], x[2], x[1], k.name]); } cur = l.list_complete ? null : l.cursor; } while (cur);
        rows.sort((a, b) => a[0].localeCompare(b[0], 'en', { numeric: true }) || a[2].localeCompare(b[2]) || b[1].localeCompare(a[1])); const out = [];
        for (const [tag, net, key, name] of rows) { const n = `${({ stories: 'сторис 23.12', kanal: 'канал' })[tag] || 'сторис ' + tag.slice(1)}, ${net === 'ig' ? 'Instagram' : 'Facebook'} → ${key}`; summa.set(n, (summa.get(n) || 0) + Number(await env.BOT_KV.get(name) || 0)); }
        for (const [n, v] of [...summa].slice(-40)) out.push(`${n}: ${v}`);
        await tg(env, 'sendMessage', { chat_id: chat, text: 'Переходы из сторис и каналов\n\n' + (out.join('\n') || 'Пока пусто, считаем с 23.12.2026') });
      } else if (text === '/video' && m.from && (m.from.username === env.ADMIN_USERNAME || OWN.includes((m.from.username || '').toLowerCase()))) {
        // 21.12.2026: переходы на лонги YouTube из Telegram-каналов — ссылки /go/yt-<ID>?src=nov|ek|kripto
        const rows = []; let cur;
        do { const l = await env.BOT_KV.list({ prefix: 'go:yt-', cursor: cur }); for (const k of l.keys) { const x = k.name.match(/^go:yt-([A-Za-z0-9_-]{11}):([a-z0-9]+)$/); if (x) rows.push([x[1], x[2], k.name]); } cur = l.list_complete ? null : l.cursor; } while (cur);
        const out = [];
        for (const [id, src, name] of rows.slice(-40)) out.push(`youtu.be/${id} — ${({ nov: 'канал новостей', ek: 'канал экономики', kripto: 'крипто-канал', main: 'главная страница сайта', st: 'статья на сайте' })[src] || src}: ${await env.BOT_KV.get(name) || 0}`);
        await tg(env, 'sendMessage', { chat_id: chat, disable_web_page_preview: true, text: 'Переходы на лонги YouTube из каналов и с сайта\n\n' + (out.join('\n') || 'Пока пусто, считаем с 21.12.2026') });
      } else if (text === '/otel' && svoy(env, m.from)) {
        await tg(env, 'sendMessage', { chat_id: chat, text: env.STAT_DB ? await otelOtchet(env.STAT_DB).catch(e => 'База не ответила: ' + e.message) : 'База D1 не подключена' });
      } else if (text === '/gaidy' && svoy(env, m.from)) {
        await tg(env, 'sendMessage', { chat_id: chat, text: await gaidyOtchet(env, PAID) });
      } else if (text === '/mif' && svoy(env, m.from)) {
        await tg(env, 'sendMessage', { chat_id: chat, text: await mifOtchet(env) });
      } else if (text === '/karmen' && svoy(env, m.from)) { // ссылка только Евгению: по ней тратятся деньги на голос
        await tg(env, 'sendMessage', { chat_id: chat, disable_web_page_preview: true, text: `Проба «Позвони Кармен». Откройте в Chrome, внутри Telegram микрофон может не включиться. Ссылку никому не пересылайте, по ней тратятся ваши деньги\n\n${SITE}/karmen-proba/#k=${await kodKarmen(env)}` });
      } else if (text === '/push' && svoy(env, m.from)) {
        await pushMenu({ tg, env, chat });
      } else if (text === '/kliki' && m.from && (m.from.username === env.ADMIN_USERNAME || OWN.includes((m.from.username || '').toLowerCase()))) {
        // 26.12.2026: клики по ссылкам по дням, живые и подозрительные отдельно
        await tg(env, 'sendMessage', { chat_id: chat, text: env.STAT_DB ? await otchet(env.STAT_DB).catch(e => 'База не ответила: ' + e.message) : 'База D1 не подключена' });
      } else if (text === '/sait' && m.from && m.from.username === env.ADMIN_USERNAME) {
        // 21.12.2026: заходы на сайт по соцсетям (/p/vis), 7 и 30 дней
        const NM = { fb: 'Facebook', fbg: 'Группы Facebook', ig: 'Instagram', tt: 'TikTok', yt: 'YouTube', th: 'Threads', tg: 'Telegram', wa: 'WhatsApp', bot: 'Бот', x: 'X', bs: 'Bluesky', li: 'LinkedIn', pin: 'Pinterest', dm: 'Личка (ваши ссылки)', gm: 'Google-карточка', kat: 'Каталоги (Cylex, Hotfrog)', pdf: 'Наши PDF', mail: 'Письма', etsy: 'Etsy', app: 'Значок на телефоне', push: 'Уведомления на телефон', google: 'Google', bing: 'Другие поисковики', ai: 'Нейросети', other: 'Другие сайты', direct: 'Прямые и закладки' };
        const d7 = new Date(Date.now() - 7 * 864e5).toISOString().slice(0, 10), d30 = new Date(Date.now() - 30 * 864e5).toISOString().slice(0, 10);
        const w = {}, mo = {}, gr = {}, ot = {}, kp = {}, nm = {}; let cur;
        do { const l = await env.BOT_KV.list({ prefix: 'vis:', cursor: cur }); for (const k of l.keys) { const [, nt, d] = k.name.split(':'); if (d < d30) continue; const v = Number(await env.BOT_KV.get(k.name) || 0); if (/^(fb|yt|th)\/k$/.test(nt)) { const o = nt.slice(0, -2); ot[o] = (ot[o] || 0) + v; continue; } if (nt.startsWith('other/')) { nm[nt.slice(6)] = (nm[nt.slice(6)] || 0) + v; continue; } if (nt.includes('/')) { const g = nt.split('/')[1]; gr[g] = (gr[g] || 0) + v; continue; } mo[nt] = (mo[nt] || 0) + v; if (d >= d7) w[nt] = (w[nt] || 0) + v; } cur = l.list_complete ? null : l.cursor; } while (cur);
        // 30.12.2026: ссылки в наших ответах под комментариями (метки fbk, ytk, thk): заходы на сайт и нажатия /go/ прямо к партнёру
        for (const k of (await env.BOT_KV.list({ prefix: 'go:' })).keys) { const x = /^go:[^:]+:(fb|yt|th)k$/.exec(k.name); if (x) kp[x[1]] = (kp[x[1]] || 0) + Number(await env.BOT_KV.get(k.name) || 0); }
        const rows = Object.keys(mo).sort((x, y) => (mo[y] || 0) - (mo[x] || 0)).map(k => `${NM[k] || k}: ${w[k] || 0} за 7 дн., ${mo[k]} за 30 дн.`);
        const sw = Object.values(w).reduce((s, v) => s + v, 0), sm = Object.values(mo).reduce((s, v) => s + v, 0);
        await tg(env, 'sendMessage', { chat_id: chat, text: `Заходы на сайт по соцсетям (считаем с 21.12.2026)\nВсего: ${sw} за 7 дн., ${sm} за 30 дн.\n\n` + (rows.join('\n') || 'Пока пусто') + '\n\nИз них из наших ответов под комментариями (с 30.12.2026):\n' + ['fb', 'yt', 'th'].map(o => `${NM[o]}: на сайт ${ot[o] || 0} за 30 дн., сразу к партнёру ${kp[o] || 0} за всё время`).join('\n') + (Object.keys(nm).length ? '\n\nНезнакомые метки в «Другие сайты»: ' + Object.keys(nm).sort((x, y) => nm[y] - nm[x]).slice(0, 15).map(x => `${x} ${nm[x]}`).join(', ') : '') + (Object.keys(gr).length ? '\n\nИз каких групп Facebook, за 30 дн. (с 29.12.2026):\n' + Object.keys(gr).sort((x, y) => gr[y] - gr[x]).slice(0, 25).map(g => `${gruppaImya(g)}: ${gr[g]}`).join('\n') : '') });
      } else if (text === '/stat' && m.from && m.from.username === env.ADMIN_USERNAME) {
        const list = await env.BOT_KV.list({ prefix: 'u:' });
        const cnt = {}, srcs = {}, segs = {}; let blocked = 0, stopped = 0;
        for (const k of list.keys) { const u = await env.BOT_KV.get(k.name, 'json'); (u.guides.length ? u.guides : ['меню']).forEach(g => cnt[g] = (cnt[g] || 0) + 1); const sr = u.src || 'без метки'; srcs[sr] = (srcs[sr] || 0) + 1; const sg = u.seg || 'не ответил'; segs[sg] = (segs[sg] || 0) + 1; if (u.stop) stopped++; if (['c1done', 'c3done', 'd7done'].some(f => /blocked|deactivated|not found/i.test(String(u[f] || '')))) blocked++; }
        const dl = {};
        for (const k of Object.keys(GUIDES)) dl[k] = (await env.BOT_KV.get('dl:' + k)) || 0;
        // 03.12.2026: нажатия на главной за 7 дней (/p/clk): chek — чек-лист, chekm — мобильная кнопка чек-листа, razbor — WhatsApp разбора, razbortg — Telegram разбора
        const ck = {}, since = new Date(Date.now() - 7 * 864e5).toISOString().slice(0, 10), cl = await env.BOT_KV.list({ prefix: 'clk:' });
        for (const k of cl.keys) { const [, bt, d] = k.name.split(':'); if (d >= since && !/^(gv|gb|gl-ge?)-/.test(bt)) ck[bt] = (ck[bt] || 0) + Number(await env.BOT_KV.get(k.name) || 0); }
        await tg(env, 'sendMessage', { chat_id: chat, text: `Людей в боте: ${list.keys.length}\nПо шпаргалкам: ${JSON.stringify(cnt)}\nОткуда пришли: ${JSON.stringify(srcs)}\nКто они: ${JSON.stringify(segs)}\nУдалили бот (видно, когда бот пытался написать): ${blocked}\nОтписались от подборок: ${stopped}\nСкачали с сайта без бота: ${JSON.stringify(dl)}\nНажатия на главной за 7 дней: ${JSON.stringify(ck)}` });
      } else {
        // Любое сообщение человека — Евгению, чтобы ответил сам
        const admin = env.BOT_KV && await env.BOT_KV.get('admin');
        // 16.12.2026: подборка отелей ждёт свой город или свои даты
        if (m.from && text && await srokiText({ tg, env, chat, from: m.from, admin, who: [m.from.first_name, m.from.last_name].filter(Boolean).join(' ') + (m.from.username ? ' @' + m.from.username : '') }, text)) return new Response('ok');
        if (m.from && text && await hotelText({ tg, env, chat, from: m.from }, text)) return new Response('ok');
        if (admin && String(chat) !== admin) await tg(env, 'forwardMessage', { chat_id: admin, from_chat_id: chat, message_id: m.message_id });
        await remember(env, m.from, '');
        if (String(chat) !== admin) await tg(env, 'sendMessage', { chat_id: chat, text: 'Получил, отвечу лично. А пока шпаргалки — по кнопкам', reply_markup: { inline_keyboard: shortMenu(chat, env) } });
      }
    } else if (up.callback_query) {
      const q = up.callback_query, data = q.data || '', qc = q.message.chat.id;
      env = await langEnv(env, q.from, qc, /^g:\w+ua$|:ua$/.test(data) ? 'ua' : '');
      await tg(env, 'answerCallbackQuery', { callback_query_id: q.id });
      const admin = env.BOT_KV && await env.BOT_KV.get('admin');
      const who = [q.from.first_name, q.from.last_name].filter(Boolean).join(' ') + (q.from.username ? ' @' + q.from.username : '');
      if (data.startsWith('lang:')) {
        // 22.12.2026: кнопка языка в меню
        const u = await remember(env, q.from, '');
        if (u && env.BOT_KV) { if (data === 'lang:ua') u.ua = 1; else delete u.ua; await env.BOT_KV.put('u:' + u.id, JSON.stringify(u)); }
        if (data === 'lang:ua') env.UA = String(qc); else env.UA = '';
        await sendMenu(env, qc);
      } else if (data.startsWith('rg:')) {
        await regOtvet(env, q, data);
      } else if (data.startsWith('vs:')) {
        // 16.12.2026: ответ на вопрос о статусе после шпаргалки «Защита → ВНЖ»
        const [, vk, vl] = data.split(':'), a = vnzhStatusA(vk, vl === 'ua' || !!env.UA);
        await remember(env, q.from, '');
        if (a) await tg(env, 'sendMessage', Object.assign({ chat_id: qc }, a));
        if (admin && String(qc) !== admin) await tg(env, 'sendMessage', { chat_id: admin, text: `🛂 Статус после шпаргалки ВНЖ: ${({ z: 'временная защита', v: 'другой ВНЖ', n: 'ещё не в Испании' })[vk] || vk} — ${who}` });
      } else if (data.startsWith('seg:')) {
        // 03.12.2026: ответ на «Вы сейчас…»
        const seg = data.slice(4), u = await remember(env, q.from, '');
        if (u && SEGS[seg] && env.BOT_KV) { u.seg = seg; await env.BOT_KV.put('u:' + u.id, JSON.stringify(u)); }
        const a = segAnswer(seg, env.UA ? GUIDES_UA : GUIDES); if (a) await tg(env, 'sendMessage', Object.assign({ chat_id: qc }, a));
      } else if (data.startsWith('buy:')) {
        // 04.12.2026: платный гайд — описание и личная кнопка оплаты. Уже купил — присылаем ещё раз
        const k = PAID[data.slice(4)] ? data.slice(4) : 'arenda';
        const u = await remember(env, q.from, '');
        if (u && (u.bought || []).includes(k) && await sendPaid(env, qc, k)) { /* уже покупал — файл ушёл повторно */ }
        else {
          await tg(env, 'sendMessage', Object.assign({ chat_id: qc }, offerMsg(k, q.from.id)));
          await paidView(env, u, q.from, k, 'menu');
        }
      } else if (data.startsWith('prev:')) {
        // 11.12.2026: бесплатный отрывок гайда — 3 страницы PDF и кнопка оплаты
        const pk = data.slice(5), p = PAID[pk];
        if (p && PREVIEW[pk]) {
          await tg(env, 'sendDocument', { chat_id: qc, document: previewUrl(pk, env.UA), caption: `Три страницы из гайда${env.UA && PREVIEW_UA[pk] ? ' на украинском' : ''}, чтобы вы посмотрели, как он устроен и как написан. Полная версия придёт сюда сразу после оплаты`,
            reply_markup: { inline_keyboard: [[{ text: `💳 Оплатить ${curPrice(p)}`, url: payUrl(pk, q.from.id) }]] } });
          if (admin && String(qc) !== admin) await tg(env, 'sendMessage', { chat_id: admin, text: `📄 Взял отрывок: ${p.title} — ${who}` });
        }
      } else if (data.startsWith('rev:')) {
        // 11.12.2026: ответ на «Пригодился гайд?» — человеку пара слов, Евгению уведомление
        const [, rk, yn] = data.split(':');
        await tg(env, 'sendMessage', { chat_id: qc, text: yn === 'y'
          ? 'Рад, что пригодился. Если напишете сюда пару слов, что было полезнее всего, поставлю ваш отзыв в описание гайда, без фамилии'
          : 'Напишите сюда, что было непонятно или чего не хватило. Я поправлю гайд и пришлю вам новую версию' });
        if (admin && String(qc) !== admin) await tg(env, 'sendMessage', { chat_id: admin, text: `${yn === 'y' ? '⭐ Пригодился' : '🤔 Есть замечания'}: ${PAID[rk] ? PAID[rk].title : rk} — ${who}` });
      } else if (data.startsWith('wait:')) {
        // 04.12.2026: лист ожидания видеогайда
        const k = PAID[data.slice(5)] ? data.slice(5) : 'video';
        await remember(env, q.from, '');
        if (env.BOT_KV) await env.BOT_KV.put(`wait:${k}:${q.from.id}`, new Date().toISOString());
        await tg(env, 'sendMessage', { chat_id: qc, text: 'Записал. Как только видеогайд выйдет, пришлю сюда первым' });
        if (admin && String(qc) !== admin) await tg(env, 'sendMessage', { chat_id: admin, text: `🔔 Ждёт видеогайд: ${who}` });
      } else if (data.startsWith('sr:') && env.BOT_KV) {
        await remember(env, q.from, '');
        await srokiStep({ tg, env, chat: qc, from: q.from }, env.UA ? data.replace(/^(sr:[a-z]*).*$/, '$1:ua') : data);
      } else if (data === 'hotel' || data === 'hh' || data.startsWith('hh:')) {
        if (data === 'hotel' || data === 'hh') await hotelAsk(env, qc, q.from, 'menu');
        else if (data.endsWith(':x') && env.BOT_KV) { await env.BOT_KV.delete('ss:' + q.from.id); await hotelStep({ tg, env, chat: qc, from: q.from, admin, who }, data); }
        else await hotelStep({ tg, env, chat: qc, from: q.from, admin, who }, data);
      } else if (data === 'mf' || data.startsWith('mf:')) {
        await mifStep({ tg, env, chat: qc, svoy: svoy(env, q.from) }, data);   // remember не зовём: он пишет в KV, а там всего 1000 записей в сутки
      } else if (data.startsWith('pu:')) {
        if (svoy(env, q.from)) await pushStep({ tg, env, chat: qc }, data);
      } else if (data === 'menu') {
        await sendMenu(env, qc);
      } else if (data === 'allfree') {
        await tg(env, 'sendMessage', { chat_id: qc, text: 'Все бесплатные шпаргалки. Выберите, какую прислать', reply_markup: { inline_keyboard: freeRows(env).concat([[{ text: '⬅️ Назад', callback_data: 'menu' }]]) } });
      } else if (data === 'allpaid') {
        await tg(env, 'sendMessage', { chat_id: qc, text: 'Платные гайды и таблицы. PDF или ссылка приходят сюда сразу после оплаты', reply_markup: { inline_keyboard: PAID_ROWS().concat([[{ text: '⬅️ Назад', callback_data: 'menu' }]]) } });
      } else if (data === 'razbor') {
        await remember(env, q.from, '');
        await tg(env, 'sendMessage', { chat_id: qc, text: RAZBOR_TEXT });
        if (admin) await tg(env, 'sendMessage', { chat_id: admin, text: `📝 Интересуется разбором договора: ${who}` });
      } else if (data === 'human') {
        await remember(env, q.from, '');
        await tg(env, 'sendMessage', { chat_id: qc, text: HUMAN_TEXT });
        if (admin) await tg(env, 'sendMessage', Object.assign({ chat_id: admin, text: `🙋 Просит живого человека: ${who}` }, q.from.username ? { reply_markup: { inline_keyboard: [[{ text: 'Написать', url: 'https://t.me/' + q.from.username }]] } } : {}));
      } else if (data === 'stop') {
        const u = await remember(env, q.from, '');
        if (u && env.BOT_KV) { u.stop = true; await env.BOT_KV.put('u:' + u.id, JSON.stringify(u)); }
        await tg(env, 'sendMessage', { chat_id: qc, text: 'Хорошо, новости недели больше не пришлю. Шпаргалки — по-прежнему по кнопкам', reply_markup: { inline_keyboard: shortMenu(qc, env) } });
      } else {
        let key = data.replace('g:', ''); if (env.UA && GUIDES[key + 'ua']) key += 'ua';
        const u = await remember(env, q.from, key);
        await sendGuide(env, qc, key, u);
      }
    }
  } catch (e) { /* не роняем вебхук, Telegram иначе будет повторять */ }
  return new Response('ok');
}
