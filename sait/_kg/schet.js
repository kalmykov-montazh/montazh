// 26.12.2026 (да Евгения): счётчики кликов и заходов живут в базе Cloudflare D1 (привязка STAT_DB, база kalmykov-schet).
// Почему: в KV бесплатно 1000 записей в сутки, и клики съедали лимит бота и заявок. В D1 бесплатно 100 000.
// Таблицы (tools/schet.sql): kliki — всего по ключу (base перенесено из KV 26.12.2026, n живые, s подозрительные);
// dni — то же по дням (Мадрид), с 26.12.2026; prichiny — за что клик признан подозрительным.
// Отчёты бота менять не нужно: env.BOT_KV.get/list для этих ключей читает D1 (kvSchet, подключено в functions/_middleware.js).
// Писать счётчик — только через bump() из count.js. Нет привязки STAT_DB — всё работает по-старому, через KV.
export const SCHET = /^(go|dl|vis|clk):/;
export const denMadrid = (t = Date.now()) => new Date(t).toLocaleDateString('sv-SE', { timeZone: 'Europe/Madrid' });
const konec = p => p.slice(0, -1) + String.fromCharCode(p.charCodeAt(p.length - 1) + 1); // 'go:' → 'go;', граница для поиска по началу ключа

export async function schetPlus(db, keys, prichina = '') {
  const d = denMadrid(), n = prichina ? 0 : 1, s = prichina ? 1 : 0, q = [];
  for (const k of new Set(keys)) {
    q.push(db.prepare('INSERT INTO kliki(k,base,n,s) VALUES(?1,0,?2,?3) ON CONFLICT(k) DO UPDATE SET n=n+?2,s=s+?3').bind(k, n, s));
    q.push(db.prepare('INSERT INTO dni(d,k,n,s) VALUES(?1,?2,?3,?4) ON CONFLICT(d,k) DO UPDATE SET n=n+?3,s=s+?4').bind(d, k, n, s));
  }
  if (prichina) q.push(db.prepare('INSERT INTO prichiny(d,r,n) VALUES(?1,?2,1) ON CONFLICT(d,r) DO UPDATE SET n=n+1').bind(d, prichina));
  await db.batch(q); // одна пачка: либо записалось всё, либо ничего
}

export async function gruppa(db, prefix) { // Map ключ → живые клики, один запрос на всю группу
  const r = await db.prepare('SELECT k, base+n AS v FROM kliki WHERE k>=?1 AND k<?2 AND base+n>0 ORDER BY k').bind(prefix, konec(prefix)).all();
  return new Map(r.results.map(x => [x.k, x.v]));
}

// Обёртка над KV: ключи счётчиков читаем из D1, остальное как было. Группу держим 5 секунд, иначе отчёт бота упрётся в 50 запросов D1 за раз
export function kvSchet(kv, db) {
  if (!db) return kv;
  const mem = new Map();
  const vzyat = async p => { const m = mem.get(p); if (m && Date.now() - m.t < 5000) return m.v; const v = await gruppa(db, p); mem.set(p, { t: Date.now(), v }); return v; };
  const warn = e => console.log('D1 чтение, ошибка: ' + (e && e.message));
  return Object.assign({}, kv, {
    get: async (k, ...a) => { if (!SCHET.test(k)) return kv.get(k, ...a);
      try { const v = (await vzyat(k.match(SCHET)[0])).get(k); return v == null ? null : a[0] === 'json' ? v : String(v); } catch (e) { warn(e); return null; } },
    list: async (o = {}) => { const g = SCHET.exec(o.prefix || ''); if (!g) return kv.list(o);
      try { return { keys: [...(await vzyat(g[0])).keys()].filter(k => k.startsWith(o.prefix)).map(name => ({ name })), list_complete: true }; } catch (e) { warn(e); return { keys: [], list_complete: true }; } },
  });
}

// /kliki в боте: живые и подозрительные клики по дням, самые нажимаемые ссылки
export async function otchet(db) {
  const d0 = denMadrid(), d7 = denMadrid(Date.now() - 6 * 864e5);
  // go:<ключ> без метки — каждый клик один раз (строка с меткой повторяет тот же клик)
  const [dni, top, pr, zah] = (await db.batch([
    db.prepare("SELECT d, SUM(n) AS n, SUM(s) AS s FROM dni WHERE d>=?1 AND k>='go:' AND k<'go;' AND instr(substr(k,4),':')=0 GROUP BY d ORDER BY d DESC").bind(d7),
    db.prepare("SELECT substr(k,4) AS k, SUM(n) AS n FROM dni WHERE d>=?1 AND k>='go:' AND k<'go;' AND instr(substr(k,4),':')=0 GROUP BY k HAVING SUM(n)>0 ORDER BY 2 DESC, 1 LIMIT 15").bind(d7),
    db.prepare('SELECT r, SUM(n) AS n FROM prichiny WHERE d>=?1 GROUP BY r HAVING SUM(n)>0 ORDER BY 2 DESC').bind(d7),
    db.prepare("SELECT d, SUM(n) AS n, SUM(s) AS s FROM dni WHERE d>=?1 AND NOT (k>='go:' AND k<'go;') AND instr(k,'/')=0 GROUP BY d ORDER BY d DESC").bind(d7),
  ])).map(x => x.results);
  const dd = d => (d === d0 ? 'Сегодня' : d.slice(8) + '.' + d.slice(5, 7));
  return 'Клики по ссылкам за 7 дней (считаем по дням с 26.12.2026)\n\n' + (dni.map(x => `${dd(x.d)}: живых ${x.n}, подозрительных ${x.s}`).join('\n') || 'Пока пусто')
    + (zah.length ? '\n\nЗаходы на сайт, скачивания и кнопки главной:\n' + zah.map(x => `${dd(x.d)}: живых ${x.n}, подозрительных ${x.s}`).join('\n') : '')
    + (top.length ? '\n\nЧаще всего нажимают:\n' + top.map(x => `${x.k}: ${x.n}`).join('\n') : '')
    + (pr.length ? '\n\nПочему подозрительные (клики и заходы вместе):\n' + pr.map(x => `${x.r}: ${x.n}`).join('\n') : '');
}
