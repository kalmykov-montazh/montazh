// Apps Script «Школы — заявки» (05.12.2026). Аккаунт evgeniy030982@gmail.com, письма уходят с hola@kalmykovgroup.com (с 28.12.2026).
// В конец этого скрипта в Google вставлены ещё scripts/zayavki/povtor.gs и scripts/zayavki/pochta_hola.gs.
// Развернуть: Развернуть → Новое развёртывание → Веб-приложение, «Выполнять от имени: меня», «Доступ: все».
// Адрес веб-приложения вписать в sait/functions/p/shkola-zayavka.js (SCRIPT_URL).
// Что делает: принимает заявку с сайта, пишет строку в таблицу школы «Заявки — <школа> (Kalmykov Group)»
// (создаёт сама при первой заявке, id хранит в свойствах скрипта) и шлёт школе письмо «Alumno de Kalmykov Group»
// со студентом в копии. Заявка «ТЕСТ…» — только строка в таблицу, письмо не уходит.

var STATUSES = ['Новый', 'Связались', 'Консультация', 'Записался', 'Оплатил курс', 'Не отвечает', 'Отказ'];
var HEAD = ['Дата', 'Номер', 'Имя и фамилия', 'Дата рождения', 'Почта', 'Телефон', 'Как связаться', 'Цель', 'Комментарий', 'Откуда', 'Статус (ставит школа)', 'Курс и цена (школа)', 'Комментарий школы'];

function sheetFor_(school, schoolName) {
  var props = PropertiesService.getScriptProperties();
  var id = props.getProperty('sheet_' + school);
  if (id) { try { return SpreadsheetApp.openById(id).getSheets()[0]; } catch (e) {} }
  var ss = SpreadsheetApp.create('Заявки — ' + schoolName + ' (Kalmykov Group)');
  var sh = ss.getSheets()[0];
  sh.setName('Заявки');
  sh.getRange(1, 1, 1, HEAD.length).setValues([HEAD]).setFontWeight('bold').setBackground('#16294a').setFontColor('#ffffff');
  sh.setFrozenRows(1);
  var rule = SpreadsheetApp.newDataValidation().requireValueInList(STATUSES, true).build();
  sh.getRange(2, 11, 999, 1).setDataValidation(rule);
  props.setProperty('sheet_' + school, ss.getId());
  return sh;
}

// 28.12.2026: письмо уходит только на эти адреса. Адрес скрипта виден в открытом коде, и адрес получателя из запроса брать нельзя:
// иначе посторонний мог бы слать письма от нашего имени кому угодно. Новая школа — дописать сюда и в shkola-zayavka.js.
var ADRESA = { aip: 'reservas@aipidiomas.es', euroace: 'escuela@euroace.net', espanole: 'liuba@ihvalencia.com' };

// 28.12.2026 ЗАЩИТА. Адрес скрипта виден в открытом коде. Заявку принимаем только с пропуском, который присылает наш сайт (sait/_kg/zashchita.js).
// Пропуск запоминается сам с первой заявки. Сменили ключ бота @kalmykov_spain_bot — запустить propusk_zanovo и сразу отправить пробную заявку «ТЕСТ».
function propusk_(k) {
  var P = PropertiesService.getScriptProperties(), nash = P.getProperty('propusk');
  if (!/^[0-9a-f]{64}$/.test(String(k || ''))) return false;
  if (!nash) { P.setProperty('propusk', String(k)); return true; }
  return nash === String(k);
}
function propusk_zanovo() { PropertiesService.getScriptProperties().deleteProperty('propusk'); }
// текст, похожий на формулу, таблица выполнила бы и отдала чужие данные наружу — пишем его как обычный текст
function tekst_(v) { return typeof v === 'string' && /^[=+\-@\t]/.test(v) ? "'" + v : v; }
// студент стоит в копии письма: через поле «Комментарий» мошенник мог бы разослать свою ссылку от нашего имени
function bezSsylok_(v) {
  return String(v || '').replace(/(https?:\/\/|www\.)\S+/gi, '[enlace]')
    .replace(/(^|[^@\w.-])((?:[a-z0-9-]+\.)+(?:com|net|org|info|ru|ua|es|io|me|xyz|top|site|online|link|click|shop|app|dev|pro|biz|cc|ly|gl)(?:\/\S*)?)(?![\w@])/gi, '$1[enlace]');
}

