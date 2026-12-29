import { gorod } from '../../../_kg/goroda.js'; // 26.12.2026: город и язык статьи
import { bump } from '../../../_kg/count.js'; // 29.12.2026: считаем живых людей, кабинет Travelpayouts страну и людей не различает (клик создаёт наш сервер)
import { bezKlika, zapomnit } from '../../../_kg/tp-limit.js'; // 24.12.2026: роботы и проверки не создают клики в Travelpayouts
// /go/tp/<поддомен>/<код>?erid=… — партнёрские ссылки Travelpayouts без домена tpk.ro (10.12.2026).
// Зачем: антивирус Avast (и AVG) внёс короткий домен Travelpayouts *.tpk.ro в чёрный список — у посетителей
// с этим антивирусом кнопки «Отели», «Трансфер», eSIM и др. открывали страницу блокировки, и мы теряли переходы.
// Здесь сервер сам открывает короткую ссылку, берёт адрес, куда она ведёт (полная ссылка tp.media/r?… с нашим
// marker 809770 и проектом), и отправляет человека туда. Клик и бронь засчитываются Travelpayouts как обычно.
// Новый клик создаём не на каждый заход, правила — sait/_kg/tp-limit.js. Если что-то пошло не так — ведём на исходную короткую ссылку.
// 29.12.2026: в адрес акционных ссылок Booking была вписана чужая метка label=sp_mp_late_escape, она вытесняла нашу (aid и label с 809770).
// Сделаны новые ссылки на чистый адрес dealspage, старые коды ведут на них. Партнёрскую ссылку делать только с адреса без ?label=, ?aid=, ?campaign_id=
export const ZAMENA = Object.assign(Object.create(null), { GqE9VXhx: 'HGflL3En', vxhWYW6W: 'an89zfmG' });
export async function onRequestGet({ params, request, env, waitUntil }) {
  const p = Array.isArray(params.path) ? params.path : String(params.path || '').split('/');
  const sub = (p[0] || '').toLowerCase(), code = ZAMENA[p[1]] || p[1] || '';
  if (!(sub === '_' || /^[a-z0-9-]{1,40}$/.test(sub)) || !/^[A-Za-z0-9]{3,24}$/.test(code)) return new Response('Not found', { status: 404 });
  if (env && waitUntil && sub !== '_') waitUntil(bump(env, request, ['go:tp-' + sub])); // видно в боте, /stat
  const erid = new URL(request.url).searchParams.get('erid') || '';
  const short = `https://${sub === '_' ? '' : sub + '.'}tpk.ro/${code}` + (/^[A-Za-z0-9]{4,30}$/.test(erid) ? `?erid=${erid}` : '');
  const link = sub + '/' + code; // без erid: иначе робот обойдёт предел, меняя его в адресе
  const rt = sub === 'aviasales' ? new URL(request.url).searchParams.get('r') || '' : '';
  const ref = request.headers.get('Referer');
  const kuda = l => go(espanol(gorod(strana(flight(l, rt)), ref), code, ref));
  const gotov = await bezKlika(request, link);
  if (gotov) return kuda(gotov);
  let loc = '', url = short;
  try {
    for (let i = 0; i < 3; i++) {
      const r = await fetch(url, { redirect: 'manual', headers: { 'User-Agent': request.headers.get('User-Agent') || 'Mozilla/5.0' } });
      const l = r.headers.get('Location');
      if (!l) break;
      url = new URL(l, url).toString();
      if (!/(^|\.)tpk\.ro$/i.test(new URL(url).hostname)) { loc = url; break; }
    }
  } catch (e) { /* ниже — запасной вариант */ }
  if (!loc) return go(short);
  await zapomnit(request, link, loc);
  return kuda(loc);
}

// 20.12.2026: вместо главной Aviasales — поиск рейса (r=VLC1401ROM1). Меняем только путь в адресе назначения u, партнёрские метки не трогаем
function flight(loc, rt) {
  if (!/^[A-Z]{3}\d{4}[A-Z]{3}1$/.test(rt)) return loc;
  try {
    const u = new URL(loc), direct = /(^|\.)aviasales\.[a-z]+$/.test(u.hostname);
    const t = direct ? u : new URL(u.searchParams.get('u') || 'x:');
    if (!/(^|\.)aviasales\.[a-z]+$/.test(t.hostname)) return loc;
    t.pathname = '/search/' + rt;
    if (!direct) u.searchParams.set('u', t.toString());
    return u.toString();
  } catch (e) { return loc; }
}

// 24.12.2026: у Sputnik8 страницы «вся Испания» больше нет (404), ведём на Валенсию. Меняем только путь в адресе назначения u
export function strana(loc) {
  try {
    const u = new URL(loc), direct = /(^|\.)sputnik8\.com$/.test(u.hostname);
    const t = direct ? u : new URL(u.searchParams.get('u') || 'x:');
    if (!/(^|\.)sputnik8\.com$/.test(t.hostname) || !/^\/ru\/spain\/?$/.test(t.pathname)) return loc;
    t.pathname = '/ru/valencia';
    if (!direct) u.searchParams.set('u', t.toString());
    return u.toString();
  } catch (e) { return loc; }
}

// 24.12.2026: короткие ссылки испанских страниц открывали английский сайт, хотя у партнёра есть испанский. Меняем только путь, метки не трогаем
// 24.12.2026 вечер: laKWgO1o (Yesim −20%, испанские страницы) тоже на испанский; общие ссылки RU/UA — по странице, с которой пришли: Yesim /ru/ или /uk/, Kiwitaxi украинский /ua (русский у него на другом домене, kiwitaxi.ru, не трогаем)
const ES = { '4SiOYekY': ['kiwitaxi.com', '/es'], yAGmI4AL: ['yesim.app', '/es/'], laKWgO1o: ['yesim.tech', '/es/'] };
const RUUA = { PINKVK34: ['yesim.app', { ru: '/ru/', uk: '/uk/' }], MxN3zjHJ: ['kiwitaxi.com', { uk: '/ua' }] };
export const uaStranica = ref => { try { const u = new URL(ref || ''); return /(^|\.)kalmykovgroup\.(com|pages\.dev)$/.test(u.hostname) && /(^|\/)ua(\/|\.html|$)|-ua(\.html)?$/.test(u.pathname); } catch (e) { return false; } };
export function espanol(loc, code, ref = '') {
  const r = RUUA[code], p = r && r[1][uaStranica(ref) ? 'uk' : 'ru'], para = ES[code] || (p && [r[0], p]);
  if (!para) return loc;
  try {
    const [host, path] = para, nash = h => h.replace(/^www\./, '') === host;
    const u = new URL(loc), direct = nash(u.hostname);
    const t = direct ? u : new URL(u.searchParams.get('u') || 'x:');
    if (!nash(t.hostname) || t.pathname !== '/') return loc;
    t.pathname = path;
    if (!direct) u.searchParams.set('u', t.toString());
    return u.toString();
  } catch (e) { return loc; }
}

function go(loc) {
  return new Response(null, { status: 302, headers: { Location: loc, 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' } });
}
