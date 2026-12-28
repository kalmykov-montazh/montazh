// Разовая проба 28.12.2026: с какого адреса сервер NetX приходит на Cloudflare. Убрать сразу после проверки
export const onRequestGet = ({ request }) => new Response(JSON.stringify({ cf: request.headers.get('cf-connecting-ip') }), { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
