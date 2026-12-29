// 26.12.2026 (Евгений: «везде ли правильно ведут, на тот ли язык, на ту ли экскурсию»): партнёр открывается сразу на городе статьи и на её языке.
// Короткие ссылки Radical Storage, Kiwitaxi, Welcome Pickups, GetYourGuide, Viator и Tiqets вели на общую главную, Airalo на RU/UA и Welcome на ES открывались
// по-английски, Compensair выбирал язык сам. Здесь по странице, с которой пришёл
// человек, меняем только путь в адресе назначения, партнёрские метки не трогаем. Нет страницы города у партнёра — оставляем как было.
// Все адреса ниже открыты в Chrome 26.12.2026. Новый город или язык — сначала открыть страницу партнёра, потом вписать сюда и в tools/test_kanaly.mjs
const NASH = /(^|\.)kalmykovgroup\.(com|pages\.dev)$/;
export function stranica(ref) {
  let p = ''; try { const u = new URL(ref || ''); if (NASH.test(u.hostname)) p = decodeURIComponent(u.pathname).toLowerCase(); } catch (e) {}
  if (!p) return null;
  const l = /^\/(en|es|de|nl)(\/|$)/.exec(p), lang = l ? l[1] : /(^|\/)ua(\/|\.html|$)|-ua(\.html)?$/.test(p) ? 'uk' : 'ru';
  const est = [['valencia', /valenc|valens|fallas|falyas|albufera|mascleta|maskleta|city-of-arts|ciudad-artes/], ['barcelona', /barcelon|barselon/], ['madrid', /madrid|barajas/],
    ['alicante', /alicante|alikante/], ['malaga', /malaga/]].filter(x => x[1].test(p)).map(x => x[0]);
  return { lang, gorod: est.length === 1 && !/road-trip|ruta-en-coche/.test(p) ? est[0] : 'spain' }; // два города в заголовке — вся Испания
}
const KIWI = { en: '/en', es: '/es', uk: '/ua', de: '/de', nl: '/nl' }; // русский сайт у них на другом домене, его не трогаем
const RAD = { en: '/luggage-storage/', es: '/es/consigna-equipaje/', ru: '/ru/kamery-hranenija/', uk: '/ru/kamery-hranenija/', de: '/de/gepaeckaufbewahrung/', nl: '/nl/bagageopslag/' };
const RAD_RU = { valencia: 'valensiya', barcelona: 'barselona', alicante: 'alikante' };
const GYG = { en: '/', es: '/es-es/', ru: '/ru-ru/', uk: '/uk-ua/', de: '/de-de/', nl: '/nl-nl/' }, GYG_G = { valencia: 'valencia-l49/', barcelona: 'barcelona-l45/', madrid: 'madrid-l46/' };
const VIA = { valencia: 'Valencia/d811-ttd', barcelona: 'Barcelona/d562-ttd', madrid: 'Madrid/d566-ttd', spain: 'Spain/d67-ttd' };
const YAZ = { // у этих партнёров важен только язык
  'compensair.com': { en: '/en/', es: '/es/', ru: '/ru/', uk: '/uk/' }, 'airalo.com': { ru: '/ru/spain-esim', uk: '/uk/spain-esim' },
  'economybookings.com': { en: '/en', es: '/es', ru: '/ru', uk: '/ru' }, 'getrentacar.com': { ru: '/ru', uk: '/ru' } };
const TIQ = { en: '/en/barcelona-attractions-c66342/', es: '/es/atracciones-barcelona-c66342/', ru: '/ru/barcelona-attractions-c66342/', uk: '/ru/barcelona-attractions-c66342/', de: '/de/barcelona-sehenswuerdigkeiten-c66342/', nl: '/nl/barcelona-bezienswaardigheden-attracties-c66342/' };
export function put(host, lang, gorod) {
  host = host.replace(/^www\./, '');
  if (host === 'kiwitaxi.com') return KIWI[lang] ? KIWI[lang] + '/spain' + (gorod === 'spain' ? '' : '/' + gorod) : '';
  if (host === 'radicalstorage.com') return gorod === 'spain' ? (/ru|uk/.test(lang) ? '/ru/' : '') : RAD[lang] + (/ru|uk/.test(lang) && RAD_RU[gorod] || gorod);
  if (host === 'getyourguide.es') return GYG_G[gorod] ? '/' + GYG_G[gorod] : '';
  if (host === 'getyourguide.com') return GYG_G[gorod] ? GYG[lang] + GYG_G[gorod] : lang === 'ru' || lang === 'uk' ? GYG[lang] : '';
  if (host === 'viator.com') return VIA[gorod] && /en|es/.test(lang) ? (lang === 'es' ? '/es-ES/' : '/') + VIA[gorod] : '';
  if (host === 'tiqets.com') return gorod === 'barcelona' ? TIQ[lang] : /ru|uk/.test(lang) ? '/ru/' : '';
  if (host === 'welcomepickups.com') return ({ es: '/es/', ru: '/ru/', uk: '/ru/' }[lang] || '/') + (gorod === 'spain' ? '' : gorod + '/');
  if (YAZ[host]) return YAZ[host][lang] || '';
  return '';
}
export function gorod(loc, ref) {
  const s = stranica(ref);
  if (!s) return loc;
  try {
    const u = new URL(loc), k = put(u.hostname, s.lang, s.gorod) ? '' : ['u', 'ued'].find(x => u.searchParams.get(x)) || '';
    const t = k ? new URL(u.searchParams.get(k)) : u;
    if (!/^\/(([a-z]{2}(-[a-z]{2})?\/?)?|spain-esim)$/i.test(t.pathname)) return loc; // уже точная страница
    const p = put(t.hostname, s.lang, s.gorod);
    if (!p) return loc;
    t.pathname = p;
    if (k) u.searchParams.set(k, t.toString());
    return u.toString();
  } catch (e) { return loc; }
}
