// /p/clk?k=<кнопка> — счётчик нажатий на главной (03.12.2026): чек-лист против разбора договора.
// Пишем в BOT_KV clk:<кнопка>:<дата>, смотреть в боте командой /stat (последние 7 дней)
import { bump } from '../../_kg/count.js'; // 11.12.2026: только живые люди, один раз за 30 минут
const OK = ['chek', 'chekm', 'razbor', 'razbortg',
  // 29.12.2026: новая главная — что нажимают. gl-p-… плитки вверху, остальные — карточки разделов
  ...['p-vnzh', 'p-shkoly', 'p-ipoteka', 'p-perevod', 'p-zhile', 'p-dubai', 'p-avto', 'p-poezdki', 'p-vse', 'vnzh1', 'vnzhwa', 'shkoly', 'ipoteka', 'perevod', 'bbva', 'zhile', 'upr',
    'dubai', 'avto', 'strah', 'poezdki', 'oteli', 'otel', 'bilety', 'arenda', 'transfer', 'esim', 'gaid', 'oshibki', 'tg', 'pokupki', 'm-ali', 'm-amz', 'm-svet', 'm-tech', 'm-home', 'm-clothes', 'm-beauty', 'm-pets', 'm-gifts',
    'p-shops', 'p-oteli', 'p-strah', 'p-bbva', 'p-gaidy', 'video', 'yt', 'ytsub', 'reklama', 'bar'].map(x => 'gl-' + x)];
export async function onRequest({ request, env, waitUntil }) {
  const k = new URL(request.url).searchParams.get('k') || '';
  if (env.BOT_KV && OK.includes(k)) {
    const d = new Date().toISOString().slice(0, 10), key = `clk:${k}:${d}`;
    waitUntil(bump(env, request, [key], 90 * 864e2));
  }
  return new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } });
}
