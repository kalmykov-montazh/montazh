// /montazh/start — считаем переходы в бота Accio и отдаём партнёрскую ссылку (20.11.2026)
// Счётчик dl:montazh (как у гайдов в /go/), с 26.12.2026 через bump: только живые люди, база D1
import { bump } from '../../_kg/count.js';
const BOT = 'https://t.me/accio_pro_bot?start=seed_ac_nova';
export async function onRequestGet({ env, request, waitUntil }) {
  waitUntil(bump(env, request, ['dl:montazh']));
  return Response.redirect(BOT, 302);
}
