// /dl — страница скачивания платного гайда после оплаты на сайте (06.12.2026).
// Stripe после оплаты возвращает сюда: /dl?l=es|en&s=<id сессии оплаты>.
// Вебхук (functions/tg/stripe.js) записывает продажу в KV sale:<id>. Если запись есть и гайд «web» — отдаём PDF.
// Сам PDF лежит в Telegram (file_id в KV pf:<ключ>), на сайт и в GitHub не кладём.
import { PAID } from '../_kg/paid.js';

const TXT = {
  es: { t: 'Tu guía', wait: 'Estamos confirmando el pago. Esta página se actualiza sola en unos segundos…',
        ok: '¡Pago recibido! Tu guía está lista.', btn: 'Descargar PDF', keep: 'Guarda el archivo en tu móvil u ordenador. Puedes volver a esta página y descargarlo de nuevo.',
        second: '🎁 Código para tu segunda guía con un 50 % de descuento: <b>' + 'VTOROY50' + '</b>. Introdúcelo al pagar cualquier otra de nuestras guías.',
        late: 'El pago todavía no aparece. Si ya pagaste, escríbenos por WhatsApp y te enviamos la guía al momento:', bad: 'Enlace no válido.' },
  en: { t: 'Your guide', wait: 'Confirming your payment. This page refreshes by itself in a few seconds…',
        ok: 'Payment received! Your guide is ready.', btn: 'Download PDF', keep: 'Save the file to your phone or computer. You can come back to this page and download it again.',
        second: '🎁 Code for your second guide at 50 % off: <b>' + 'VTOROY50' + '</b>. Enter it at checkout for any of our other guides.',
        late: 'We can’t see the payment yet. If you have paid, message us on WhatsApp and we’ll send the guide straight away:', bad: 'Invalid link.' },
};

function page(L, body, refresh) {
  return new Response(`<!doctype html><html lang="${L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">${refresh ? '<meta http-equiv="refresh" content="4">' : ''}<title>${TXT[L].t} · Kalmykov Group</title>
<style>body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#0f2a44;color:#fff;display:flex;min-height:100vh;align-items:center;justify-content:center;padding:24px;box-sizing:border-box}
.c{max-width:460px;text-align:center}.k{letter-spacing:3px;color:#d9b45a;font-weight:800;font-size:13px}h1{font-size:24px;margin:18px 0}
a.b{display:inline-block;background:#d9b45a;color:#0f2a44;font-weight:800;padding:14px 28px;border-radius:10px;text-decoration:none;margin:14px 0}p{color:#cfd8e3;line-height:1.5}a{color:#d9b45a}</style></head>
<body><div class="c"><div class="k">KALMYKOV GROUP</div>${body}</div></body></html>`, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
}

export async function onRequestGet({ request, env }) {
  const u = new URL(request.url);
  const L = u.searchParams.get('l') === 'en' ? 'en' : 'es', T = TXT[L];
  const s = (u.searchParams.get('s') || '').trim();
  if (!/^cs_[A-Za-z0-9_]{10,}$/.test(s)) return page(L, `<h1>${T.bad}</h1>`);
  const sale = await env.BOT_KV.get('sale:' + s, 'json');
  if (!sale || !PAID[sale.key] || !PAID[sale.key].web) {
    // вебхук мог ещё не дойти — ждём до ~2 минут, потом просим написать
    const n = Number(u.searchParams.get('n') || 0);
    if (n < 30) {
      u.searchParams.set('n', String(n + 1));
      return page(L, `<h1>${T.t}</h1><p>${T.wait}</p><script>setTimeout(function(){location.replace(${JSON.stringify(u.pathname + u.search)})},4000)</script>`);
    }
    const wa = 'https://wa.me/34624916605?text=' + encodeURIComponent((L === 'es' ? 'Hola, he pagado la guía y no puedo descargarla. Sesión: ' : 'Hi, I paid for the guide and can’t download it. Session: ') + s);
    return page(L, `<h1>${T.t}</h1><p>${T.late}</p><a class="b" href="${wa}">WhatsApp</a>`);
  }
  const p = PAID[sale.key];
  if (u.searchParams.get('f') !== '1') {
    return page(L, `<h1>${T.ok}</h1><p>${p.title}</p><a class="b" href="${u.pathname}?l=${L}&s=${s}&f=1">${T.btn}</a><p>${T.keep}</p><p>${T.second}</p><p><a href="https://kalmykovgroup.com/${L === 'es' ? 'es/' : 'en/'}">kalmykovgroup.com</a></p>`);
  }
  // отдаём файл из Telegram
  const fid = await env.BOT_KV.get('pf:' + sale.key);
  if (!fid) return page(L, `<h1>${T.t}</h1><p>${T.late}</p><a class="b" href="https://wa.me/34624916605">WhatsApp</a>`);
  const gf = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/getFile?file_id=${encodeURIComponent(fid)}`)).json();
  if (!gf.ok) return page(L, `<h1>${T.t}</h1><p>${T.late}</p><a class="b" href="https://wa.me/34624916605">WhatsApp</a>`);
  const f = await fetch(`https://api.telegram.org/file/bot${env.TG_TOKEN}/${gf.result.file_path}`);
  const cnt = Number((await env.BOT_KV.get('dlc:' + s)) || 0) + 1;
  await env.BOT_KV.put('dlc:' + s, String(cnt));
  return new Response(f.body, { headers: {
    'content-type': 'application/pdf',
    'content-disposition': `attachment; filename="${p.file || 'guide.pdf'}"`,
    'cache-control': 'no-store',
  } });
}
