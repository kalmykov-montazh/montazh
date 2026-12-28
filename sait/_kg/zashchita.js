// ЗАЩИТА (28.12.2026, Евгений: «позакрывай все дырки»). Проверка: node tools/test_zashchita.mjs
// 1) take — счётчик попыток в кэше Cloudflare, лимит KV не тратит. true — ещё можно
export async function take(id, max, ttl) {
  try {
    const c = caches.default, key = new Request('https://kalmykovgroup.com/__lim/' + encodeURIComponent(id));
    const r = await c.match(key); const n = r ? parseInt(await r.text(), 10) || 0 : 0;
    if (n >= max) return false;
    await c.put(key, new Response(String(n + 1), { headers: { 'Cache-Control': 'max-age=' + ttl } }));
  } catch (e) { /* кэша нет — пропускаем, сайт важнее */ }
  return true;
}
// 2) Адрес человека. Через сайт запрос приносит сервер NetX, настоящий адрес он кладёт первым в x-forwarded-for.
// Напрямую на kalmykovgroup.pages.dev этот заголовок может вписать кто угодно и обойти ограничение, поэтому верим ему только от NetX.
// Сменился адрес сервера NetX — дописать сюда (узнать: A-запись kalmykovgroup.com), иначе все посетители сайта будут с одним адресом
export const NETX = ['31.42.189.93'];
export function adres(request) {
  const cf = request.headers.get('cf-connecting-ip') || '', x = (request.headers.get('x-forwarded-for') || '').split(',')[0].trim();
  return !cf || NETX.includes(cf) ? x || cf : cf;
}
// 3) Владелец бота. Имя в Telegram можно освободить и занять, номер аккаунта — нет. Номер запоминаем при первом обращении (KV own:<имя>).
// Чужой с тем же именем получает пустое имя: все проверки «это Евгений» в боте для него не срабатывают
export const OWN = ['name_2016', 'kalmykov_broker'];
export async function chuzhoy(env, f) { // true — имя Евгения, а номер другой
  const n = String((f && f.username) || '').toLowerCase();
  if (!n || (!OWN.includes(n) && n !== String(env.ADMIN_USERNAME || '').toLowerCase())) return false;
  if (!env.BOT_KV) return false;
  const kv = env.BOT_KV.strict || env.BOT_KV, id = String(f.id);
  try {
    const own = await kv.get('own:' + n); if (own) return own !== id;
    const admin = n === String(env.ADMIN_USERNAME || '').toLowerCase() ? await kv.get('admin') : null;
    if (admin && Number(admin) > 0 && admin !== id) return true;
    await kv.put('own:' + n, id); return false;
  } catch (e) { return true; } // хранилище молчит — прав не даём, обычные кнопки работают
}
// 4) Пропуск к скрипту Google «Школы — заявки»: его адрес виден в открытом коде, без пропуска он заявку не примет.
// Считается из ключа бота, сам ключ по нему не узнать. Сменили ключ бота — в скрипте Google один раз запустить propusk_zanovo
// 28.12.2026: для Google-форм заявок свой пропуск ('formy'), он уезжает в поле «Откуда», скрипт «Заявки партнёров» его проверяет и стирает
export async function propusk(env, kuda = 'shkoly') {
  if (!env || !env.TG_TOKEN) return '';
  const h = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('kalmykov-' + kuda + ':' + env.TG_TOKEN));
  return [...new Uint8Array(h)].map(b => b.toString(16).padStart(2, '0')).join('');
}
// 5) Таблица без «служебных» имён: запрос /go/constructor или кнопка seg:constructor не должны находить встроенные свойства JavaScript
export const chistaya = o => Object.setPrototypeOf(o, null);
