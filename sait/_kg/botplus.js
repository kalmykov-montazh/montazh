// Бот @kalmykov_spain_bot — доработка 03.12.2026 (Евгений: «делаем всё»).
// 1) вопрос «Вы сейчас…» после первой шпаргалки → свой набор шпаргалок и партнёров
// 2) цепочка: через 1 день следующая шпаргалка, через 3 дня предложение по теме (шлёт /tg/drip)
// 3) под шпаргалками — кнопки партнёров по теме
// 4) «Нужен живой человек» — уведомление Евгению с контактом
// 5) «Переслать другу» — своя ссылка ?start=<шпаргалка>_ref<id>, счётчик приглашённых
// 6) раз в неделю (вс) — 3 новости недели с сайта; пока Евгений не скажет /digest_on, приходит только ему превью
import { chistaya } from './zashchita.js';
const SITE = 'https://kalmykovgroup.com';
const BOT = 'kalmykov_spain_bot';

export const SEGS = {
  rent: { btn: '🔑 Снимаю жильё', guides: ['lovushki', 'otkazy', 'chek'] },
  buy:  { btn: '🏠 Покупаю жильё', guides: ['zadatok'] },
  move: { btn: '✈️ Только переезжаю', guides: ['ucheba', 'oshibki', 'vnzh', 'klimat'] },
  live: { btn: '🇪🇸 Уже живу в Испании', guides: ['oshibki', 'shtrafy', 'vnzh'] },
  trip: { btn: '🧳 Путешествую по Испании', guides: ['shtrafy'] },
  // 17.12.2026 (совещание): ещё два направления, которые приносят деньги — школы и машина
  learn: { btn: '🎓 Хочу учить испанский', guides: [] },
  car: { btn: '🚙 Везу или покупаю машину', guides: ['shtrafy'] },
};
chistaya(SEGS); // без служебных имён JavaScript

// Кнопки партнёров (ссылки через /go/ — со счётчиком переходов)
const P = {
  razbor:  { text: '📝 Разбор договора аренды — 80 €', callback_data: 'razbor' },
  yuristy: { text: '⚖️ Юрист: бесплатная консультация', url: SITE + '/yuristy/zayavka/?src=bot' },
  ipoteka: { text: '🏦 Ипотека: бесплатная оценка', url: SITE + '/ipoteka/?src=bot' },
  rastamozhka: { text: '🚙 Растаможка и авто: оставить заявку', url: SITE + '/rastamozhka/?src=bot' }, // 03.12.2026 Дмитрий Поплавский
  avtotur: { text: '🚗 Автотур за машиной в Нидерланды', url: SITE + '/avtotur/?src=bot' }, // 28.12.2026
  perevodchik: { text: '🗣 Переводчик и сопровождение', url: SITE + '/perevodchik/?src=bot' }, // 28.12.2026
  diplom:  { text: '🎓 Помощь с омологацией диплома', url: SITE + '/diplom/?src=bot' }, // 28.12.2026
  bbva:    { text: '💳 Счёт BBVA с бонусом до 450 €', url: SITE + '/go/bbva?src=bot' },
  avto:    { text: '🚗 Аренда авто по всему миру', url: SITE + '/go/avto?src=bot' },
  esim:    { text: '📶 Интернет в поездке (eSIM)', url: SITE + '/go/simbye?src=bot' },
  priehal: { text: '📗 Гайд «Приехал в Испанию»: защита, TIE, банк по шагам', url: SITE + '/go/priehal?src=bot' }, // 13.12.2026 под шпаргалкой ошибок вместо BBVA
  // 13.12.2026 (Евгений: под каждой шпаргалкой и гайдом — только реклама по теме): свои платные гайды и партнёры по теме
  videogaid:   { text: '🎬 Видеогайд «Договор без ловушек» — 29 €', url: SITE + '/go/videogaid?src=bot' },
  poiskgaid:   { text: '📊 Таблица поиска квартиры — 5 €', url: SITE + '/go/poiskgaid?src=bot' },
  arendagaid:  { text: '📘 Гайд «Аренда жилья в Испании» — 19 €', url: SITE + '/go/arendagaid?src=bot' },
  pokupkagaid: { text: '🏠 Гайд «Покупка жилья 2027» + калькулятор — 19 €', url: SITE + '/go/pokupkagaid?src=bot' },
  strahovka:   { text: '🛡 Страховка жилья и здоровья: заявка специалисту', url: SITE + '/strahovka/?src=bot' },
  zhile:       { text: '🔑 Снять, сдать, купить или продать квартиру', url: SITE + '/zhile/?src=bot' },
  upravlenie:  { text: '🏠 Сдаёте квартиру? Возьмём в управление', url: SITE + '/upravlenie/?src=bot' },
  espanole:    { text: '🇪🇸 Испанский в Валенсии — школа Españolé', url: SITE + '/shkoly/espanole/?src=bot' },
  aip:         { text: '🎓 Учебная виза: годовой курс испанского', url: SITE + '/shkoly/aip/?src=bot' },
  oteli:       { text: '🏨 Отели по реальным ценам — бронь у нас', url: SITE + '/go/oteli?src=bot' },   // 17.12.2026: ведёт на hotels.kalmykovgroup.com
  transfer:    { text: '🚕 Трансфер из аэропорта по фиксированной цене', url: SITE + '/go/transfer?src=bot' },
  realty:  { text: '🏘 Квартиры: аренда и продажа', url: 'https://t.me/kalmykov_realty' },
  // 17.12.2026: калькуляторы на сайте и свет
  calcrast: { text: '🧮 Посчитать растаможку машины', url: SITE + '/kalkulyator/rastamozhka/?src=bot' },
  iberdrola: { text: '💡 Свет дешевле: сравнить свой счёт', url: SITE + '/kalkulyator/svet/?src=bot' },
  shkoly:  { text: '🎓 Все языковые школы Валенсии', url: SITE + '/shkoly/?src=bot' },
};

