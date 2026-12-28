// ПОВТОРНЫЕ ЗАЯВКИ (28.12.2026). Сайт даёт повтору за сутки тот же номер, здесь две строки с одним номером становятся одной.
// Остаётся старая строка с пометками партнёра, новое дописывается в неё. Складываем, только если совпал ещё и контакт.
function kontakty_(row) {
  var out = {};
  row.forEach(function (c) {
    if (c instanceof Date) return;
    var s = String(c).toLowerCase();
    s = s.replace(/[^\s@,;]+@[^\s@,;]+\.[a-z]{2,}/g, function (m) { out[m] = 1; return ' '; });
    (s.match(/@[a-z0-9_]{3,}/g) || []).forEach(function (m) { out[m] = 1; });
    (s.match(/\d{7,15}/g) || []).forEach(function (m) { out[m.slice(-9)] = 1; });
  });
  return out;
}
function odinChelovek_(a, b) { var x = kontakty_(a), y = kontakty_(b); return Object.keys(x).some(function (k) { return y[k]; }); }
function slozhit_(was, now, head) {
  if (now === '' || now === null || now === undefined || now instanceof Date || was instanceof Date) return was;
  if (/^(номер|дата|отметка времени|откуда)$/i.test(String(head).trim())) return was;
  var a = String(was).trim(), b = String(now).trim(), al = a.toLowerCase(), bl = b.toLowerCase();
  if (!b || al.indexOf(bl) >= 0) return was;
  if (/^тема$/i.test(String(head).trim()) && a && b.indexOf(' — ') < 0 && b.length < 40) return was; // «юристы» от кнопки WhatsApp ничего не добавляет
  if (/^\+?\d{7,15}$/.test(a) && a.slice(-9) === b.slice(-9)) return was; // тот же телефон, записан иначе
  var r = !a || bl.indexOf(al) >= 0 ? b : a + '\nДополнение: ' + b;
  return /^[=+\-@]/.test(r) && r !== a ? "'" + r : r;
}
// строка newRow (номер строки на листе) — повтор? Дописать в старую и удалить. Вернёт true, если сложили
function slitPovtor_(sh, newRow, bezStatusa) {
  var n = sh.getLastRow(), m = sh.getLastColumn(); if (n < 3) return false;
  var all = sh.getRange(1, 1, n, m).getValues(), nov = bezStatusa || all[newRow - 1]; // bezStatusa — новая строка без «Новый» в статусе, чтобы не трогать статус партнёра
  if (!nov || !nov[1]) return false;
  for (var i = 1; i < n; i++) {
    if (i === newRow - 1 || String(all[i][1]) !== String(nov[1]) || !odinChelovek_(all[i], nov)) continue;
    dopisat_(sh, i + 1, all[i], nov, all[0]);
    sh.deleteRow(newRow);
    return true;
  }
  return false;
}
function dopisat_(sh, rowNum, old, nov, head) {
  for (var c = 0; c < old.length; c++) { var v = slozhit_(old[c], nov[c], head[c]); if (v !== old[c]) sh.getRange(rowNum, c + 1).setValue(v); }
}
// для таблиц с Google-формой (скрипт «Заявки партнёров — новые сверху», зовёт onFormSubmitSort): новая строка — самая поздняя с этим номером
function povtorForm_(e) {
  if (!e || !e.range || !e.namedValues) return false;
  var sh = e.range.getSheet(), num = String((e.namedValues['Номер'] || [''])[0]).trim();
  if (!num || sh.getName() !== 'Заявки') return false;
  var v = sh.getRange(1, 1, sh.getLastRow(), 2).getValues(), best = 0, t = -1, k = 0;
  for (var i = 1; i < v.length; i++) if (String(v[i][1]) === num) { k++; var d = v[i][0] instanceof Date ? v[i][0].getTime() : 0; if (d > t) { t = d; best = i + 1; } }
  return k > 1 ? slitPovtor_(sh, best) : false;
}
