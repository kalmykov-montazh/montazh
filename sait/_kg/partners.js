// Партнёры сайта: кнопки WhatsApp / Telegram → заявка с номером → строка в Google-таблицу партнёра (через Google-форму).
// Решение Евгения 22.11.2026 (план 15.11 и 20.11): человек сам попадает к специалисту одним нажатием, заявка записана за Kalmykov Group.
// Добавить партнёра = новая запись здесь + страница sait/<ключ>/index.html + Google-форма (поля Номер, Канал, Тема, Клиент, Откуда), связанная с таблицей партнёра.
// + ОБЯЗАТЕЛЬНО (решение Евгения 26.11.2026): строка в рекламный круг новостного Telegram-канала — ROTA и SVC в sait/functions/tg/news-sync.js
//   и короткая ссылка в sait/functions/go/[key].js, чтобы реклама партнёра выходила хотя бы раз в пару недель
// ПРАВИЛО (Евгений, 26.11.2026 22:49): клиент НЕ должен видеть связку с Евгением / Kalmykov Group — ни в тексте WhatsApp,
// ни в ответе бота, ни на странице («от Kalmykov Group», «заявка от Калмыкова», «партнёрская ссылка с пометкой»).
// Человек просто попадает к специалисту. Номер заявки, источник и «от Kalmykov Group» — только в карточке партнёру/админу и в таблице.
// Новый партнёр: wat без упоминания Kalmykov Group, ответ бота — общий PL в tg/webhook.js, окошко имя/телефон — waform.js (подключается само)
import { propusk, chistaya } from './zashchita.js';
export const PARTNERS = {
  strahovka: {
    prefix: 'СТР', who: 'Анна', topic: 'страхование',
    wa: '34695321898',                       // WhatsApp Анны (Ocaso)
    tg: 'https://t.me/+34695321898',         // Telegram Анны по номеру
    form: '1FAIpQLSeVLPgIln1kyJpIERR7NH7TIsKF0LGod8rjH-5-l6WhN6WjlQ', // таблица «Заявки — Страхование (Анна)»
    e: { num: '1324185143', ch: '1482698654', topic: '1744528285', client: '1273831132', src: '1373185980' },
    wat: {
      ru: 'Здравствуйте, Анна! Интересует страховка. Заявка {num}',
      ua: 'Добрий день, Анно! Цікавить страховка. Заявка {num}',
      en: 'Hello Anna! I am interested in insurance. Request {num}',
      es: '¡Hola, Anna! Me interesa un seguro. Solicitud {num}',
    },
  },
  yuristy: {
    prefix: 'ЮР', who: 'Алина', topic: 'юристы',
    start: 12,                               // ЮР-1…ЮР-11 переданы вручную до сайта (08.10–25.11), ЮР-12 — ручная передача 26.11; с сайта и бота — с ЮР-13
    wa: '34655749954',                       // рабочий WhatsApp Алины (ProSpain Consulting), дала 25.11.2026
    tg: 'https://t.me/+34655749954',         // Telegram по тому же номеру
    form: '1FAIpQLSdPyyyeAt_BfMmI7UjuDVwjWU4QUPRLzaP11EwRUl3ESOtZfw', // таблица «Заявки — Юристы (Алина, ProSpain)»
    e: { num: '1324185143', ch: '1482698654', topic: '1744528285', client: '1273831132', src: '1373185980' },
    wat: {
      ru: 'Здравствуйте, Алина! Хочу бесплатную консультацию юриста. Заявка {num}',
      ua: 'Добрий день, Аліно! Хочу безкоштовну консультацію юриста. Заявка {num}',
      en: 'Hello Alina! I would like a free legal consultation. Request {num}',
      es: '¡Hola, Alina! Quiero una consulta gratuita con un abogado. Solicitud {num}',
    },
  },
  // 02.12.2026: ипотека — Максим Жосан (Harbor One). Заявки идут через форму kalmykovgroup.com/ipoteka/ (functions/ipoteka/zayavka.js)
  // в свою таблицу «Заявки — Ипотека (Максим)»; здесь — номер ИП-N и подключение Максима к боту (start=reg_ipoteka)
  ipoteka: {
    prefix: 'ИП', who: 'Максим', topic: 'ипотека',
    start: 1,                                // 03.12.2026: ИП-1 — клиент, переданный Максиму вручную до сайта (он внесёт сам); с сайта — с ИП-2
    wa: '34624908002',                       // телефон Максима из переписки 01.12.2026
    tg: 'https://t.me/+34624908002',
    wat: {
      ru: 'Здравствуйте, Максим! Интересует ипотека. Заявка {num}',
      ua: 'Добрий день, Максиме! Цікавить іпотека. Заявка {num}',
      en: 'Hello Maxim! I am interested in a mortgage. Request {num}',
      es: '¡Hola, Maxim! Me interesa una hipoteca. Solicitud {num}',
    },
  },
  // 03.12.2026: растаможка и авто — Дмитрий Поплавский (партнёр, НЕ брат Евгения). Заявки через форму kalmykovgroup.com/rastamozhka/
  // (functions/p/rastamozhka-zayavka.js) в таблицу «Заявки — Растаможка и авто (Дмитрий)»; здесь — номер АВТ-N и подключение к боту (start=reg_rastamozhka)
  rastamozhka: {
    prefix: 'АВТ', who: 'Дмитрий', topic: 'растаможка и авто',
    wa: '380503950035',                      // телефон Дмитрия (Telegram @Dima_Odessa)
    tg: 'https://t.me/Dima_Odessa',
    wat: {
      ru: 'Здравствуйте, Дмитрий! Интересует растаможка / авто. Заявка {num}',
      ua: 'Добрий день, Дмитре! Цікавить розмитнення / авто. Заявка {num}',
      en: 'Hello Dmitry! I am interested in car customs / car services. Request {num}',
      es: '¡Hola, Dmitry! Me interesa la matriculación / servicios de coche. Solicitud {num}',
    },
  },
  // 13.12.2026: перевод денег в Испанию — Даниил Лесняков.
  // Заявки через форму kalmykovgroup.com/perevod-deneg/ (functions/p/perevod-zayavka.js) в таблицу «Заявки — Перевод денег в Испанию (Даниил)».
  // ДЕН-1…ДЕН-6 — клиенты, переданные Евгением раньше вручную (внесены в таблицу), поэтому новые идут с ДЕН-7 (start: 6). Подключение к боту: start=reg_perevod
  perevod: {
    prefix: 'ДЕН', who: 'Даниил', topic: 'перевод денег в Испанию', start: 6,
    wa: '380508129140',
    tg: 'https://t.me/lesnyakov',
    wat: {
      ru: 'Здравствуйте, Даниил! Интересует перевод денег в Испанию. Заявка {num}',
      ua: 'Добрий день, Данииле! Цікавить переказ грошей в Іспанію. Заявка {num}',
      en: 'Hello Daniil! I am interested in transferring money to Spain. Request {num}',
      es: '¡Hola, Daniil! Me interesa transferir dinero a España. Solicitud {num}',
    },
  },
  // 13.12.2026: недвижимость в ОАЭ — Яна Арно.
  // Заявки через форму kalmykovgroup.com/oae/ (functions/p/oae-zayavka.js) в таблицу «Заявки — Недвижимость в ОАЭ (Яна)». Номер ОАЭ-N с 1.
  // Подключение к боту: start=reg_oae. WhatsApp Яны не подтверждён — на странице только Telegram
  oae: {
    prefix: 'ОАЭ', who: 'Яна', topic: 'недвижимость в ОАЭ',
    tg: 'https://t.me/yana_arno',
    wat: {
      ru: 'Здравствуйте, Яна! Интересует недвижимость в ОАЭ. Заявка {num}',
      ua: 'Добрий день, Яно! Цікавить нерухомість в ОАЕ. Заявка {num}',
      en: 'Hello Yana! I am interested in property in the UAE. Request {num}',
      es: '¡Hola, Yana! Me interesa una vivienda en los EAU. Solicitud {num}',
    },
  },
  // 13.12.2026: мебель на заказ — Владимир Гой.
  // Заявки через форму kalmykovgroup.com/mebel/ (functions/p/mebel-zayavka.js) в таблицу «Заявки — Мебель на заказ (Владимир)». Номер МЕБ-N с 1. Бот: start=reg_mebel
  mebel: {
    prefix: 'МЕБ', who: 'Владимир', topic: 'мебель на заказ',
    tg: 'https://t.me/Volodymyr_Goy',
    wat: {
      ru: 'Здравствуйте, Владимир! Интересует мебель на заказ. Заявка {num}',
      ua: 'Добрий день, Володимире! Цікавлять меблі на замовлення. Заявка {num}',
      en: 'Hello Vladimir! I am interested in custom furniture. Request {num}',
      es: '¡Hola, Vladimir! Me interesan muebles a medida. Solicitud {num}',
    },
  },
  // 16.12.2026: кондиционеры — Антон Илларионов
  // Заявки через форму kalmykovgroup.com/kondicionery/ (functions/p/kondicionery-zayavka.js) в таблицу «Заявки — Кондиционеры (Антон)». Номер КОН-N с 1. Бот: start=reg_kondicionery
  kondicionery: {
    prefix: 'КОН', who: 'Антон', topic: 'кондиционеры',
    wa: '34662614810',
    wat: {
      ru: 'Здравствуйте, Антон! Интересует кондиционер. Заявка {num}',
      ua: 'Добрий день, Антоне! Цікавить кондиціонер. Заявка {num}',
      en: 'Hello Anton! I am interested in air conditioning. Request {num}',
      es: '¡Hola, Anton! Me interesa un aire acondicionado. Solicitud {num}',
    },
  },
  // 13.12.2026: управление квартирой — Сергей и Кристина
  // Заявки через форму kalmykovgroup.com/upravlenie/ (functions/p/upravlenie-zayavka.js) в таблицу «Заявки — Управление квартирой (Сергей)». Номер УПР-N с 1. Бот: start=reg_upravlenie
  upravlenie: {
    prefix: 'УПР', who: 'Сергей', topic: 'управление квартирой',
    tg: 'https://t.me/Scherk',
    wat: {
      ru: 'Здравствуйте, Сергей! Интересует управление квартирой. Заявка {num}',
      ua: 'Добрий день, Сергію! Цікавить управління квартирою. Заявка {num}',
      en: 'Hello Sergey! I am interested in property management. Request {num}',
      es: '¡Hola, Sergey! Me interesa la gestión de mi piso. Solicitud {num}',
    },
  },
  // 21.12.2026: недвижимость — Сергей.
  // Берёт всех: снять, сдать, купить, продать. Страница и форма /zhile/ (functions/p/zhile-zayavka.js), она на сайте и в рекламе (ключ zhile);
  // ссылки в личку /go/arenda и /go/arenda-s ведут туда же. Прямой номер до заявки не светим (hidden). Номер АР-N с 1. Бот: start=reg_arenda
  arenda: {
    prefix: 'АР', who: 'Сергей', topic: 'аренда жилья', hidden: true,
    sheet: 'Аренда (Сергей)',               // таблица «Заявки — Аренда (Сергей)…»: пишет общий Apps Script школ (SHEET_SCRIPT), новые сверху, без Google-формы
    wa: '34643256258',
    title: { ru: 'Аренда жилья в Валенсии и Гандии', ua: 'Оренда житла у Валенсії та Гандії' },
    wat: {
      ru: 'Здравствуйте, Сергей! Ищу жильё в аренду. Заявка {num}',
      ua: 'Добрий день, Сергію! Шукаю житло в оренду. Заявка {num}',
      en: 'Hello Sergey! I am looking for a place to rent. Request {num}',
      es: '¡Hola, Sergey! Busco vivienda en alquiler. Solicitud {num}',
    },
  },
  // 28.12.2026: Анастасия (Валенсия), две услуги: перевод и сопровождение, помощь с омологацией диплома. Формы /perevodchik/ и /diplom/ (sait/_kg/zayavka_a.js).
  // Одна таблица на обе услуги, бот один раз: start=reg_perevodchik. В рекламу пока НЕ ставим, решение Евгения: вместе с автотурами
  perevodchik: {
    prefix: 'ПЕР', who: 'Анастасия', topic: 'перевод и сопровождение', hidden: true,
    sheet: 'Перевод и сопровождение (Анастасия)', sheetKey: 'anastasiya', chat: 'perevodchik',
    wa: '34697729060', tg: 'https://t.me/analosicka',
    wat: {
      ru: 'Здравствуйте, Анастасия! Нужен переводчик. Заявка {num}',
      ua: 'Добрий день, Анастасіє! Потрібен перекладач. Заявка {num}',
      en: 'Hello Anastasia! I need an interpreter. Request {num}',
      es: '¡Hola, Anastasia! Necesito un intérprete. Solicitud {num}',
    },
  },
  diplom: {
    prefix: 'ДИП', who: 'Анастасия', topic: 'омологация диплома', hidden: true,
    sheet: 'Омологация диплома (Анастасия)', sheetKey: 'diplom', chat: 'perevodchik',
    wa: '34697729060', tg: 'https://t.me/analosicka',
    wat: {
      ru: 'Здравствуйте, Анастасия! Нужна помощь с омологацией диплома. Заявка {num}',
      ua: 'Добрий день, Анастасіє! Потрібна допомога з омологацією диплома. Заявка {num}',
      en: 'Hello Anastasia! I need help with degree recognition. Request {num}',
      es: '¡Hola, Anastasia! Necesito ayuda con la homologación de mi título. Solicitud {num}',
    },
  },
  // 28.12.2026: Александр (Малага), автотуры за машинами в Нидерланды и Бельгию. Форма /avtotur/ (sait/_kg/zayavka_a.js), бот start=reg_avtotur
  avtotur: {
    prefix: 'ТУР', who: 'Александр', topic: 'автотур за машиной', hidden: true,
    sheet: 'Автотуры (Александр)', sheetKey: 'avtotur',
    wa: '380932447778', tg: '',
    wat: {
      ru: 'Здравствуйте, Александр! Интересует автотур за машиной. Заявка {num}',
      ua: 'Добрий день, Олександре! Цікавить автотур по машину. Заявка {num}',
      en: 'Hello Alexander! I am interested in a car-buying trip. Request {num}',
      es: '¡Hola, Alexander! Me interesa el viaje para comprar un coche. Solicitud {num}',
    },
  },
  // 05.12.2026: языковые школы (решение Евгения 30.11, контакты 05.12 — «Языковые школы — контакты для заявок по трём школам»).
  // Заявки через форму kalmykovgroup.com/shkoly/ (functions/p/shkola-zayavka.js): письмо школе «Alumno de Kalmykov Group» со студентом
  // в копии + строка в таблицу школы (Apps Script «Школы — заявки»); Españolé — Любе в WhatsApp. Номер ШК-N общий на все школы.
  shkoly: {
    prefix: 'ШК', who: 'школа', topic: 'языковая школа',
  },
  // 08.12.2026 (Евгений): заявки Españolé — Любе в Telegram автоматически. Здесь только для подключения к боту:
  // Люба один раз жмёт t.me/kalmykov_spain_bot?start=reg_espanole, бот запоминает её чат (pchat3:espanole).
  // Сами заявки — functions/p/shkola-zayavka.js (номер ШК-N), этой записью номера не выдаются.
  espanole: {
    prefix: 'ШК', who: 'Люба', topic: 'школа Españolé',
  },
};
chistaya(PARTNERS); // без служебных имён JavaScript