// Какие партнёры под какой шпаргалкой
// 13.12.2026 (Евгений): только по теме шпаргалки. Было: BBVA под ВНЖ, юристы под штрафами, канал квартир под арендой
const BY_GUIDE = {
  chek: ['razbor', 'videogaid'], chekua: ['razbor', 'videogaid'], lovushki: ['videogaid', 'razbor'], otkazy: ['zhile', 'poiskgaid', 'razbor'],
  klimat: ['poiskgaid', 'priehal'], zadatok: ['ipoteka', 'pokupkagaid', 'yuristy'], vnzh: ['yuristy', 'priehal'],
  ucheba: ['aip', 'espanole'],
  oshibki: ['yuristy', 'priehal'], oshibkiua: ['yuristy', 'priehal'], shtrafy: ['rastamozhka', 'avto'],
};
chistaya(BY_GUIDE); // без служебных имён JavaScript
// 13.12.2026: после выдачи платного гайда — сообщение «Пригодится по теме» с партнёрами по теме гайда
export const BY_PAID = {
  arenda: ['razbor', 'zhile'], poisk: ['zhile', 'razbor'], video: ['razbor', 'strahovka'], pervye: ['yuristy', 'bbva', 'strahovka'],
  pokupka: ['ipoteka', 'zhile'], hozyain: ['upravlenie', 'zhile'], ispanskiy: ['espanole', 'aip'], dele: ['espanole', 'aip', 'yuristy'], valencia: ['oteli', 'transfer'], fallas: ['oteli', 'transfer'],
};
chistaya(BY_PAID); // без служебных имён JavaScript
// украинские подписи для кнопок под украинскими шпаргалками
const UA_TXT = { zhile: '🔑 Зняти, здати, купити або продати квартиру', yuristy: '⚖️ Юрист: безкоштовна консультація', priehal: '📗 Гайд «Приїхав до Іспанії»: захист, TIE, банк покроково', razbor: '📝 Розбір договору оренди — 80 €', videogaid: '🎬 Відеогайд «Договір без пасток» — 29 €' };
const BY_SEG = { rent: ['zhile', 'razbor', 'realty'], buy: ['zhile', 'ipoteka', 'yuristy'], move: ['yuristy', 'priehal', 'rastamozhka', 'diplom'], live: ['yuristy', 'perevodchik', 'iberdrola', 'bbva'], trip: ['oteli', 'avto', 'esim'],
  learn: ['espanole', 'aip', 'shkoly'], car: ['calcrast', 'rastamozhka', 'avtotur'] };   // 17.12.2026

