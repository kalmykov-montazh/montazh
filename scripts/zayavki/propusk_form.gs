// ПРОПУСК ДЛЯ GOOGLE-ФОРМ (28.12.2026). Только для скрипта «Заявки партнёров — новые сверху», зовёт onFormSubmitSort первым делом.
// Формы заявок открыты всем, заполнить их может любой робот. Наш сайт дописывает к «Откуда» пропуск « k:<64 знака>» (sait/_kg/partners.js, vFormu).
// Пропуск верный — стираем его из ячейки и работаем дальше. Нет или чужой — строку убираем из таблицы партнёра в таблицу Евгения
// «Заявки без пропуска», письма партнёру нет, Евгению письмо не чаще раза в 6 часов. Настоящую заявку оттуда можно вернуть руками.
// Пропуск запоминается сам с первой заявки, до этого строки без пропуска принимаются. Сменили ключ бота — запустить propusk_form_zanovo и отправить пробную «ТЕСТ».
function propuskForm_(e) {
  if (!e || !e.range || !e.namedValues) return true;
  var sh = e.range.getSheet(); if (sh.getName() !== 'Заявки') return true;
  var m = String((e.namedValues['Откуда'] || [''])[0]).match(/^([\s\S]*?)\s*k:([0-9a-f]{64})$/);
  var P = PropertiesService.getScriptProperties(), nash = P.getProperty('propusk_form');
  if (m && !nash) { P.setProperty('propusk_form', m[2]); nash = m[2]; }
  var ryad = stroka_(sh, e);
  if (m && m[2] === nash) {
    e.namedValues['Откуда'] = [m[1]];
    if (ryad) sh.getRange(ryad.n, ryad.src).setValue(m[1]);
    return true;
  }
  if (!nash) return true;
  if (ryad) { vMusor_(sh.getParent().getName(), ryad.v); sh.deleteRow(ryad.n); }
  return false;
}
function propusk_form_zanovo() { PropertiesService.getScriptProperties().deleteProperty('propusk_form'); }
// Где сейчас строка этой заявки: другие заявки могли её подвинуть, поэтому ищем по времени, номеру и «Откуда», а не по e.range
function stroka_(sh, e) {
  var v = sh.getRange(1, 1, sh.getLastRow(), sh.getLastColumn()).getValues(), src = v[0].indexOf('Откуда'); if (src < 0) return null;
  var num = String((e.namedValues['Номер'] || [''])[0]).trim(), ot = String((e.namedValues['Откуда'] || [''])[0]).trim(), est = -1;
  for (var i = 1; i < v.length; i++) if (String(v[i][1]).trim() === num && String(v[i][src]).trim() === ot && (est < 0 || Number(v[i][0]) > Number(v[est][0]))) est = i;
  return est < 0 ? null : { n: est + 1, src: src + 1, v: v[est] };
}
function vMusor_(tablica, v) {
  var P = PropertiesService.getScriptProperties(), C = CacheService.getScriptCache(), id = P.getProperty('musor'), ss;
  try { ss = id && SpreadsheetApp.openById(id); } catch (err) { ss = null; }
  if (!ss) { ss = SpreadsheetApp.create('Заявки без пропуска — мусор из форм'); P.setProperty('musor', ss.getId()); }
  var sh = ss.getSheets()[0]; if (sh.getLastRow() < 1000) sh.appendRow([tablica].concat(v.map(function (x) { return typeof x === 'string' ? "'" + x.slice(0, 500) : x; })));
  if (C.get('musor')) return;
  C.put('musor', '1', 21600);
  GmailApp.sendEmail('evgeniy030982@gmail.com', '🟡 В форму заявок пришла строка мимо сайта', 'Кто-то заполнил Google-форму напрямую, партнёр её не увидел: ' + tablica +
    '.\n\nСтроки лежат здесь: ' + ss.getUrl() + '\n\nЕсли среди них настоящая заявка, напишите Claude: «заявки без пропуска».');
}