// 24.12.2026: номер читаем и пишем строго (strict). Обычный env.BOT_KV прячет сбой, и в день с исчерпанным лимитом разные клиенты
// получали бы одинаковый номер. Хранилище не ответило — номер по дате и времени, заявка уходит как обычно
export async function nextNumber(env, key) {
  const p = PARTNERS[key];
  let n = 1;
  if (env.BOT_KV) {
    const kv = env.BOT_KV.strict || env.BOT_KV;
    try {
      n = Math.max(parseInt(await kv.get('lead:' + key) || '0', 10), p.start || 0) + 1;
      await kv.put('lead:' + key, String(n));
    } catch (e) { return p.prefix + '-' + new Date().toISOString().slice(2, 16).replace(/[^0-9]/g, ''); }
  }
  return p.prefix + '-' + n;
}
// 28.12.2026 (Евгений: «если человек два-три раза перезаполнит, будет куча заявок», ЮР-21 и ЮР-22 — один человек): повторная заявка
// тому же партнёру за сутки получает ТОТ ЖЕ номер. Узнаём по телефону (последние 9 цифр), почте или нику Telegram. Строки в таблице
// складывают скрипты Google по одинаковому номеру (scripts/zayavki, scripts/shkoly). kto — контакты, razdel — если номер общий на нескольких (школы)
export async function nomer(env, key, kto, test, razdel) {
  const k = [...new Set((kto || []).map(x => { const t = String(x || '').trim().toLowerCase(); if (t.includes('@')) return t.length > 3 ? t : ''; const c = t.replace(/\D/g, ''); return c.length >= 7 ? c.slice(-9) : ''; }).filter(Boolean))]
    .map(x => 'povtor:' + (razdel || key) + (test ? ':test' : '') + ':' + x);
  let num = '';
  if (env.BOT_KV) for (const x of k) { try { num = await env.BOT_KV.get(x) || ''; } catch (e) { /* не прочиталось — считаем новой, заявку не теряем */ } if (num) break; }
  const povtor = !!num;
  if (!num) num = test ? PARTNERS[key].prefix + '-ТЕСТ' : await nextNumber(env, key);
  if (env.BOT_KV) for (const x of k) { try { await env.BOT_KV.put(x, num, { expirationTtl: 86400 }); } catch (e) { /* хранилище не пишет — заявка всё равно идёт дальше */ } }
  return { num, povtor };
}
// карточка партнёру: повтор называем дополнением, чтобы он не принял человека за нового клиента
export const kartochka = (povtor, num, card) => povtor ? card.replace(/^🆕 [^\n]*/, `🔁 Дополнение к заявке ${num} от Kalmykov Group\nЭто тот же человек, он обратился ещё раз. Номер прежний, в таблице одна строка`) : card;
// 24.12.2026: приписки к карточке Евгению, если заявка по дороге потерялась (раньше сбой был молчаливый)
export const NE_DOSHLO = '\n🔴 Партнёр эту карточку НЕ получил, перешлите ему вручную';
export const NE_V_TABLICE = '\n🔴 В таблицу заявка НЕ записалась, внесите вручную';

