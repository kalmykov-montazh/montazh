// /p/clk?k=<кнопка> — счётчик нажатий на главной (03.12.2026): чек-лист против разбора договора.
// Пишем в BOT_KV clk:<кнопка>:<дата>, смотреть в боте командой /stat (последние 7 дней)
import { bump } from '../../_kg/count.js'; // 11.12.2026: только живые люди, один раз за 30 минут
const OK = ['chek', 'chekm', 'razbor', 'razbortg'];
export async function onRequest({ request, env, waitUntil }) {
  const k = new URL(request.url).searchParams.get('k') || '';
  if (env.BOT_KV && OK.includes(k)) {
    const d = new Date().toISOString().slice(0, 10), key = `clk:${k}:${d}`;
    waitUntil(bump(env, request, [key], 90 * 864e2));
  }
  return new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } });
}
