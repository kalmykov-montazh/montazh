// /p/clk?k=<кнопка> — счётчик нажатий на главной (03.12.2026): чек-лист против разбора договора.
// Пишем в BOT_KV clk:<кнопка>:<дата>, смотреть в боте командой /stat (последние 7 дней)
const OK = ['chek', 'chekm', 'razbor', 'razbortg'];
export async function onRequest({ request, env }) {
  const k = new URL(request.url).searchParams.get('k') || '';
  if (env.BOT_KV && OK.includes(k)) {
    const d = new Date().toISOString().slice(0, 10), key = `clk:${k}:${d}`;
    await env.BOT_KV.put(key, String(Number(await env.BOT_KV.get(key) || 0) + 1), { expirationTtl: 90 * 864e2 });
  }
  return new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } });
}
