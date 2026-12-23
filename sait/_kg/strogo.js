// 23.12.2026 (Евгений: «чтобы такого больше не было»): общая защита публикаций в каналы и рассылок бота.
// Зачем: обычное хранилище (safeKV в _middleware.js) прячет сбой и отвечает «пусто». Для ссылок и заявок это хорошо, а для публикации
// «пусто» значит «ещё не выходило», и пост или сообщение людям ушли бы второй раз. Поэтому отметки «вышло» читаем и пишем строго:
// хранилище не ответило — ничего не публикуем, попробуем через 20 минут. Отметку ставим ДО отправки.
export const strogo = env => (env.BOT_KV && env.BOT_KV.strict) || env.BOT_KV;
export const stop = e => new Response('хранилище не ответило, ничего не публикую: ' + (e && e.message), { status: 503 });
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
  return '';
}
