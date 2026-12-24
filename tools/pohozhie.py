# -*- coding: utf-8 -*-
"""24.12.2026: какие статьи показать в «Ещё по теме» / Read also / Lee también.
Раньше на всех страницах стояли одни и те же последние статьи: на новую вело 100 ссылок, на старую 2–4, и Google старые обходил неохотно.
Теперь: самые близкие по словам заголовка и описания + одна «по кругу», чтобы на КАЖДУЮ статью всегда вела хотя бы одна ссылка из соседней + самая свежая."""
import math, re

STOP = set('как что это для или при без где когда если чтобы сколько нужно можно испании испания испанию the and for how what with from your you are spain spanish que como para con los las una del por sin cuando cuanto espana españa '
           'стоит цена цены какая какую какие какой который взять месяц неделю можно нельзя валенсии валенсия полный гайд простыми словами почему нужна нужен нужны есть будет ли скільки коштує іспанії валенсії яку який які можна треба '
           'much does cost need which valencia guide best this that have when where does cuesta puede hacer sobre entre desde hasta mejor valencia guía precio '
           'ispanii ispaniyu valensii skolko stoit vybrat vzyat'.split())

# темы по адресу статьи (русский транслит, английский, испанский): совпала тема — статья точно по делу
TEMY = [re.compile(r) for r in (
    r'arraigo|vnzh|zashchit|protection|proteccion|(^|-)(nie|tie)(-|$)|pmzh|nacionalidad|citizenship|grazhdanstv|ccse|visa|visado|viza|diplom|degree|homolog|padron|propisk|90-180|canje|voditelsk|ukrain|residen|extranjer|pereezd|moving-to|mudarse|pervye|primeros',
    r'kvartir(?!y-valens)|zhil|landlord|hozyain|zalog|rental|renting|rented|flat|apartment|piso|propietario|fianza|svet|electric|luz(-|$)|power|apagon|syrost|damp|humedad|schet-v-banke|bank-account|cuenta',
    r'kupit-kvartir|pokupke|property|buying-a-home|vivienda|(^|-)itp|ipotek|mortgage|hipoteca',
    r'avto|(^|-)car(-|$)|coche|mayachok|baliza|v16|driving|licence|lodk|licencia|carnet|voditelsk|ferry|parom|na-mashine|road-trip',
    r'esim|aeroport|airport|aeropuerto|ferry|parom|bagazh|hraneniya|luggage|consigna|marshrut|itinerary|ruta|train|tren|vuelo|flight|strikes|huelgas|packing|maleta|veshchey|albufera|city-pass|arts-and|artes|3-dias|benidorm',
    r'falyas|fallas|christmas|navidad|rozhdest|reyes|korol|kings|new-year|nochevieja|rebajas|sales|rasprod|snow|nieve|sneg|prazdnik',
    r'kurs|school|shkol|escuela|language|espanol|ispansk|lager|camp|uchit|study|student|estudia|frazy|phrases|frases|ccse',
    r'kupit-tehniku|electronics|tecnologia|odezhd|clothes|ropa|rebajas|sales|rasprod|podarki|gifts|regalos')]


def temy(x): return {i for i, r in enumerate(TEMY) if r.search(x['slug'])}


def slova(x):
    t = (x.get('title', '') + ' ' + x.get('title', '') + ' ' + x.get('description', '') + ' ' + x['slug'].replace('-', ' ')).lower()
    return {w[:6] for w in re.findall(r'[a-zа-яёіїєґáéíóúñü]{4,}', t) if w not in STOP}


def podobrat(a, items, n, svezhih=1):
    """items: словари со slug, title, description, date; n штук, без самой статьи. Одинаковый вход даёт одинаковый ответ."""
    drugie = [x for x in items if x['slug'] != a['slug']]
    if len(drugie) <= n: return drugie
    df = {}
    for x in items:
        for w in slova(x): df[w] = df.get(w, 0) + 1
    sa, ta = slova(a), temy(a)
    ves = lambda x: sum(math.log(len(items) / df[w]) for w in slova(x) & sa) / math.sqrt(len(slova(x)) + 5) + 4 * len(temy(x) & ta)
    krug = sorted(items, key=lambda x: (min(temy(x) or {99}), x["slug"]))   # соседи по теме
    i = [x['slug'] for x in krug].index(a['slug']) if any(x['slug'] == a['slug'] for x in krug) else 0
    out = sorted(drugie, key=lambda x: (-ves(x), x['slug']))[:max(1, n - 1 - svezhih)]
    est = {x['slug'] for x in out}
    for x in [krug[(i + 1) % len(krug)]] + sorted(drugie, key=lambda x: (x.get('date', ''), x['slug']), reverse=True) + drugie:
        if len(out) >= n: break
        if x['slug'] != a['slug'] and x['slug'] not in est: out.append(x); est.add(x['slug'])
    return out