// 21.12.2026: таблица без Google-формы. Скрипт «Школы — заявки» (scripts/shkoly/shkoly_zayavki.gs) сам создаёт таблицу по ключу и ставит новую строку сверху; поле to не шлём — письма не уходят
const SHEET_SCRIPT = 'https://script.google.com/macros/s/AKfycbx7YqbieDuLXDAb46pAXBXW7zHEKEcT71p8pVZWC10RoXV064SMiTWcc_mOeCq-uI518g/exec';
// 28.12.2026: вместе со строкой уходит пропуск (zashchita.js), ответ читаем: Google и при ошибке скрипта отвечает «200»
export async function skriptu(row, env) {
  try {
    const r = await fetch(SHEET_SCRIPT, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ ...row, k: await propusk(env) }), redirect: 'follow' });
    return r.ok && (await r.json()).ok === true;
  } catch (e) { return false; }
}
// строки, которые начинаются с = + - @, таблица приняла бы за формулу — ставим апостроф
export async function sheetRow(row, env) {
  const safe = {};
  for (const k in row) safe[k] = typeof row[k] === 'string' && /^[=+\-@]/.test(row[k]) ? "'" + row[k] : row[k];
  return skriptu(safe, env);
}
// 28.12.2026: Google-формы открыты всем, их номера видны в коде. Поэтому к «Откуда» дописываем пропуск: строку без него
// скрипт «Заявки партнёров — новые сверху» (scripts/zayavki/propusk_form.gs) убирает из таблицы партнёра. Слать в форму только отсюда
export async function vFormu(form, b, src, env) {
  try {
    b.set('entry.' + src, (b.get('entry.' + src) || '') + ' k:' + await propusk(env, 'formy'));
    return (await fetch(`https://docs.google.com/forms/d/e/${form}/formResponse`, { method: 'POST', body: b })).ok;
  } catch (e) { return false; }
}
export async function logLead(key, num, channel, client, src, env) {
  const p = PARTNERS[key]; if (!p) return;
  if (p.sheet) {
    const i = String(client || '').lastIndexOf(', ');
    await sheetRow({ school: p.sheetKey || key, schoolName: p.sheet, num, name: i > 0 ? client.slice(0, i) : client, phone: i > 0 ? client.slice(i + 2) : '', how: channel, src: src === 'site' ? 'личка' : src, test: /ТЕСТ$/.test(num) }, env);
    return;
  }
  if (!p.form) return;
  const b = new URLSearchParams();
  b.set('entry.' + p.e.num, num); b.set('entry.' + p.e.ch, channel); b.set('entry.' + p.e.topic, p.topic);
  b.set('entry.' + p.e.client, client || ''); b.set('entry.' + p.e.src, src || '');
  await vFormu(p.form, b, p.e.src, env);
}

export function waText(key, num, lang) {
  const p = PARTNERS[key];
  if (p.wat) return (p.wat[lang] || p.wat.ru).replace('{num}', num);
  return `Здравствуйте, ${p.who}! Интересует ${p.topic}. Заявка ${num}`;
}
