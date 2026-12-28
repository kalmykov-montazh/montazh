// ПОЧТА С hola@ (28.12.2026). Все письма партнёрам о заявках шлёт otpravit_: с hola@kalmykovgroup.com, а если она сломана, с личного Gmail.
// hola@ — второй адрес отправителя в Gmail («Отправлять письма как»), держится на пароле приложения Google.
// Сменили пароль Google — пароль приложения пропал. Это замечает storozh_hola (storozh_hola.gs): вешает в Gmail ярлык, и письма идут с личного.
var OT = 'hola@kalmykovgroup.com', YARLYK = 'hola сломана';
function otpravit_(to, subj, body, opt) {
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
