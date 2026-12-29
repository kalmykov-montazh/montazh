/* Поиск отелей Kalmykov Group (Nuitee / LiteAPI), решение 13.12.2026.
   Адрес сайта бронирования меняется ТОЛЬКО здесь, в BASE.
   hotels.kalmykovgroup.com работает с 16.12.2026 (домен подтверждён в Nuitee, TXT _wlbl-verify.hotels в Cloudflare — не удалять)
   Параметры ссылки взяты с самого сайта бронирования: placeId (Google Place ID города), name, checkin, checkout,
   rooms, adults, occupancies (base64 от [{"adults":N,"children":[]}] на каждый номер), language, currency.
   Без placeId сайт бронирования открывает свою главную (даты и гости сохраняются, город человек вводит там). */
(function () {
  var BASE = 'https://hotels.kalmykovgroup.com';
  var CITIES = {
    valencia:   { id: 'ChIJb7Dv8ExPYA0ROR1_HwFRo7Q', name: 'Valencia',   k: ['valencia', 'valència', 'валенсия', 'валенсія'] },
    alicante:   { id: 'ChIJS6udO9o1Yg0R44ELrHKofR0', name: 'Alicante',   k: ['alicante', 'alacant', 'аликанте', 'аліканте'] },
    madrid:     { id: 'ChIJgTwKgJcpQg0RaSKMYcHeNsQ', name: 'Madrid',     k: ['madrid', 'мадрид'] },
    barcelona:  { id: 'ChIJ5TCOcRaYpBIRCmZHTz37sEQ', name: 'Barcelona',  k: ['barcelona', 'барселона'] },
    malaga:     { id: 'ChIJLSHbT8RZcg0RzzLKyZLcJWA', name: 'Málaga',     k: ['malaga', 'málaga', 'малага'] },
    sevilla:    { id: 'ChIJkWK-FBFsEg0RSFb-HGIY8DQ', name: 'Sevilla',    k: ['sevilla', 'seville', 'севилья', 'севілья'] },
    benidorm:   { id: 'ChIJw3UlptwEYg0RtW7yDwypnyE', name: 'Benidorm',   k: ['benidorm', 'бенидорм', 'бенідорм'] },
    torrevieja: { id: 'ChIJefwPcjiqYw0Rxp0i8ge5INI', name: 'Torrevieja', k: ['torrevieja', 'торревьеха', 'торрев\'єха', 'торревєха'] }
  };
  var lang = (document.documentElement.lang || 'ru').slice(0, 2);
  var LANG = { ru: 'ru', uk: 'uk', ua: 'uk', en: 'en', es: 'es' }[lang] || 'ru';

  function norm(s) { return String(s || '').toLowerCase().replace(/[,.].*$/, '').trim(); }
  function findCity(q) {
    q = norm(q); if (!q) return null;
    for (var key in CITIES) { if (key === q || CITIES[key].k.indexOf(q) > -1) return CITIES[key]; }
    return null;
  }
  function iso(d) { return d.toISOString().slice(0, 10); }
  function addDays(s, n) { var d = new Date(s + 'T12:00:00'); d.setDate(d.getDate() + n); return iso(d); }
  function occ(adults, rooms) {
    var arr = [], left = adults;
    for (var i = 0; i < rooms; i++) { var a = Math.max(1, Math.round(left / (rooms - i))); arr.push({ adults: a, children: [] }); left -= a; }
    return btoa(JSON.stringify(arr));
  }
  function url(city, d1, d2, adults, rooms) {
    var p = new URLSearchParams();
    if (city) {
      p.set('placeId', city.id); p.set('name', city.name);
      p.set('checkin', d1); p.set('checkout', d2);
      p.set('rooms', rooms); p.set('adults', adults); p.set('occupancies', occ(adults, rooms));
    }
    p.set('language', LANG); p.set('currency', 'EUR');
    return BASE + (city ? '/hotels?' : '/?') + p.toString();
  }
  function track(what) { try { if (window.kgEvent) window.kgEvent('hotels', what); } catch (e) {} }

  var today = new Date();
  // 29.12.2026: на украинской странице подсказки городов были по-русски (value у option при переводе не трогаем)
  if (LANG === 'uk') document.querySelectorAll('#kgh-cities option').forEach(function (o) {
    o.value = { 'Валенсия': 'Валенсія', 'Аликанте': 'Аліканте', 'Севилья': 'Севілья', 'Бенидорм': 'Бенідорм', 'Торревьеха': "Торрев'єха" }[o.value] || o.value;
  });
  document.querySelectorAll('form[data-kgh]').forEach(function (f) {
    var d1 = f.querySelector('[name=d1]'), d2 = f.querySelector('[name=d2]');
    var start = new Date(today); start.setDate(start.getDate() + 14);
    d1.min = iso(today); d2.min = iso(today);
    if (!d1.value) d1.value = iso(start);
    if (!d2.value) d2.value = addDays(d1.value, 2);
    d1.addEventListener('change', function () { if (!d2.value || d2.value <= d1.value) d2.value = addDays(d1.value, 2); d2.min = addDays(d1.value, 1); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var g = (f.querySelector('[name=g]').value || '2-1').split('-');
      // 29.12.2026: поле города пустое — ищем город из серой подсказки (Валенсия) и вписываем его, чтобы человек видел, что ищем
      var q = f.querySelector('[name=q]');
      if (!q.value.trim()) q.value = q.placeholder;
      var c = findCity(q.value);
      if (d2.value <= d1.value) d2.value = addDays(d1.value, 1);
      track(c ? 'search-' + norm(c.name) : 'search-other');
      window.open(url(c, d1.value, d2.value, +g[0], +g[1]), '_blank', 'noopener');
    });
  });
  // Кнопка «Авиабилеты Kalmykov Group» (LiteAPI Flights, 14.12.2026): вылет из Валенсии, туда и обратно, язык страницы
  document.querySelectorAll('a[data-kgf]').forEach(function (a) {
    var p = new URLSearchParams({ language: LANG, currency: 'EUR', adults: '1', tripType: 'round-trip', outOrigin: 'VLC', outOriginName: 'Valencia' });
    a.href = BASE + '/flights?' + p.toString();
    a.addEventListener('click', function () { track('flights'); });
  });
  // Карточки «Жильё на первые недели»: город + 14 ночей от даты заезда в форме
  document.querySelectorAll('[data-kgh-city]').forEach(function (a) {
    var c = CITIES[a.getAttribute('data-kgh-city')]; if (!c) return;
    function build() {
      var f = document.querySelector('form[data-kgh]');
      var d1 = (f && f.querySelector('[name=d1]').value) || addDays(iso(today), 14);
      a.href = url(c, d1, addDays(d1, 14), 2, 1);
    }
    build();
    a.addEventListener('mousedown', build); a.addEventListener('touchstart', build, { passive: true });
    a.addEventListener('click', function () { track('stay-' + norm(c.name)); });
  });
})();