export function partnerRows(keys) { return (keys || []).filter(k => P[k]).map(k => [P[k]]); }
export function guideRows(key, ua) { return partnerRows(BY_GUIDE[key]).map(r => ua && UA_TXT[(BY_GUIDE[key] || []).find(k => P[k] === r[0])] ? [Object.assign({}, r[0], { text: UA_TXT[(BY_GUIDE[key] || []).find(k => P[k] === r[0])] })] : r); }
export function paidRows(key) { return partnerRows(BY_PAID[key]); }

export function shareRow(uid, key) {
  const link = `https://t.me/${BOT}?start=${key || 'menu'}_ref${uid}`;
  const txt = 'Бесплатные шпаргалки по жизни в Испании: аренда, документы, штрафы. Мне пригодилось';
  return [{ text: '🤝 Переслать другу', url: 'https://t.me/share/url?url=' + encodeURIComponent(link) + '&text=' + encodeURIComponent(txt) }];
}
export const humanRow = () => [{ text: '🙋 Нужен живой человек', callback_data: 'human' }];

export function segQuestion() {
  return {
    text: 'Чтобы присылать только то, что вам пригодится, подскажите: вы сейчас…',
    reply_markup: { inline_keyboard: Object.entries(SEGS).map(([k, s]) => [{ text: s.btn, callback_data: 'seg:' + k }]) },
  };
}

const SEG_TEXT = {
  rent: 'Понял, вы снимаете. Вот что чаще всего нужно на этом шаге: шпаргалки по ловушкам и отказам, а перед подписью можно отдать мне договор на разбор',
  buy: 'Понял, вы покупаете. Перед задатком пригодится шпаргалка ниже, а с ипотекой и проверкой сделки помогут проверенные специалисты',
  move: 'Понял, вы переезжаете. Ниже шпаргалки по документам и выбору региона, а по ВНЖ юрист бесплатно разберёт вашу ситуацию',
  live: 'Понял, вы уже здесь. Ниже то, что пригодится в быту: штрафы, документы и банк с бонусом за открытие счёта',
  trip: 'Понял, вы путешествуете. Ниже шпаргалка по штрафам для водителей и сервисы для поездки',
  learn: 'Понял, вы хотите учить испанский. Ниже школы Валенсии, с которыми я работаю. У каждой своя форма, заявка уходит сразу в школу',
  car: 'Понял, у вас вопрос с машиной. Ниже калькулятор растаможки, а партнёр сделает таможню и испанские номера под ключ',
};
export function segAnswer(seg, GUIDES) {
  const s = SEGS[seg]; if (!s) return null;
  const rows = s.guides.filter(g => GUIDES[g]).map(g => [{ text: '👉 ' + (GUIDES[g].btn || GUIDES[g].title), callback_data: 'g:' + g }]);
  return { text: SEG_TEXT[seg], reply_markup: { inline_keyboard: rows.concat(partnerRows(BY_SEG[seg])) } };
}