// 29.12.2026 (да Евгения): письмо тому, кто купил гайд на сайте. Зовёт sait/functions/tg/stripe.js после оплаты.
// Текст письма только здесь, а ссылка только на нашу страницу скачивания: чужое письмо через этот скрипт не отправить.
function pismoGaid_(d) {
  var to = String(d.to || '').trim(), link = String(d.link || ''), en = d.lang === 'en';
  if (!/^[^\s@,;<>]+@[^\s@,;<>]+\.[^\s@,;<>]+$/.test(to) || !/^https:\/\/kalmykovgroup\.com\/p\/dl\?l=(es|en)&s=cs_[A-Za-z0-9_]{10,250}$/.test(link)) return false;
  var C = CacheService.getScriptCache(), k = 'gaid|' + link.slice(-60);
  if (C.get(k)) return true; // Stripe повторил событие, письмо уже ушло
  var im = bezSsylok_(d.name).replace(/[\r\n<>]/g, ' ').trim().split(/\s+/)[0].slice(0, 30), t = bezSsylok_(d.title).replace(/[\r\n<>]/g, ' ').slice(0, 120);
  im = im && im.indexOf('[') < 0 ? ' ' + im.charAt(0).toUpperCase() + im.slice(1).toLowerCase() : '';
  if (en) t = t.replace(/^(PDF )?guide /i, '').replace(/[“”]/g, '"'); else t = t.replace(/^Guía /, '');
  var body = en ?
    'Hello' + im + ',\n\nThis is Ievgen from Kalmykov Group. You have just bought ' + t + ' on my website. You can download the PDF here whenever you need it:\n' + link +
    '\n\nIf the file does not open, reply to this email and I will sort it out.\n\nYour second guide is half price with the code VTOROY50, just enter it at checkout. All the guides are here:\nhttps://kalmykovgroup.com/en/#gaidy\n\nIevgen Kalmykov\nKalmykov Group' :
    'Hola' + im + ':\n\nSoy Ievgen, de Kalmykov Group. Acaba de comprar en mi web la guía ' + t + '. Aquí puede descargar el PDF siempre que lo necesite:\n' + link +
    '\n\nSi tiene algún problema para abrir el archivo, responda a este mensaje y lo soluciono.\n\nLa segunda guía le sale a mitad de precio con el código VTOROY50, solo tiene que escribirlo al pagar. Aquí están todas:\nhttps://kalmykovgroup.com/es/#gaidy\n\nIevgen Kalmykov\nKalmykov Group';
  var r = otpravit_(to, en ? 'Your PDF: ' + t : 'Su guía en PDF: ' + t, body, { name: 'Kalmykov Group', htmlBody: html_(body) });
  if (r === 'предел') return false;
  C.put(k, '1', 21600);
  return true;
}
// 29.12.2026: простой текст почта режет на короткие строки посреди фразы, поэтому рядом идёт то же письмо в HTML
function html_(t) {
  return '<div style="font:16px/1.5 Arial,sans-serif;color:#111">' + String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/https:\/\/[^\s]+/g, '<a href="$&">$&</a>').replace(/\n/g, '<br>') + '</div>';
}
// Проба письма на свою рабочую почту: ссылка в нём ненастоящая
function proba_gaid() {
  console.log(pismoGaid_({ to: 'kalmykovgroup.es@gmail.com', name: 'MOHAMED Prueba', lang: 'es', title: 'Guía «Chuleta CCSE 2027»', link: 'https://kalmykovgroup.com/p/dl?l=es&s=cs_test_proba' + Date.now() }));
}

function doPost(e) {
  var d = JSON.parse(e.postData.contents || '{}');
  if (!propusk_(d.k)) return ContentService.createTextOutput(JSON.stringify({ ok: false, error: 'propusk' })).setMimeType(ContentService.MimeType.JSON);
  if (d.gaid) return ContentService.createTextOutput(JSON.stringify({ ok: pismoGaid_(d) })).setMimeType(ContentService.MimeType.JSON);
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    var sh = sheetFor_(d.school, d.schoolName);
    var row = [new Date(), d.num, d.name, d.born, d.mail, d.phone, d.how, d.goal, d.note, d.src, d.test ? 'ПРОБА' : 'Новый', '', ''];
    sh.insertRowAfter(1);
    sh.getRange(2, 1, 1, row.length).setValues([row.map(tekst_)]);
    var nov = row.slice(0, 10).concat(['', '', '']), povtor = false; // 28.12.2026: тот же человек ещё раз — дописываем в его строку (povtor.gs)
    try { povtor = slitPovtor_(sh, 2, nov); } catch (err) { console.error('повтор: ' + err); }
    if (!d.test && d.to && ADRESA[d.school]) {
      var body = (povtor ? 'Hola:\n\nEste estudiante ya os había escrito y ha completado su solicitud. Es la misma persona, con el mismo número.\n\n' : 'Hola:\n\nOs enviamos un nuevo estudiante de Kalmykov Group.\n\n') +
        'Solicitud: ' + d.num + '\n' +
        'Nombre: ' + bezSsylok_(d.name) + '\n' +
        (d.born ? 'Fecha de nacimiento: ' + d.born + '\n' : '') +
        (d.mail ? 'Email: ' + d.mail + '\n' : '') +
        (d.phone ? 'Teléfono: ' + String(d.phone).replace(/^'/, '') + '\n' : '') +
        (d.how ? 'Contacto preferido: ' + d.how + '\n' : '') +
        (d.goal ? 'Objetivo: ' + d.goal + '\n' : '') +
        (d.note ? 'Comentario: ' + bezSsylok_(d.note) + '\n' : '') +
        '\nEl estudiante está en copia. Por favor, contactad con él y actualizad su estado en la tabla compartida.\n\n' +
        'Un saludo,\nKalmykov Group\nhola@kalmykovgroup.com';
      var opt = { name: 'Kalmykov Group' };
      if (d.mail) opt.cc = d.mail;
      otpravit_(ADRESA[d.school], 'Alumno de Kalmykov Group — ' + d.num + (povtor ? ' (datos añadidos)' : ''), body, opt);
    }
    return ContentService.createTextOutput(JSON.stringify({ ok: true })).setMimeType(ContentService.MimeType.JSON);
  } finally { lock.releaseLock(); }
}

// Запустить один раз вручную из редактора — даст разрешения (таблицы, почта) и создаст пробную строку AIP.
function proba() {
  doPost({ postData: { contents: JSON.stringify({ k: PropertiesService.getScriptProperties().getProperty('propusk'), school: 'aip', schoolName: 'AIP Language Institute', num: 'ШК-ТЕСТ', name: 'ТЕСТ проба', test: true }) } });
}
