// ПОЧТА С hola@ (28.12.2026). Все письма партнёрам о заявках шлёт otpravit_: с hola@kalmykovgroup.com, а если она сломана, с личного Gmail.
// hola@ — второй адрес отправителя в Gmail («Отправлять письма как»), держится на пароле приложения Google.
// Сменили пароль Google — пароль приложения пропал. Это замечает storozh_hola (storozh_hola.gs): вешает в Gmail ярлык, и письма идут с личного.
var OT = 'hola@kalmykovgroup.com', YARLYK = 'hola сломана';
// 28.12.2026: не больше 20 писем в час. Google-формы заявок открыты всем, и без предела их могли бы завалить письмами партнёров от нашего имени.
var PREDEL = 20;
function mozhno_() {
  var C = CacheService.getScriptCache(), k = 'pisem|' + Math.floor(Date.now() / 3600e3), n = Number(C.get(k) || 0) + 1;
  C.put(k, String(n), 7200);
  if (n === PREDEL + 1) GmailApp.sendEmail('evgeniy030982@gmail.com', '🔴 Слишком много заявок, письма партнёрам остановлены до конца часа',
    'За час больше ' + PREDEL + ' писем о заявках. Похоже на спам в формы. Заявки остались в таблицах.\n\nНапишите Claude: «проверь атаку на формы».');
  return n <= PREDEL;
}
function otpravit_(to, subj, body, opt) {
  if (!mozhno_()) { console.error('предел писем, не отправлено: ' + subj); return 'предел'; }
  try {
    if (!GmailApp.getUserLabelByName(YARLYK) && GmailApp.getAliases().indexOf(OT) >= 0) {
      GmailApp.sendEmail(to, subj, body, Object.assign({ from: OT }, opt));
      return OT;
    }
    console.error('hola@ не работает, письмо с личного адреса');
  } catch (err) { console.error('с hola@ не ушло, письмо с личного адреса: ' + err); }
  GmailApp.sendEmail(to, subj, body, opt);
  return 'личный';
}
// Проба отправки на свою рабочую почту, партнёрам ничего не уходит.
function proba_hola() {
  console.log('ушло с: ' + otpravit_('kalmykovgroup.es@gmail.com', 'Проба: письмо о заявке с hola@', 'Проверка отправки с hola@kalmykovgroup.com', { name: 'Kalmykov Group' }));
}
