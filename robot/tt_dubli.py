# Сторож дублей TikTok (20.12.2026, решение Евгения).
# Случай: 20.12.2026 в 20:00 рилс «5 ошибок при переходе с защиты на ВНЖ» вышел в TikTok ДВА раза
# с разницей 44 секунды. Робот отправил его в Blotato один раз, Blotato тоже числит один пост,
# а в TikTok оказалось два ролика. Поэтому проверяем сам профиль TikTok, а не учёт.
#
# Что делает: не чаще раза в 2 часа (с 8:00 до 23:30) открывает профиль TikTok в браузере робота,
# берёт ролики за последние 3 дня и ищет одинаковые подписи, вышедшие с разницей до 3 часов.
# Нашёл — строка «ОШИБКА дубль TikTok …» в журнал, она сама уходит Евгению в Telegram со ссылками.
# Сам ничего не удаляет. Про один и тот же дубль пишет один раз (учёт — «_задания\_tt_дубли.json»).
# Капча или профиль не открылся — строка в журнал без Telegram, попробует в следующий раз.
import json, time, datetime, re
from common import QUEUE, HERE, log

PROFILE_URL = 'https://www.tiktok.com/@kalmykov_evgeniy'
STATE = QUEUE / '_tt_дубли.json'
LOCK = QUEUE / '_идёт.lock'
EVERY = 2 * 3600          # не чаще раза в 2 часа
DAYS = 3                  # смотрим ролики за 3 дня
GAP = 3 * 3600            # одинаковая подпись в пределах 3 часов — это дубль
NOW_FLAG = HERE / '_tt_проверить_сейчас.txt'   # положить файл рядом с роботом — проверит в ближайший запуск
DEBUG = HERE / '_tt_дубли_снимок'              # не вышло — снимок экрана и текст страницы сюда (.png и .txt)

def _load():
    try: return json.loads(STATE.read_text(encoding='utf-8'))
    except Exception: return {'last': 0, 'told': []}

def _save(s):
    s['told'] = s.get('told', [])[-300:]
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding='utf-8')

def _ts(vid):
    """Время загрузки ролика из его номера в TikTok (старшие биты номера — секунды)."""
    try: return int(vid) >> 32
    except Exception: return 0

def _norm(t):
    t = (t or '').strip().lstrip('«').lower()
    t = re.sub(r'\s+', ' ', t)
    return t[:90]

def find_dupes(items, now=None):
    """items: [{'id','url','alt'}]. Возвращает список групп-дублей: [[item, item, ...], ...]."""
    now = now or time.time()
    fresh = {}
    for it in items:
        ts = _ts(it['id'])
        if not ts or now - ts > DAYS * 86400:
            continue
        key = _norm(it.get('alt'))
        if len(key) < 15:                 # без подписи сравнивать нечего
            continue
        it = dict(it, ts=ts)
        fresh.setdefault(key, {})[it['id']] = it
    out = []
    for group in fresh.values():
        g = sorted(group.values(), key=lambda x: x['ts'])
        cur = [g[0]]
        for x in g[1:]:
            if x['ts'] - cur[-1]['ts'] <= GAP:
                cur.append(x)
            else:
                if len(cur) > 1: out.append(cur)
                cur = [x]
        if len(cur) > 1: out.append(cur)
    return out

_JS = r"""() => {
  const seen = new Set(), out = [];
  let cards = [...document.querySelectorAll('[data-e2e="user-post-item"]')];
  if (!cards.length) cards = [...document.querySelectorAll('a[href*="/video/"], a[href*="/photo/"]')].map(a => a.parentElement);
  for (const it of cards) {
    const a = it.querySelector('a[href*="/video/"], a[href*="/photo/"]');
    if (!a) continue;
    const id = a.href.split('?')[0].split('/').pop();
    if (seen.has(id)) continue; seen.add(id);
    const img = it.querySelector('img');
    out.push({id, url: a.href.split('?')[0], alt: img ? (img.alt || '') : ''});
  }
  return out;
}"""

def _captcha(page):
    try:
        t = page.inner_text('body')[:5000]
    except Exception:
        t = ''
    if re.search(r'ползун|пазл|Verify to continue|Drag the slider|puzzle', t, re.I):
        return True
    try:
        return page.locator('[id*="captcha"], [class*="captcha"]').count() > 0
    except Exception:
        return False

def _grab(page):
    page.goto(PROFILE_URL, wait_until='domcontentloaded', timeout=60000)
    try:
        page.wait_for_selector('a[href*="/video/"], a[href*="/photo/"]', timeout=25000)
    except Exception:
        pass
    page.wait_for_timeout(3000)
    if _captcha(page):
        _snap(page)
        return None
    items = []
    for _ in range(6):                    # пара прокруток — хватает на 3 дня (6+ роликов в день)
        items = page.evaluate(_JS)
        page.mouse.wheel(0, 2500)
        page.wait_for_timeout(2500)
    items = page.evaluate(_JS) or items
    if not items:
        _snap(page)
    return items

def _snap(page):
    try:
        page.screenshot(path=str(DEBUG) + '.png')
        (DEBUG.with_suffix('.txt')).write_text(page.url + '\n\n' + page.inner_text('body')[:4000], encoding='utf-8')
    except Exception:
        pass

def report(groups, s):
    told = set(s.get('told', []))
    for g in groups:
        ids = [x['id'] for x in g]
        if all(i in told for i in ids):
            continue
        when = ', '.join(datetime.datetime.fromtimestamp(x['ts']).strftime('%d.%m %H:%M:%S') for x in g)
        head = g[0]['alt'].strip().lstrip('«')[:70]
        links = ' ; '.join(x['url'] for x in g)
        log(f"ОШИБКА дубль TikTok: «{head}» вышел {len(g)} раза ({when}). "
            f"Один оставить, лишние удалить вручную в TikTok. Ссылки: {links}")
        s.setdefault('told', []).extend(i for i in ids if i not in told)

def maybe_run():
    s = _load()
    now = time.time()
    h = datetime.datetime.now().hour + datetime.datetime.now().minute / 60
    force = NOW_FLAG.exists()
    if not force and (now - s.get('last', 0) < EVERY or not (8 <= h <= 23.5)):
        return
    if LOCK.exists() and now - LOCK.stat().st_mtime < 3 * 3600:
        return                            # браузер занят публикацией — в следующий раз
    s['last'] = now
    _save(s)
    NOW_FLAG.unlink(missing_ok=True)
    from common import sync_playwright_engine, PROFILE
    sync_playwright, _ = sync_playwright_engine()
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(     # как launch() в publish.py: тот же профиль робота
            str(PROFILE), channel='chrome', headless=False, locale='ru-RU', chromium_sandbox=True, no_viewport=True,
            args=['--start-minimized', '--window-size=1400,950', '--disable-blink-features=AutomationControlled'],
            ignore_default_args=['--enable-automation'])
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.set_default_timeout(60000)
            items = _grab(page)
        finally:
            ctx.close()
    if items is None:
        log('дубли TikTok: на профиле капча (снимок «_tt_дубли_снимок.png» у робота), проверю в следующий раз')
        return
    if not items:
        log('дубли TikTok: профиль не отдал роликов (снимок «_tt_дубли_снимок.png» у робота), проверю в следующий раз')
        return
    groups = find_dupes(items)
    report(groups, s)
    _save(s)
    log(f"дубли TikTok: проверил {len(items)} роликов, дублей {len(groups)}")
