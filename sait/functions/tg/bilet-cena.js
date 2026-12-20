// Проверка живой цены билета (20.12.2026): какая надпись сегодня идёт в каналы. Ключ не показываем
import { ticket } from '../../_kg/bilety.js';
export async function onRequestGet({ env }) {
  return new Response(JSON.stringify(await ticket(env)), { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
}