export const RAZBOR_TEXT = 'Разбор договора аренды: читаю ваш договор по пунктам и пишу, где он расходится с законом и что попросить поменять. Письменный разбор — 80 €, разбор и сопровождение переписки — от 150 € (срок обговариваем заранее)\n\nПришлите договор сюда файлом или фото и напишите слово «договор», я отвечу лично';
// 16.12.2026 (Евгений, идея Мус): после шпаргалки «Защита → ВНЖ» — вопрос о статусе и переход к форме юристов
const VS_FORM = s => SITE + '/yuristy/zayavka/?src=bot' + s;
export function vnzhStatusQ(ua) {
  return ua ? { text: 'Підкажіть, який у вас зараз статус? Підкажу, що знадобиться саме вам', reply_markup: { inline_keyboard: [
    [{ text: '🛂 Тимчасовий захист', callback_data: 'vs:z:ua' }], [{ text: '📄 Вже є інший ВНЖ', callback_data: 'vs:v:ua' }], [{ text: '✈️ Ще не в Іспанії', callback_data: 'vs:n:ua' }]] } }
  : { text: 'Подскажите, какой у вас сейчас статус? Подскажу, что пригодится именно вам', reply_markup: { inline_keyboard: [
    [{ text: '🛂 Временная защита', callback_data: 'vs:z' }], [{ text: '📄 Уже есть другой ВНЖ', callback_data: 'vs:v' }], [{ text: '✈️ Ещё не в Испании', callback_data: 'vs:n' }]] } };
}
export function vnzhStatusA(k, ua) {
  const T = ua ? {
    z: 'Якщо ви на тимчасовому захисті, юристи безкоштовно розберуть вашу ситуацію і скажуть, на який ВНЖ можна перейти та які документи зібрати заздалегідь. Залиште заявку, і юрист сам зв’яжеться з вами',
    v: 'Якщо у вас вже є ВНЖ, юристи допоможуть з продовженням або зміною на інший вид. Залиште заявку, і юрист сам зв’яжеться з вами',
    n: 'Якщо ви ще не в Іспанії, юрист безкоштовно підкаже, на якій підставі краще переїжджати. Залиште заявку, і він сам зв’яжеться з вами',
    b: '⚖️ Залишити заявку юристу' } : {
    z: 'Если вы на временной защите, юристы бесплатно разберут вашу ситуацию и скажут, на какой ВНЖ можно перейти и какие документы собрать заранее. Оставьте заявку, и юрист сам свяжется с вами',
    v: 'Если у вас уже есть ВНЖ, юристы помогут с продлением или сменой на другой вид. Оставьте заявку, и юрист сам свяжется с вами',
    n: 'Если вы ещё не в Испании, юрист бесплатно подскажет, по какому основанию лучше переезжать. Оставьте заявку, и он сам свяжется с вами',
    b: '⚖️ Оставить заявку юристу' };
  if (!T[k]) return null;
  const s5 = k === 'z' ? [[{ text: ua ? '📅 Порахувати, коли у мене 5 років' : '📅 Посчитать, когда у меня 5 лет', callback_data: 'sr:z' + (ua ? ':ua' : '') }]] : []; // 18.12.2026: «Мои сроки»
  return { text: T[k], reply_markup: { inline_keyboard: [[{ text: T.b, url: VS_FORM('vs' + k) + (ua ? '&lang=ua' : '') }]].concat(s5) } };
}
export const HUMAN_TEXT = 'Напишите сюда одним сообщением, что нужно. Я получу и отвечу лично';

// ——— цепочка для /tg/drip ———
export function chainStep1(u, GUIDES, NEXT) {
  // через 1 день: следующая шпаргалка по теме, которую человек ещё не брал
  // 22.12.2026: украинские ключи (chekua) считаем той же шпаргалкой, что и русские, а в украинском режиме даём украинскую версию
  const got = (u.guides || []).map(k => k.replace(/ua$/, ''));
  const pool = (SEGS[u.seg] ? SEGS[u.seg].guides : []).concat(NEXT[got[0]] || [], ['oshibki', 'lovushki', 'shtrafy', 'vnzh']);
  let g = pool.find(k => GUIDES[k] && !GUIDES[k].hidden && !got.includes(k));
  if (g && u.ua && GUIDES[g + 'ua']) g += 'ua';
  if (!g) return null;
  return {
    text: `Добрый день! Вчера вы брали у меня шпаргалку. Вот ещё одна, которая обычно нужна следом: «${GUIDES[g].btn || GUIDES[g].title}»\n\nА цены, зарплаты и деньги в Испании — в канале https://t.me/+mycffc-5M0Q4MTlk`, link_preview_options: { is_disabled: true },
    reply_markup: { inline_keyboard: [[{ text: '👉 Прислать', callback_data: 'g:' + g }]].concat([humanRow()]) },
  };
}
const OFFER = {
  buy: 'Покупка — самый дорогой шаг. Два бесплатных шага до задатка: оценка по ипотеке у брокера, с которым работаю, и консультация юриста по сделке',
  move: 'С документами на переезд лучше сразу к юристу. Первая консультация бесплатная: разберут вашу ситуацию и скажут, что делать и сколько стоит',
  live: 'Пара вещей, которые экономят деньги: счёт в BBVA с бонусом до 450 € по моему коду и бесплатная консультация юриста по налогам и аутономо',
  trip: 'Если едете на машине, сервис ниже сравнивает все прокатные компании сразу и показывает, где берут дебетовую карту. А eSIM избавит от роуминга',
  learn: 'Если ещё выбираете школу испанского, ниже школы Валенсии. Оставьте заявку прямо в школу, вам ответят по цене и расписанию',
  car: 'Если машина ещё в Украине или уже здесь на чужих номерах, посчитайте растаможку в калькуляторе, а точную цену скажет партнёр',
};
export function chainStep3(u) {
  const seg = SEGS[u.seg] ? u.seg : ((u.guides || []).some(g => ['chek', 'lovushki', 'otkazy'].includes(g.replace(/ua$/, ''))) ? 'rent' : 'move');
  if (seg === 'rent') return { text: SROKI_MSG.text, reply_markup: { inline_keyboard: SROKI_MSG.rows.map(r => r.slice()) } }; // 20.12.2026: вместо разбора договора
  return { text: 'Добрый день! ' + OFFER[seg], reply_markup: { inline_keyboard: partnerRows(BY_SEG[seg]).concat([humanRow()]) } };
}

