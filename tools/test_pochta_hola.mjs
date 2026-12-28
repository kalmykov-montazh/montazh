// 28.12.2026: письма партнёрам с hola@ и сторож (scripts/zayavki/pochta_hola.gs, storozh_hola.gs). node tools/test_pochta_hola.mjs
import fs from 'fs'; import vm from 'vm'; import path from 'path'; import { fileURLToPath } from 'url';
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'); const bad = [], ok = (x, t) => { if (!x) bad.push(t); };
const H = 'hola@kalmykovgroup.com'; let T = 1e12, sent, label, props, box, alias;
const D = class extends Date { static now() { return T; } };
const c = vm.createContext({ console: { log() {}, error() {} }, Date: D,
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => props[k] ?? null, setProperty: (k, v) => { props[k] = v; }, deleteProperty: k => { delete props[k]; } }) },
  CacheService: { getScriptCache: () => ({ get: () => null, put() {} }) },
  GmailApp: { getAliases: () => alias, getUserLabelByName: () => label ? { deleteLabel() { label = false; } } : null, createLabel: () => { label = true; },
    sendEmail: (to, s, b, o = {}) => sent.push({ to, s, o }), search: () => box } });
vm.runInContext(fs.readFileSync(R + '/scripts/zayavki/pochta_hola.gs', 'utf8') + fs.readFileSync(R + '/scripts/zayavki/storozh_hola.gs', 'utf8'), c);
const m = (id, from, s, b = '', to = 'mz@harborone.es', cc = '', rt = '') => ({ getId: () => id, getFrom: () => from, getSubject: () => s, getPlainBody: () => b, getTo: () => to, getCc: () => cc, getReplyTo: () => rt });
const th = (...x) => ({ getMessages: () => x }); const nol = () => { sent = []; label = false; props = {}; box = []; alias = [H]; };
const AUTH = "You're sending this from a different address using the 'Send mail as' feature. 535 5.7.8 Username and Password not accepted";
nol(); ok(c.otpravit_('a@b.es', 'x', 'y', { cc: 'k@k.es' }) === H && sent[0].o.from === H && sent[0].o.cc === 'k@k.es', 'обычная отправка');
label = true; ok(c.otpravit_('a@b.es', 'x', 'y', {}) === 'личный' && !sent[1].o.from, 'ярлык → с личного');
nol(); alias = []; ok(c.otpravit_('a@b.es', 'x', 'y', {}) === 'личный' && sent.length === 1, 'нет адреса → с личного');
nol(); ok(c.storozh_hola() === 'проба ушла' && sent[0].o.from === H, 'недельная проба'); T += 36e5; ok(c.storozh_hola() === 'работает' && sent.length === 1, 'проба прошла'); T += 36e5; ok(c.storozh_hola() === 'ждём' && sent.length === 1, 'лишних проб нет');
T += 7 * 864e5; ok(c.storozh_hola() === 'проба ушла', 'проба через неделю');
nol(); props.hola_last = String(T); box = [th(m('1', H, 'Новая заявка ИП-9', 'т', 'mz@harborone.es', '', 'k@k.es'), m('2', 'mailer-daemon@googlemail.com', 'Delivery', AUTH))];
ok(c.storozh_hola() === 'сломана' && label && sent.length === 2 && sent[0].to === 'mz@harborone.es' && !sent[0].o.from && sent[0].o.replyTo === 'k@k.es' && /🔴/.test(sent[1].s), 'отказ: повтор с личного и сигнал ' + JSON.stringify(sent));
T += 36e5; c.storozh_hola(); ok(sent.length === 2, 'повторно не шлёт'); box = []; T += 7 * 36e5; ok(c.storozh_hola() === 'проба ушла', 'проба после поломки'); T += 36e5; ok(c.storozh_hola() === 'работает' && !label && /✅/.test(sent.at(-1).s), 'починили');
nol(); props.hola_last = String(T); box = [th(m('1', H, 'Новая заявка ИП-9'), m('2', 'mailer-daemon@googlemail.com', 'Address not found', '550 5.1.1 no such user'))]; c.storozh_hola(); ok(!label && sent.length === 1 && /не дошло/.test(sent[0].s), 'неверный адрес партнёра');
nol(); props.hola_last = String(T); box = [th(m('1', 'evgeniy030982@gmail.com', 'личное'), m('2', 'mailer-daemon@googlemail.com', 'Delivery', '550'))]; c.storozh_hola(); ok(!sent.length && !label, 'чужой отказ не трогаем');
console.log(bad.length ? '❌ ' + bad.join('\n❌ ') : 'Письма с hola@ и сторож работают'); process.exit(bad.length ? 1 : 0);
