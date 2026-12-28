// 28.12.2026: складывание повторной заявки в одну строку (scripts/zayavki/povtor.gs). node tools/test_povtor_gs.mjs
import fs from 'fs'; import vm from 'vm'; import path from 'path'; import { fileURLToPath } from 'url';
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'); const c = vm.createContext({ Date, console, Logger: {} });
vm.runInContext(fs.readFileSync(R + '/scripts/zayavki/povtor.gs', 'utf8') + fs.readFileSync(R + '/scripts/zayavki/pochta_hola.gs', 'utf8') + fs.readFileSync(R + '/scripts/shkoly/shkoly_zayavki.gs', 'utf8'), c);
const list = rows => ({ rows, getLastRow: () => rows.length, getLastColumn: () => rows[0].length, deleteRow: n => rows.splice(n - 1, 1), insertRowAfter: n => rows.splice(n, 0, rows[0].map(() => '')),
  getRange: (r, k, h = 1, w = 1) => ({ getValues: () => rows.slice(r - 1, r - 1 + h).map(x => x.slice(k - 1, k - 1 + w)), setValue: v => { rows[r - 1][k - 1] = v; }, setValues: v => v.forEach((x, i) => x.forEach((y, j) => { rows[r - 1 + i][k - 1 + j] = y; })) }) });
const bad = [], ok = (x, t) => { if (!x) bad.push(t); };
const H = ['Отметка времени', 'Номер', 'Канал', 'Тема', 'Клиент', 'Откуда', 'Этап', 'Сумма услуги €', 'Комментарий'];
const D = new Date();
let s = list([H, [D, 'ЮР-21', 'Форма → WhatsApp', 'ВНЖ — 1. Документы', 'Dmytro N, +34600111222, d@b.es', 'wa', '', '', ''], [D, 'ЮР-21', 'Форма → WhatsApp', 'ВНЖ — Статус: защита', 'Дмитрий, +34600111222', 'mainforma', 'в работе', '', 'созвон'], [D, 'ЮР-20', 'x', 'y', 'z, +34600000001', 'p', '', '', '']]);
ok(c.slitPovtor_(s, 2) && s.rows.length === 3 && s.rows[1][6] === 'в работе' && s.rows[1][8] === 'созвон' && s.rows[1][3].includes('защита\nДополнение: ВНЖ — 1. Документы') && s.rows[1][4].includes('d@b.es') && s.rows[1][5] === 'mainforma', 'юристы: ' + JSON.stringify(s.rows));
s.rows.splice(1, 0, [D, 'ЮР-21', 'WhatsApp', 'юристы', 'Дмитрий, +34600111222', 'page', '', '', '']); c.slitPovtor_(s, 2); ok(s.rows.length === 3 && !s.rows[1][3].includes('юристы'), 'кнопка WhatsApp после формы');
s = list([H, [D, 'ЮР-5', '', 'a', 'А, +34600000001', '', '', '', ''], [D, 'ЮР-5', '', 'b', 'Б, +34600000002', '', '', '', '']]); ok(!c.slitPovtor_(s, 2) && s.rows.length === 3, 'разные люди с одним номером сложились');
s = list([H, [D, 'ЮР-5', '', 'a', 'А, x@gmail.com', '', '', '', ''], [D, 'ЮР-5', '', 'b', 'Б, y@gmail.com', '', '', '', '']]); ok(!c.slitPovtor_(s, 2), 'разные почты gmail сложились');
s = list([['Отметка времени', 'Номер', 'Имя', 'Телефон', 'Связь', 'Что нужно', 'Откуда', 'Этап'], [D, 'МЕБ-3', 'Аня', '+34600000001', 'WhatsApp', '=1+1', 'fb', ''], [D, 'МЕБ-3', 'Аня', 34600000001, 'WhatsApp', '', 'ig', 'думает']]); c.slitPovtor_(s, 2); ok(s.rows.length === 2 && s.rows[1][3] === 34600000001 && s.rows[1][5] === "'=1+1" && s.rows[1][7] === 'думает', 'мебель: ' + JSON.stringify(s.rows));
s = list([H, [new Date(D - 6e5), 'ЮР-7', 'x', 'стар', 'А, +34600000001', '', 'думает', '', ''], [D, 'ЮР-7', 'x', 'нов — б', 'А, +34600000001', '', '', '', '']]); s.getName = () => 'Заявки';
ok(c.povtorForm_({ range: { getSheet: () => s }, namedValues: { 'Номер': ['ЮР-7'] } }) && s.rows.length === 2 && s.rows[1][6] === 'думает' && s.rows[1][3] === 'стар\nДополнение: нов — б', 'форма: ' + JSON.stringify(s.rows));
// школы и таблицы без формы: doPost целиком
const HH = vm.runInContext('HEAD', c); s = list([[...HH]]); const mail = []; c.sheetFor_ = () => s; c.LockService = { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) }; c.GmailApp = { sendEmail: (...a) => mail.push(a) }; c.ContentService = { MimeType: {}, createTextOutput: () => ({ setMimeType: () => 1 }) };
const post = o => c.doPost({ postData: { contents: JSON.stringify({ school: 'aip', num: 'ШК-9', name: 'Ира', phone: '+34600000009', mail: 'i@b.es', goal: 'DELE', src: 'fb', to: 'x@y.es', ...o }) } });
post({}); s.rows[1][10] = 'Связались'; post({ goal: 'Visado', name: 'Ирина Петрова' }); post({ num: 'ШК-10', phone: '+34600000010', mail: 'o@b.es' });
ok(s.rows.length === 3 && s.rows[2][10] === 'Связались' && s.rows[2][7] === 'DELE\nДополнение: Visado' && s.rows[1][10] === 'Новый' && mail.length === 3 && /datos añadidos/.test(mail[1][1]) && !/datos/.test(mail[2][1]) && mail.every(x => x[0] === 'reservas@aipidiomas.es'), 'школы: ' + JSON.stringify(s.rows) + mail.map(x => x[1]));
console.log(bad.length ? '❌ ' + bad.join('\n❌ ') : 'Повторы складываются в одну строку'); process.exit(bad.length ? 1 : 0);
