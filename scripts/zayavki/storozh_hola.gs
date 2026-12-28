// СТОРОЖ hola@ (28.12.2026). Стоит только в «Заявки партнёров — новые сверху», запуск каждый час (ставит setup_storozh).
// Gmail принимает письмо сразу, а отказ присылает позже, поэтому сторож ищет письма-отказы от mailer-daemon.
// Раз в неделю сам шлёт пробу на рабочую почту. hola@ сломалась: ярлык «hola сломана», письма за это время уходят ещё раз с личного,
// Евгению письмо «🔴». Починили: проба прошла без отказа, ярлык снимается сам.
var KOMU = 'evgeniy030982@gmail.com', PROBA_KUDA = 'kalmykovgroup.es@gmail.com', PROBA_TEMA = 'Проверка hola@, ничего делать не нужно';
var CHAS = 3600e3, DEN = 24 * CHAS;
// отказ входа на сервер (пароль приложения отозван), а не «такого адреса нет»
var OTKAZ = /send mail as|отправлять письма как|535[ -]5|534[ -]5|username and password not accepted|misconfigured|out of date/i;

function setup_storozh() {
  ScriptApp.getProjectTriggers().forEach(function (t) { if (t.getHandlerFunction() === 'storozh_hola') ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('storozh_hola').timeBased().everyHours(1).create();
  storozh_hola();
}

function storozh_hola() {
  var P = PropertiesService.getScriptProperties(), now = Date.now(), probaAt = Number(P.getProperty('hola_proba') || 0), last = Number(P.getProperty('hola_last') || 0);
  var seen = JSON.parse(P.getProperty('hola_seen') || '[]'), slomana = !!GmailApp.getUserLabelByName(YARLYK);
  var otkaz = false, net = [];
  GmailApp.search('from:(mailer-daemon OR postmaster) newer_than:2d in:anywhere', 0, 30).forEach(function (th) {
    var msgs = th.getMessages();
    msgs.forEach(function (b) {
      if (!/mailer-daemon|postmaster/i.test(b.getFrom()) || seen.indexOf(b.getId()) >= 0) return;
      var txt = b.getSubject() + '\n' + b.getPlainBody();
      var svoi = msgs.filter(function (m) { return m.getFrom().toLowerCase().indexOf(OT) >= 0; });
      if (!svoi.length && txt.toLowerCase().indexOf(OT) < 0) return; // отказ не про hola@
      seen.push(b.getId());
      if (!OTKAZ.test(txt)) { net.push(b.getSubject() + (svoi.length ? ' | ' + svoi[0].getTo() + ' | ' + svoi[0].getSubject() : '')); return; }
      otkaz = true;
      svoi.forEach(function (m) {
        if (m.getSubject().indexOf('Проверка hola@') === 0 || m.getSubject().indexOf('Проба') === 0 || seen.indexOf(m.getId()) >= 0) return;
        var o = { name: 'Kalmykov Group' }; if (m.getCc()) o.cc = m.getCc();
        if (m.getReplyTo() && m.getReplyTo().indexOf(OT) < 0) o.replyTo = m.getReplyTo();
        GmailApp.sendEmail(m.getTo(), m.getSubject(), m.getPlainBody(), o);
        seen.push(m.getId());
      });
    });
  });
  if (GmailApp.getAliases().indexOf(OT) < 0) otkaz = true;
  P.setProperty('hola_seen', JSON.stringify(seen.slice(-60)));
  if (net.length) GmailApp.sendEmail(KOMU, '🔴 Письмо партнёру не дошло', 'Адрес получателя не принял письмо о заявке. Перешлите заявку партнёру другим способом.\n\n' + net.join('\n'));

  if (otkaz) {
    P.deleteProperty('hola_proba');
    if (!slomana) {
      GmailApp.createLabel(YARLYK);
      GmailApp.sendEmail(KOMU, '🔴 Почта hola@ перестала отправлять, нужен новый код Google',
        'Скорее всего, вы сменили пароль Google. Заявки партнёрам не теряются, пока они идут с личного адреса.\n\nЧто сделать, 3 минуты:\n' +
        '1. Откройте https://myaccount.google.com/apppasswords и создайте новый пароль приложения «Gmail hola».\n' +
        '2. В Gmail: Настройки, «Аккаунты и импорт», у адреса hola@ нажмите «Изменить», вставьте новый код из 16 букв.\n\n' +
        'Больше ничего не нужно, проверка сама вернёт отправку с hola@ в течение суток. Можно просто написать Claude: «почини hola».');
    }
    P.setProperty('hola_last', String(now));
    return 'сломана';
  }
  if (probaAt && now - probaAt > CHAS * 0.8) { // отказа на пробу нет
    P.deleteProperty('hola_proba');
    if (slomana) { GmailApp.getUserLabelByName(YARLYK).deleteLabel(); GmailApp.sendEmail(KOMU, '✅ Почта hola@ снова работает', 'Заявки партнёрам опять уходят с hola@kalmykovgroup.com'); }
    return 'работает';
  }
  if (!probaAt && now - last > (slomana ? DEN / 4 : 7 * DEN)) {
    GmailApp.sendEmail(PROBA_KUDA, PROBA_TEMA, 'Раз в неделю скрипт проверяет, что почта hola@kalmykovgroup.com отправляет письма', { from: OT, name: 'Kalmykov Group' });
    P.setProperty('hola_proba', String(now)); P.setProperty('hola_last', String(now));
    return 'проба ушла';
  }
  return 'ждём';
}
