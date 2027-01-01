# 01.01.2027 (да Евгения): во вторник и пятницу в Threads вместо одного ролика идёт пост про отель (решение 29.12.2026).
# Раньше робот выбрасывал первый ролик дня без сильной темы, теперь ролик с самой слабой темой по нашим же просмотрам Threads.
# Сбор: раз в неделю .github/workflows/threads-temy.yml → «Общее/Робот/threads_temy.json» на Диске. В GitHub цифры не кладём, он открытый.
# Выбор: blotato.py, _otel_vmesto → slabyj(). Нет файла или он старше 21 дня — старое правило, первый ролик дня.
# Проверено на 52 прошлых днях: медиана выброшенного 56 просмотров против 78 у старого правила.
import datetime, json, re, statistics, sys, urllib.parse, urllib.request

DNEY, MIN_VOZRAST, MIN_ROLIKOV, VES, SVEZHEST = 60, 2, 5, 5, 21
GRUPPY = [(n, re.compile(p, re.I)) for n, p in (       # порядок важен: первое совпадение, сначала название, потом описание
    ('ВНЖ', r'внж|гражданств|пмж|арраиго|защит[аыуе]|\bnie\b|\btie\b|пропис|падрон|справк'),
    ('банк и мошенники', r'банк|bizum|налич|перевод\w* ден|деньги из|мошен|телефонн\w* развод'),
    ('налоги и выплаты', r'налог|резидент|деклараци|hacienda|пенси|пособи|\bimv\b|выплат|доплат|льгот|субсиди|лотере'),
    ('авто', r'машин|авто(?!ном)|украинск\w* (номер|прав)|водител|парков|\bdgt\b|самокат|маячок|растамож|бензин'),
    ('штрафы', r'штраф|мусор|запрещ|нельзя|полици'),
    ('медицина', r'медиц|врач|аптек|больниц|рецепт|\bsip\b|стало плохо|скор\w+ помощ|здоров'),
    ('жильё', r'квартир|аренд|жиль|ипотек|залог|хозяин|окупас|комунидад|сосед|недвиж|\bдом[аеу]?\b|ремонт|выселен|комнат'),
    ('работа', r'работ|зарплат|автономо|увол|безработ|бизнес'),
    ('школа и язык', r'школ|учеб|испанск\w* язык|курс\w* испанск|садик|детск'),
    ('магазины и еда', r'магазин|меркадон|mercadona|lidl|consum|цен[аыу] на|продукт|сканер|товар|гаранти|ресторан|кафе|еда|овощ|рыб|чек\b'),
    ('поездки', r'отел|booking|expedia|рейс|билет|самол[её]т|поезд|автобус|круиз|путешеств|поездк|чемодан|багаж|airbnb'),
)]

def tema(text):
    """Тема ролика по подписи: сначала название (1-я строка), потом описание."""
    t = re.sub(r'#\S+', ' ', text or '').replace('\u2800', ' ')
    s = [x.strip() for x in t.splitlines() if x.strip()]
    for kusok in s[:1] + [' '.join(s[1:])]:
        for n, p in GRUPPY:
            if p.search(kusok):
                return n
    return 'жизнь в Испании'

def svezhie(d, segodnya=None):
    """Цифры годятся: есть темы и сняты не больше SVEZHEST дней назад."""
    try:
        sn = datetime.date.fromisoformat(d['snyato'])
        return bool(d['temy']) and d['mediana'] > 0 and ((segodnya or datetime.date.today()) - sn).days <= SVEZHEST
    except Exception:
        return False

def ocenka(t, d):
    """Обычный результат темы. Роликов мало — ближе к общей середине, меньше MIN_ROLIKOV — просто середина."""
    x = d['temy'].get(t) or {}
    n, m = x.get('n', 0), x.get('mediana', 0)
    return d['mediana'] if n < MIN_ROLIKOV else (n * m + VES * d['mediana']) / (n + VES)

def slabyj(roliki, d, segodnya=None):
    """roliki — [(имя папки, подпись)] по времени выхода. Возвращает (имя, тема). Цифр нет — первый."""
    if not roliki:
        return None, ''
    if not svezhie(d, segodnya):
        return roliki[0][0], ''
    n, t = min(roliki, key=lambda r: ocenka(tema(r[1] or r[0]), d))
    return n, tema(t or n)

def svesti(posty, seychas):
    """Посты из Blotato → цифры по темам. Только видео, не моложе MIN_VOZRAST дней: у свежих просмотры ещё растут."""
    g, vse = {}, []
    for x in posty:
        if not any('.mp4' in str(u) for u in x.get('mediaUrls') or []):
            continue
        v = ((x.get('latestMetrics') or {}).get('metrics') or {}).get('viewsCount')
        at = datetime.datetime.fromisoformat(x['createdAt'].replace('Z', '+00:00'))
        if v is None or (seychas - at).days < MIN_VOZRAST:
            continue
        g.setdefault(tema(x.get('content')), []).append(int(v)); vse.append(int(v))
    return {'snyato': seychas.date().isoformat(), 'dney': DNEY, 'rolikov': len(vse), 'mediana': statistics.median(vse) if vse else 0,
            'temy': {k: {'n': len(w), 'mediana': statistics.median(w)} for k, w in sorted(g.items())}}

def zabrat(key, seychas):
    posty, shag = {}, 4                                # у Blotato предел 100 постов за запрос и нет страниц, берём по 4 дня
    for i in range(0, DNEY, shag):
        q = urllib.parse.urlencode({'platform': 'threads', 'limit': 100,
            'since': (seychas - datetime.timedelta(days=i + shag)).isoformat(timespec='seconds'),
            'until': (seychas - datetime.timedelta(days=i)).isoformat(timespec='seconds')})
        r = urllib.request.Request('https://backend.blotato.com/v2/analytics?' + q, headers={'blotato-api-key': key})
        with urllib.request.urlopen(r, timeout=60) as f:
            items = json.load(f).get('items', [])
        if len(items) >= 100:
            print('::warning::Threads: за 4 дня 100 постов и больше, часть не попала, уменьшить shag')
        posty.update({x['id']: x for x in items})
    return list(posty.values())

if __name__ == '__main__':                             # python3 robot/threads_temy.py key.txt threads_temy.json
    now = datetime.datetime.now(datetime.timezone.utc)
    d = svesti(zabrat(open(sys.argv[1], encoding='utf-8-sig').read().strip(), now), now)
    if d['rolikov'] < 60:
        sys.exit(f"роликов с просмотрами мало ({d['rolikov']}), старые цифры не трогаю")
    json.dump(d, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"::notice::Threads: темы пересчитаны, роликов {d['rolikov']}, тем {len(d['temy'])}")
