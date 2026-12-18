// 18.12.2026 (план Pinterest, Евгений «да» 02:02): человек пришёл с пина → помним метку пина до закрытия вкладки
// и подставляем её в покупки (Stripe, client_reference_id=pin_<метка>) и в счётчик ссылок /go/ и заявок (src=pin).
(function () {
  var p = new URLSearchParams(location.search), t = '';
  if (p.get('utm_source') === 'pinterest' || p.get('src') === 'pin') {
    t = (p.get('utm_content') || 'v' + (p.get('v') || '1')).replace(/[^A-Za-z0-9_-]/g, '').slice(0, 120);
    try { sessionStorage.setItem('kg_pin', t); } catch (e) {}
  } else {
    try { t = sessionStorage.getItem('kg_pin') || ''; } catch (e) {}
  }
  if (!t) return;
  function mark(a) {
    var u;
    try { u = new URL(a.href); } catch (e) { return; }
    if (u.hostname === 'buy.stripe.com') {
      u.searchParams.set('client_reference_id', 'pin_' + t);
      u.searchParams.set('utm_source', 'pinterest');
    } else if (/(^|\.)kalmykovgroup\.com$/.test(u.hostname) && u.searchParams.has('src')) {
      u.searchParams.set('src', 'pin');
    } else return;
    a.href = u.toString();
  }
  document.addEventListener('DOMContentLoaded', function () { document.querySelectorAll('a[href]').forEach(mark); });
  document.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[href]'); if (a) mark(a); }, true);
})();
