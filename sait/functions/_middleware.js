// 11.12.2026: страховка от лимита Cloudflare KV (бесплатно 1000 записей и 100 000 чтений в сутки).
// Если лимит кончился или хранилище сбоит, бот, ссылки /go/ и заявки партнёрам продолжают работать:
// ошибка записи глотается, ошибка чтения даёт «пусто». Раньше любая ошибка KV ломала переход.
function safeKV(kv) {
  if (!kv || kv.__safe) return kv;
  const warn = (op, e) => console.log('KV ' + op + ' ошибка: ' + (e && e.message));
  return {
    __safe: true,
    get: (...a) => kv.get(...a).catch(e => { warn('get', e); return null; }),
    getWithMetadata: (...a) => kv.getWithMetadata(...a).catch(e => { warn('getmeta', e); return { value: null, metadata: null }; }),
    put: (...a) => kv.put(...a).catch(e => warn('put', e)),
    delete: (...a) => kv.delete(...a).catch(e => warn('delete', e)),
    list: (...a) => kv.list(...a).catch(e => { warn('list', e); return { keys: [], list_complete: true }; }),
  };
}

export async function onRequest(context) {
  try { if (context.env && context.env.BOT_KV) context.env.BOT_KV = safeKV(context.env.BOT_KV); } catch (e) { /* env только для чтения — работаем как раньше */ }
  return context.next();
}
