// 23.12.2026 (Евгений: «чтобы такого больше не было»): общая защита публикаций в каналы и рассылок бота.
// Зачем: обычное хранилище (safeKV в _middleware.js) прячет сбой и отвечает «пусто». Для ссылок и заявок это хорошо, а для публикации
// «пусто» значит «ещё не выходило», и пост или сообщение людям ушли бы второй раз. Поэтому отметки «вышло» читаем и пишем строго:
// хранилище не ответило — ничего не публикуем, попробуем через 20 минут. Отметку ставим ДО отправки.
export const strogo = env => (env.BOT_KV && env.BOT_KV.strict) || env.BOT_KV;
export const stop = e => new Response('хранилище не ответило, ничего не публикую: ' + (e && e.message), { status: 503 });
// 26.12.2026: пост про свет вышел в канал без фото. Telegram взял картинку сразу после выкладки и ответил NO_MEDIA_FOUND,
// а запасной вариант отправил один текст. Теперь пробуем фото по очереди с паузой. Ни одно не прошло — ok:false, пост ждёт следующего захода.
// poslat(адрес) → ответ Telegram. Ошибка не про фото — сразу выходим, другое фото не поможет
export async function sFoto(poslat, pics, pauza = globalThis.PAUZA_FOTO ?? 5000) {
  let r = { ok: false, description: 'нет ни одного фото' }; const err = [];
  for (const p of pics.filter(Boolean)) {
    if (err.length) await new Promise(f => setTimeout(f, pauza));
    r = await poslat(p);
    if (r.ok) break;
    err.push(r.description);
    if (!/photo|media|image|url|webpage/i.test(r.description || '')) break;
  }
  return { ...r, err };
}
export const zanovo = u => u && u + (u.includes('?') ? '&' : '?') + 'v=' + Date.now(); // тот же файл новым адресом: Telegram помнит неудачу по старому
// Пост сломан? Возвращает причину или пустую строку. Проверка на всех прошлых постах — tools/test_kanaly.mjs
export function slomano(title, paras) {
  const t = String(title || '').trim(), ps = (paras || []).map(p => String(Array.isArray(p) ? p.join(' ') : p || '').trim()).filter(Boolean);
  if (t.length < 12) return 'нет заголовка';
  if (t.length > 220) return 'заголовок длиннее 220 знаков';
  if (!ps.length || ps.join('').length < 80) return 'нет текста';
  for (const x of [t, ...ps]) {
    if (/(^|\n)\s*@[\p{L}_-]+\s*:/u.test(x)) return 'служебная строка: ' + x.slice(0, 40);
    if (/===|\bundefined\b|\[object |\bNaN\b|\{\{|<\/?(p|div|br|span)\b/i.test(x)) return 'мусор в тексте: ' + x.slice(0, 40);
  }
  // 24.12.2026: 23.12 новость про автономов вышла с обрывом «потолок с 2 000 до». Последний абзац не может кончаться предлогом или союзом
  if (/\s(до|с|со|на|в|во|и|от|по|за|к|ко|из|или|что|для|а|но|при|о|об|у)$|[,:;(]$/i.test(ps[ps.length - 1])) return 'текст оборван: …' + ps[ps.length - 1].slice(-30);
  return '';
}
