// Значок сайта на телефоне (22.11.2026). Страницы — сначала из сети, без сети — сохранённая копия.
// Короткие ссылки /go/, заявки /p/, бот /tg/ не трогаем, чтобы считались все переходы
const C = 'kg-v2';
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => c.addAll(['/', '/poezdki/', '/novosti/'])).catch(() => {})); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n !== C).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || r.mode !== 'navigate') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin || /^\/(go|p|tg|montazh|_)/.test(u.pathname)) return;
  e.respondWith(fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); } return res; })
    .catch(() => caches.match(r).then(m => m || caches.match('/'))));
});

// 30.12.2026: уведомления. Приходит пустой сигнал, текст берём у себя (/p/push). Показать что-то обязаны всегда, иначе телефон отключит уведомления
self.addEventListener('push', e => e.waitUntil((async () => {
  let m = null;
  try {
    const s = await self.registration.pushManager.getSubscription(), c = new AbortController(), t = setTimeout(() => c.abort(), 8000);
    const r = await fetch('/p/push', { method: 'POST', body: JSON.stringify({ a: 't', e: s ? s.endpoint : '' }), signal: c.signal }); clearTimeout(t);
    if (r.ok) m = await r.json();
  } catch (x) { /* нет связи — покажем общий текст */ }
  if (!m || !m.t) m = { t: 'Важная новость Испании', b: 'Откройте, чтобы прочитать', u: '/novosti/?src=push' };
  await self.registration.showNotification(m.t, { body: m.b, icon: '/icon-192.png', badge: '/badge-96.png', tag: 'kg' + (m.id || ''), data: { u: m.u } });
})()));
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const u = new URL((e.notification.data && e.notification.data.u) || '/', location.origin);
  if (u.origin !== location.origin) return;
  e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(async l => {
    for (const c of l) if ('navigate' in c) { try { await c.focus(); return await c.navigate(u.href); } catch (x) { /* откроем новое окно */ } }
    return clients.openWindow(u.href);
  }));
});