// 20.12.2026 (Евгений 14:06 «да»): разбор договора в рассылках не продаём, он остаётся кнопкой под шпаргалками про аренду.
// Рассылка 3-го воскресенья — одна польза на месяц, одинаковая для всех. Нет текста на месяц — рассылка не уходит.
// Новый месяц: добавить строку 'ГГГГ-ММ' после «да» Евгения на текст
const SROKI_MSG = {
  text: 'Добрый день! В Испании у карты ВНЖ, страховки и техосмотра свой срок, и про него легко забыть, пока не придёт время срочно всё переделывать\n\nВы можете один раз записать свои даты в этом боте, и я заранее напомню вам, что пора продлевать. Это бесплатно, а удалить даты можно в любой момент',
  rows: [[{ text: '📅 Записать мои сроки', callback_data: 'sr:' }]], sroki: true,
};
const MONTHLY = {
  '2026-12': SROKI_MSG,
  '2027-01': {
    text: 'Добрый день! В марте в Валенсии пройдёт Фальяс, самые насыщенные дни с 15 по 19 марта. Если вы собираетесь приехать на праздник, отель спокойнее выбрать уже сейчас, пока есть из чего выбирать\n\nНажмите кнопку ниже, и бот подберёт 3 отеля на ваши даты с реальными ценами. Забронировать можно сразу на моём сайте',
    rows: [[{ text: '🏨 Подобрать отель на Фальяс', url: 'https://t.me/' + BOT + '?start=hotel-fallas_drip' }]],
  },
};
export function digestOffer(month) {
  const m = MONTHLY[month];
  return m ? { sroki: !!m.sroki, msg: { text: m.text, reply_markup: { inline_keyboard: m.rows.map(r => r.slice()) } } } : null;
}

// ——— дайджест раз в неделю ———
export async function digestText(ua) {
  const r = await fetch(SITE + '/novosti/_data.json', { cf: { cacheTtl: 600 } });
  if (!r.ok) return null;
  const d = await r.json();
  const week = Date.now() - 7 * 864e5;
  const items = Object.values(d).filter(x => x && x.slug && (!ua || (x.ua_site && x.ua_site.title)) && Date.parse(x.published) > week)
    .sort((a, b) => Date.parse(b.published) - Date.parse(a.published)).slice(0, 3);
  if (!items.length) return null;
  const lines = items.map((x, i) => ua ? `${i + 1}. ${x.ua_site.title}\n${SITE}/novosti/ua/${x.slug}?src=bot` : `${i + 1}. ${x.title}\n${SITE}/novosti/${x.slug}?src=bot`);
  return 'Главное за неделю в Испании\n\n' + lines.join('\n\n') + '\n\nВсе новости каждый день — в канале https://t.me/+DF-daga43CM5MzVk';
}
export const digestKeyboard = () => ({ inline_keyboard: [partnerRows(['bbva'])[0], [{ text: '🔕 Не присылать новости недели', callback_data: 'stop' }]] });
export function weekId() { const d = new Date(); return d.getUTCFullYear() + '-' + Math.floor((Date.parse(d.toISOString().slice(0, 10)) / 864e5 + 3) / 7); }
