// Оплата платных гайдов через Stripe (04.12.2026).
// Как работает: бот даёт кнопку «Оплатить» — ссылка Stripe с client_reference_id=tg<id человека>.
// После оплаты Stripe шлёт сюда событие checkout.session.completed, бот сам присылает человеку PDF
// (файл хранится в Telegram, его file_id лежит в KV под ключом pf:<гайд>; на сайт и в GitHub PDF не кладём — репозиторий открытый).
// Адрес для Stripe: https://kalmykovgroup.pages.dev/tg/stripe (напрямую в Cloudflare, без NetX).
// Переменная в Cloudflare: STRIPE_WHSEC — секрет подписи вебхука из Stripe (вносит Евгений).
import { PAID, sendPaid } from '../../_kg/paid.js';

async function tg(env, method, body) {
  const r = await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${method}`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body),
  });
  return r.json();
}

async function hmacHex(secret, msg) {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(msg));
  return [...new Uint8Array(sig)].map(b => b.toString(16).padStart(2, '0')).join('');
}

async function verify(env, raw, header) {
  if (!env.STRIPE_WHSEC || !header) return false;
  const parts = Object.fromEntries(header.split(',').map(p => p.split('=')).filter(p => p.length === 2 && p[0] === 't'));
  const v1 = header.split(',').filter(p => p.startsWith('v1=')).map(p => p.slice(3));
  const t = parts.t;
  if (!t || !v1.length || Math.abs(Date.now() / 1000 - Number(t)) > 600) return false;
  const exp = await hmacHex(env.STRIPE_WHSEC, `${t}.${raw}`);
  return v1.includes(exp);
}

export async function onRequestPost({ request, env }) {
  const raw = await request.text();
  if (!(await verify(env, raw, request.headers.get('stripe-signature')))) return new Response('bad signature', { status: 400 });
  const ev = JSON.parse(raw);
  if (ev.type !== 'checkout.session.completed' && ev.type !== 'checkout.session.async_payment_succeeded') return new Response('skip');
  const s = ev.data.object;
  if (s.payment_status !== 'paid' && s.payment_status !== 'no_payment_required') return new Response('not paid yet');
  // Один и тот же платёж — только один раз
  if (await env.BOT_KV.get('sale:' + s.id)) return new Response('dup');
  const key = Object.keys(PAID).find(k => PAID[k].plink === s.payment_link) || 'arenda';
  const ref = String(s.client_reference_id || '');
  const tgId = /^tg\d+$/.test(ref) ? ref.slice(2) : '';
  const sum = ((s.amount_total || 0) / 100).toFixed(2).replace('.', ',') + ' €';
  const cd = s.customer_details || {};
  let sent = false;
  if (tgId) sent = await sendPaid(env, tgId, key);
  await env.BOT_KV.put('sale:' + s.id, JSON.stringify({ key, tg: tgId, sum, email: cd.email || '', name: cd.name || '', at: new Date().toISOString(), sent }));
  if (tgId) {
    const u = (await env.BOT_KV.get('u:' + tgId, 'json')) || { id: tgId, guides: [] };
    u.bought = Array.from(new Set([...(u.bought || []), key, ...(PAID[key].parts || [])]));
    u.bt = Object.assign(u.bt || {}, { [key]: Date.now() }); // 11.12.2026: когда купил — через 3 дня бот спросит, пригодился ли гайд
    await env.BOT_KV.put('u:' + tgId, JSON.stringify(u));
  }
  const admin = await env.BOT_KV.get('admin');
  if (admin) await tg(env, 'sendMessage', {
    chat_id: admin,
    text: `💶 Продажа: ${PAID[key].title}, ${sum}\nПокупатель: ${cd.name || '—'}, ${cd.email || '—'}\n` +
      (PAID[key].web ? '✅ Покупка на сайте: PDF скачивается со страницы после оплаты' : tgId ? (sent ? '✅ Гайд ушёл ему в бот' : '🔴 НЕ ОТПРАВЛЕНО: гайд в бот не ушёл (нет файла в боте или человек закрыл бот) — отправьте вручную') : '🔴 Купил не через бота — пришлите гайд вручную на почту'),
  });
  return new Response('ok');
}
