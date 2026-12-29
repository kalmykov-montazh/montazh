/* Поиск отелей Kalmykov Group (Nuitee / LiteAPI), решение 13.12.2026.
   Адрес сайта бронирования меняется ТОЛЬКО здесь, в BASE.
   hotels.kalmykovgroup.com работает с 16.12.2026 (домен подтверждён в Nuitee, TXT _wlbl-verify.hotels в Cloudflare — не удалять)
   Параметры ссылки взяты с самого сайта бронирования: placeId (Google Place ID города), name, checkin, checkout,
   rooms, adults, occupancies (base64 от [{"adults":N,"children":[]}] на каждый номер), language, currency.
   Без placeId сайт бронирования открывает свою главную (даты и гости сохраняются, город человек вводит там). */
(function () {
  var BASE = 'https://hotels.kalmykovgroup.com';
  // t: как город пишется на русской, украинской, английской и испанской странице (это же список подсказок), k: другие написания.
  // Новый город: код (placeId) взять из подсказок поиска на сайте бронирования, 32 города добавлены 29.12.2026
  var CITIES = {
    valencia: { id: "ChIJb7Dv8ExPYA0ROR1_HwFRo7Q", name: "Valencia", t: ["Валенсия", "Валенсія", "Valencia", "Valencia"], k: ["valència"] },
    alicante: { id: "ChIJS6udO9o1Yg0R44ELrHKofR0", name: "Alicante", t: ["Аликанте", "Аліканте", "Alicante", "Alicante"], k: ["alacant"] },
    madrid: { id: "ChIJgTwKgJcpQg0RaSKMYcHeNsQ", name: "Madrid", t: ["Мадрид", "Мадрид", "Madrid", "Madrid"], k: [] },
    barcelona: { id: "ChIJ5TCOcRaYpBIRCmZHTz37sEQ", name: "Barcelona", t: ["Барселона", "Барселона", "Barcelona", "Barcelona"], k: [] },
    malaga: { id: "ChIJLSHbT8RZcg0RzzLKyZLcJWA", name: "Málaga", t: ["Малага", "Малага", "Malaga", "Málaga"], k: [] },
    sevilla: { id: "ChIJkWK-FBFsEg0RSFb-HGIY8DQ", name: "Sevilla", t: ["Севилья", "Севілья", "Seville", "Sevilla"], k: ["севилия"] },
    benidorm: { id: "ChIJw3UlptwEYg0RtW7yDwypnyE", name: "Benidorm", t: ["Бенидорм", "Бенідорм", "Benidorm", "Benidorm"], k: [] },
    torrevieja: { id: "ChIJefwPcjiqYw0Rxp0i8ge5INI", name: "Torrevieja", t: ["Торревьеха", "Торрев'єха", "Torrevieja", "Torrevieja"], k: ["торревєха", "торревиеха"] },
    gandia: { id: "ChIJ27xZLTToYQ0RcWdI1pBvHoQ", name: "Gandia", t: ["Гандия", "Гандія", "Gandia", "Gandía"], k: [] },
    denia: { id: "ChIJQdP7bSIbnhIRNOHxr3jX84Y", name: "Dénia", t: ["Дения", "Денія", "Denia", "Dénia"], k: [] },
    javea: { id: "ChIJHYtq6JkPnhIR5z1e-Vt-fmw", name: "Jávea", t: ["Хавея", "Хавея", "Javea", "Jávea"], k: ["xabia", "хавеа"] },
    calpe: { id: "ChIJuaWi6C_-nRIRc0dVDVMq04s", name: "Calpe", t: ["Кальпе", "Кальпе", "Calpe", "Calpe"], k: ["calp", "кальп"] },
    altea: { id: "ChIJ-XCjnREBYg0RoMK4zthJFNM", name: "Altea", t: ["Альтеа", "Альтеа", "Altea", "Altea"], k: ["алтеа", "альтея"] },
    cullera: { id: "ChIJ84C255HIYQ0RxCZqnTOkZnk", name: "Cullera", t: ["Кульера", "Кульєра", "Cullera", "Cullera"], k: ["кулера", "кульера"] },
    peniscola: { id: "ChIJpUri3pBGoBIRmZO3ODGuNY4", name: "Peñíscola", t: ["Пеньискола", "Пеньїскола", "Peniscola", "Peñíscola"], k: ["пенискола", "пеньискола", "peñiscola"] },
    castellon: { id: "ChIJl8EruCv-Xw0RSU_G4Usgib8", name: "Castellón de la Plana", t: ["Кастельон", "Кастельйон", "Castellon", "Castellón"], k: ["castello", "кастелион"] },
    santapola: { id: "ChIJDQbxhFFMYg0R7Yg3oQj29Qw", name: "Santa Pola", t: ["Санта-Пола", "Санта-Пола", "Santa Pola", "Santa Pola"], k: [] },
    elche: { id: "ChIJo1fOTiy0Yw0R3STna3zepdk", name: "Elche", t: ["Эльче", "Ельче", "Elche", "Elche"], k: ["elx"] },
    murcia: { id: "ChIJf4yS1fiBYw0RmqvEOJsSJ9Y", name: "Murcia", t: ["Мурсия", "Мурсія", "Murcia", "Murcia"], k: [] },
    cartagena: { id: "ChIJbbU6pCJCYw0R__n2_s6Q10c", name: "Cartagena", t: ["Картахена", "Картахена", "Cartagena", "Cartagena"], k: [] },
    granada: { id: "ChIJfcIyLeb8cQ0Rcg1g0533WJI", name: "Granada", t: ["Гранада", "Гранада", "Granada", "Granada"], k: [] },
    cordoba: { id: "ChIJ7wpe-SbfbA0Rw1aEEOjS8U0", name: "Córdoba", t: ["Кордова", "Кордова", "Cordoba", "Córdoba"], k: ["кордоба"] },
    cadiz: { id: "ChIJDyTsJFfSDQ0RADugjP1jBAQ", name: "Cádiz", t: ["Кадис", "Кадіс", "Cadiz", "Cádiz"], k: [] },
    marbella: { id: "ChIJ36tNkAnYcg0Rq-y1B7mdbA4", name: "Marbella", t: ["Марбелья", "Марбелья", "Marbella", "Marbella"], k: ["марбея", "марбелла"] },
    torremolinos: { id: "ChIJq9tli437cg0RSLm_ruiL1Cw", name: "Torremolinos", t: ["Торремолинос", "Торремолінос", "Torremolinos", "Torremolinos"], k: [] },
    fuengirola: { id: "ChIJI_ovED7icg0R9GIZm1HcWCA", name: "Fuengirola", t: ["Фуэнхирола", "Фуенхірола", "Fuengirola", "Fuengirola"], k: ["фуенхирола"] },
    zaragoza: { id: "ChIJkY5hXt0UWQ0RqImEFfET30k", name: "Zaragoza", t: ["Сарагоса", "Сарагоса", "Zaragoza", "Zaragoza"], k: ["saragossa"] },
    toledo: { id: "ChIJ8f21C60Lag0R_q11auhbf8Y", name: "Toledo", t: ["Толедо", "Толедо", "Toledo", "Toledo"], k: [] },
    bilbao: { id: "ChIJuYlLZidOTg0RRaaVHsSsNGU", name: "Bilbao", t: ["Бильбао", "Більбао", "Bilbao", "Bilbao"], k: [] },
    santander: { id: "ChIJce5riq5JSQ0RlrqCFoDcfNI", name: "Santander", t: ["Сантандер", "Сантандер", "Santander", "Santander"], k: [] },
    sansebastian: { id: "ChIJFf5oO_6vUQ0RSUaGlFnFPuQ", name: "San Sebastián", t: ["Сан-Себастьян", "Сан-Себастьян", "San Sebastian", "San Sebastián"], k: ["donostia"] },
    tarragona: { id: "ChIJWfHd09v8oxIRsqOHE6dpBZI", name: "Tarragona", t: ["Таррагона", "Таррагона", "Tarragona", "Tarragona"], k: ["тарагона"] },
    salou: { id: "ChIJYZIF-CZaoRIR5TujM2YyfA0", name: "Salou", t: ["Салоу", "Салоу", "Salou", "Salou"], k: [] },
    sitges: { id: "ChIJ-wiyIEeAoxIR-cgHKfvxYXA", name: "Sitges", t: ["Ситжес", "Сітжес", "Sitges", "Sitges"], k: ["ситхес"] },
    girona: { id: "ChIJq_3ImCfnuhIRb2oppbZFOK8", name: "Girona", t: ["Жирона", "Жирона", "Girona", "Girona"], k: ["gerona", "хирона"] },
    lloret: { id: "ChIJWXoHhwcXuxIReIzmpj3vc5I", name: "Lloret de Mar", t: ["Льорет-де-Мар", "Льорет-де-Мар", "Lloret de Mar", "Lloret de Mar"], k: ["ллорет де мар"] },
    palma: { id: "ChIJV8caxlmSlxIRxljQwwZUDcQ", name: "Palma", t: ["Пальма, Майорка", "Пальма, Майорка", "Palma, Mallorca", "Palma, Mallorca"], k: ["майорка", "мальорка", "mallorca", "majorca", "palma de mallorca", "пальма де майорка"] },
    ibiza: { id: "ChIJhRmdbbxGmRIRiPpXk_IayrY", name: "Ibiza", t: ["Ибица", "Ібіца", "Ibiza", "Ibiza"], k: ["eivissa"] },
    adeje: { id: "ChIJyzjzHlqXagwRn04E1XuMjLo", name: "Costa Adeje", t: ["Коста-Адехе, Тенерифе", "Коста-Адехе, Тенерифе", "Costa Adeje, Tenerife", "Costa Adeje, Tenerife"], k: ["тенерифе", "tenerife", "adeje", "адехе"] },
    laspalmas: { id: "ChIJ0ZfAkQ6VQAwRZbo4U6y1Nqs", name: "Las Palmas de Gran Canaria", t: ["Лас-Пальмас, Гран-Канария", "Лас-Пальмас, Гран-Канарія", "Las Palmas, Gran Canaria", "Las Palmas, Gran Canaria"], k: ["гран канария", "gran canaria"] }
  };
  var lang = (document.documentElement.lang || 'ru').slice(0, 2);
  var LANG = { ru: 'ru', uk: 'uk', ua: 'uk', en: 'en', es: 'es' }[lang] || 'ru';

  // регистр, ударения (Málaga = Malaga), дефисы и апострофы не важны; после запятой отбрасываем («Валенсия, Испания»)
  function norm(s) {
    return String(s || '').toLowerCase().replace(/[,.(].*$/, '').normalize('NFD').replace(/[\u0300-\u036f'’ʼ`]/g, '').replace(/[-–\s]+/g, ' ').trim();
  }
  function findCity(q) {
    q = norm(q); if (!q) return null;
    var part = null, key, i, w;
    for (key in CITIES) {
      w = [key, CITIES[key].name].concat(CITIES[key].t, CITIES[key].k).map(norm);
      if (w.indexOf(q) > -1) return CITIES[key];
      // начало слова от 4 букв («Барсел») берём, только если подходит один город
      if (q.length > 3) for (i = 0; i < w.length; i++) if (w[i].indexOf(q) === 0) { part = part && part !== CITIES[key] ? false : (part === false ? false : CITIES[key]); break; }
    }
    return part || null;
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
  // Подсказки городов на языке страницы, список один: CITIES выше
  var LI = { ru: 0, uk: 1, en: 2, es: 3 }[LANG];
  document.querySelectorAll('#kgh-cities').forEach(function (dl) {
    dl.textContent = '';
    for (var key in CITIES) { var o = document.createElement('option'); o.value = CITIES[key].t[LI]; dl.appendChild(o); }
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
