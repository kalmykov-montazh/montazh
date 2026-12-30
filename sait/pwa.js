// Значок Kalmykov Group на телефоне (22.11.2026): регистрируем sw.js и со 2-го визита мягко предлагаем поставить значок. 30.12.2026: уведомления (sait/_kg/push.js) и страница /prilozhenie/
(function () {
  // Пометка «Реклама…» от Travelpayouts — мелко и аккуратно, над нижними кнопками
  try { var st = document.createElement('style'); st.textContent = '.tp-advertiser-info{font:11px/1.45 system-ui,sans-serif!important;color:#8b8f94!important;opacity:.75;text-align:center;max-width:760px;margin:0 auto!important;padding:10px 16px 96px!important}.tp-advertiser-info div{font-size:11px!important}'; document.head.appendChild(st); } catch (e) {}
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(function () {});
  var ua = navigator.userAgent || '', UK = /^\/ua(\/|$)|\/ua(\/|\.html|$)/.test(location.pathname), D = document;
  var standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  var page = /^\/prilozhenie(\/|$)/.test(location.pathname); // там свои кнопки, плашки не нужны
  var RU = D.documentElement.lang === 'ru' || D.documentElement.lang === 'uk'; // уведомления пока на русском и украинском
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  // 30.12.2026: уведомления. kgPush.ok — телефон умеет, on() — включить (только по нажатию), off(), state() → on | off | denied | no
  var P = window.kgPush = {
    ok: 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window,
    sub: function () { return navigator.serviceWorker.ready.then(function (r) { return r.pushManager.getSubscription(); }); },
    state: function () { if (!P.ok) return Promise.resolve('no'); if (Notification.permission === 'denied') return Promise.resolve('denied'); return P.sub().then(function (s) { return s ? 'on' : 'off'; }); },
    send: function (a, e) { return fetch('/p/push', { method: 'POST', body: JSON.stringify({ a: a, e: e, l: UK ? 'uk' : 'ru' }) }); },
    on: function () {
      return Notification.requestPermission().then(function (x) {
        if (x !== 'granted') return x === 'denied' ? 'denied' : 'off';
        return Promise.all([navigator.serviceWorker.ready, fetch('/p/push').then(function (r) { return r.json(); })]).then(function (v) {
          var k = atob(v[1].k.replace(/-/g, '+').replace(/_/g, '/')), b = new Uint8Array(k.length); for (var i = 0; i < k.length; i++) b[i] = k.charCodeAt(i);
          return v[0].pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b });
        }).then(function (s) { return P.send('on', s.endpoint).then(function (r) { if (r.ok) return 'on'; return s.unsubscribe().then(function () { throw new Error('server ' + r.status); }); }); });
      });
    },
    off: function () { return P.sub().then(function (s) { if (!s) return 'off'; return P.send('off', s.endpoint).catch(function () {}).then(function () { return s.unsubscribe(); }).then(function () { return 'off'; }); }); }
  };
  // Кнопку «Установить» браузер даёт один раз, запоминаем её и для страницы /prilozhenie/
  addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); window.kgBip = e; dispatchEvent(new Event('kgbip')); });
  if (page) return;
  var off = +get('kg_pwa_off') || 0;
  function show(text, btn, fn, key) {
    if (D.getElementById('kg-pwa')) return;
    var d = D.createElement('div'); d.id = 'kg-pwa';
    d.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;max-width:520px;margin:0 auto;background:#0a0a0d;color:#fff;border:2px solid #C9A24B;border-radius:14px;padding:12px 14px;font:15px/1.4 system-ui,sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.35);display:flex;gap:10px;align-items:center';
    d.innerHTML = '<img src="/icon-192.png" alt="" width="40" height="40" style="border-radius:9px;flex:none"><div style="flex:1">' + text + '</div>' +
      '<button id="kg-pwa-ok" style="flex:none;background:#C9A24B;color:#0a0a0d;border:0;border-radius:10px;padding:9px 12px;font-weight:700;font-size:14px">' + btn + '</button>' +
      '<button id="kg-pwa-x" aria-label="' + (UK ? 'Закрити' : 'Закрыть') + '" style="flex:none;background:none;border:0;color:#aaa;font-size:22px;line-height:1;padding:4px">×</button>';
    D.body.appendChild(d);
    D.getElementById('kg-pwa-x').onclick = function () { set(key, Date.now()); d.remove(); };
    D.getElementById('kg-pwa-ok').onclick = function () { set(key, Date.now()); fn(d); };
  }
  if (standalone) { // открыли со значка: один раз предлагаем уведомления, отказался — спросим через 30 дней
    if (!RU || !P.ok || Notification.permission !== 'default' || Date.now() - (+get('kg_push_off') || 0) < 30 * 864e5) return;
    setTimeout(function () { show(UK ? '<b>Надсилати важливі новини Іспанії?</b><br>1–2 рази на тиждень, вимкнути можна будь-коли' : '<b>Присылать важные новости Испании?</b><br>1–2 раза в неделю, выключить можно в любой момент', UK ? 'Так' : 'Да', function (d) { P.on().catch(function () {}).then(function () { d.remove(); }); }, 'kg_push_off'); }, 4000);
    return;
  }
  var n = (+get('kg_visits') || 0) + 1; set('kg_visits', n);
  if (n < 2 || Date.now() - off < 14 * 864e5) return;
  var inApp = /FBAN|FBAV|Instagram|Line\/|TikTok|Telegram/i.test(ua);
  var ios = /iPhone|iPad|iPod/.test(ua) && !inApp;
  function plashka() {
    show('<b>Kalmykov Group ' + (/Android|iPhone|iPad|Mobi/i.test(ua) ? 'на телефоне' : 'на рабочем столе') + '</b><br>Билеты, отели, авто и новости Испании — в один клик', 'Поставить', function (d) { var e = window.kgBip; d.remove(); if (e) { window.kgBip = null; e.prompt(); } }, 'kg_pwa_off');
  }
  if (!RU) return; // на английских и испанских страницах русскую плашку не показываем
  addEventListener('kgbip', function () { setTimeout(plashka, 8000); });
  if (ios) setTimeout(function () { show(UK ? '<b>Kalmykov Group на телефоні</b><br>Значок на екрані, як у застосунку' : '<b>Kalmykov Group на телефоне</b><br>Значок на экране, как у приложения', UK ? 'Як поставити' : 'Как поставить', function () { location.href = '/prilozhenie/' + (UK ? 'ua' : ''); }, 'kg_pwa_off'); }, 8000);
})();

/* 28.11.2026: новогоднее оформление (гирлянда, шары, снег) — грузится только когда включён праздник ny */
(function(){if(document.body&&document.body.classList.contains("fest2-ny")){var s=document.createElement("script");s.src="/prazdniki/ny.js?v=5";document.body.appendChild(s)}})();
