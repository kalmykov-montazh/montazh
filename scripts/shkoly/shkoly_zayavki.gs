// Apps Script «Школы — заявки» (05.12.2026). Аккаунт evgeniy030982@gmail.com, письма уходят с hola@kalmykovgroup.com (с 28.12.2026).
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

// 28.12.2026: письма уходят с hola@kalmykovgroup.com (второй адрес отправителя в Gmail, «Отправлять письма как»).
// Адрес отключён или Gmail его не принял — письмо уходит по-старому с личного, заявка не теряется.
var OT = 'hola@kalmykovgroup.com';
function otpravit_(to, subj, body, opt) {
  try {
    if (GmailApp.getAliases().indexOf(OT) >= 0) {
      GmailApp.sendEmail(to, subj, body, Object.assign({ from: OT }, opt));
      return OT;
    }
    console.error('hola@ не подключён в Gmail, письмо с личного адреса');
  } catch (err) { console.error('с hola@ не ушло, письмо с личного адреса: ' + err); }
  GmailApp.sendEmail(to, subj, body, opt);
  return 'личный';
}

// Проба отправки с hola@ на свою рабочую почту, школам ничего не уходит.
function proba_hola() {
  console.log('ушло с: ' + otpravit_('kalmykovgroup.es@gmail.com', 'Проба: письмо о заявке с hola@', 'Проверка отправки с hola@kalmykovgroup.com', { name: 'Kalmykov Group' }));
}

function doPost(e) {
  var d = JSON.parse(e.postData.contents || '{}');
  var lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    var sh = sheetFor_(d.school, d.schoolName);
    var row = [new Date(), d.num, d.name, d.born, d.mail, d.phone, d.how, d.goal, d.note, d.src, d.test ? 'ПРОБА' : 'Новый', '', ''];
    sh.insertRowAfter(1);
    sh.getRange(2, 1, 1, row.length).setValues([row]);
    var nov = row.slice(0, 10).concat(['', '', '']), povtor = false; // 28.12.2026: тот же человек ещё раз — дописываем в его строку (povtor.gs)
    try { povtor = slitPovtor_(sh, 2, nov); } catch (err) { console.error('повтор: ' + err); }
    if (!d.test && d.to) {
      var body = (povtor ? 'Hola:\n\nEste estudiante ya os había escrito y ha completado su solicitud. Es la misma persona, con el mismo número.\n\n' : 'Hola:\n\nOs enviamos un nuevo estudiante de Kalmykov Group.\n\n') +
        'Solicitud: ' + d.num + '\n' +
        'Nombre: ' + d.name + '\n' +
        (d.born ? 'Fecha de nacimiento: ' + d.born + '\n' : '') +
        (d.mail ? 'Email: ' + d.mail + '\n' : '') +
        (d.phone ? 'Teléfono: ' + d.phone + '\n' : '') +
        (d.how ? 'Contacto preferido: ' + d.how + '\n' : '') +
        (d.goal ? 'Objetivo: ' + d.goal + '\n' : '') +
        (d.note ? 'Comentario: ' + d.note + '\n' : '') +
        '\nEl estudiante está en copia. Por favor, contactad con él y actualizad su estado en la tabla compartida.\n\n' +
        'Un saludo,\nKalmykov Group\nhola@kalmykovgroup.com';
      var opt = { name: 'Kalmykov Group' };
      if (d.mail) opt.cc = d.mail;
      otpravit_(d.to, 'Alumno de Kalmykov Group — ' + d.num + (povtor ? ' (datos añadidos)' : ''), body, opt);
    }
    return ContentService.createTextOutput(JSON.stringify({ ok: true })).setMimeType(ContentService.MimeType.JSON);
  } finally { lock.releaseLock(); }
}

// Запустить один раз вручную из редактора — даст разрешения (таблицы, почта) и создаст пробную строку AIP.
function proba() {
  doPost({ postData: { contents: JSON.stringify({ school: 'aip', schoolName: 'AIP Language Institute', num: 'ШК-ТЕСТ', name: 'ТЕСТ проба', test: true }) } });
}
