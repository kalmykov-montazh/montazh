#!/usr/bin/env python3
"""Ссылки и подписи на нужном языке (20.12.2026, Евгений: «чтобы всё соответствовало: ссылки, язык, подписи»).

run()   — правит готовые страницы sait/**/*.html, повторный запуск безопасен:
          · на украинских страницах ссылка на русскую страницу → на украинскую, если она есть (переключатель языка не трогаем)
          · метка ?src= у ссылок /go/ на украинских страницах кончается на ua: home → homeua, st → stua
          · заявка юристам с украинской страницы → &lang=ua, с EN/ES → &lang=en / es
          · рубрики новостей и подписи источников, оставшиеся по-русски на украинских страницах, → по-украински
          · DiscoverCars: RU и UA → русская версия сайта (украинской у них нет, /uk — это Великобритания), ES → /es
--check — ничего не правит, печатает расхождения: битые ссылки и якоря, несуществующие /go/, подпись с одним брендом и ссылка
          на другой, русская ссылка на украинской странице, русские слова на UA, кириллица на EN/ES, старые прямые ссылки на отели.
Вызывается в конце help_yurist.run(), то есть после каждой сборки новостей, статей и EN/ES.
"""
import re, sys
from pathlib import Path
from functools import lru_cache
from urllib.parse import parse_qs, urlparse
SITE = Path(__file__).resolve().parent.parent / 'sait'
SW = re.compile(r'\blang="|hreflang=')
RU_TXT = re.compile(r'^\s*(RU|Російською|По-русски|Русский)\s*$', re.I)

SLOVA = {'Источники': 'Джерела', 'Документы': 'Документи', 'Документы и ВНЖ': 'Документи і ВНЖ', 'Цены': 'Ціни', 'цены': 'ціни', 'Деньги и цены': 'Гроші і ціни', 'Аренда и жильё': 'Оренда і житло', 'Аренда': 'Оренда', 'Жильё': 'Житло', 'Деньги': 'Гроші',
  'Что делать': 'Що робити', 'Подробнее': 'Детальніше', 'Коротко': 'Коротко', 'Транспорт и поездки': 'Транспорт і поїздки', 'Ипотека и покупка': 'Іпотека і купівля', 'Жизнь в Испании': 'Життя в Іспанії', 'Покупка': 'Купівля', 'Транспорт': 'Транспорт', 'Путешествия': 'Подорожі', 'Жизнь': 'Життя'}
ISTOCH = {
 'HousingAnywhere, цены на комнаты во втором квартале 2026 года': 'HousingAnywhere, ціни на кімнати у другому кварталі 2026 року',
 'Official Press, сколько стоит учиться в Валенсии в 2026 году': 'Official Press, скільки коштує навчатися у Валенсії у 2026 році',
 'RedTransporte, проездные Валенсии в 2026 году': 'RedTransporte, проїзні Валенсії у 2026 році',
 'Консульство Испании — виза для учёбы': 'Консульство Іспанії — віза для навчання', 'FEDELE, школы испанского — визы': 'FEDELE, школи іспанської — візи',
 'DGT — обмен иностранных прав': 'DGT — обмін іноземних прав', 'Blotato, тарифы': 'Blotato, тарифи', 'Институт Сервантеса — экзамен CCSE': 'Інститут Сервантеса — іспит CCSE',
 'Банк Испании — базовый платёжный счёт': 'Банк Іспанії — базовий платіжний рахунок', 'Союз потребителей Мадрида — бесплатный базовый счёт': 'Спілка споживачів Мадрида — безкоштовний базовий рахунок',
 'Правительство Испании, аварийный маячок V-16': 'Уряд Іспанії, аварійний маячок V-16', 'Инструкция миграционной службы SEM 2/2026': 'Інструкція міграційної служби SEM 2/2026',
 'Закон об аренде жилья, Ley 29/1994 (BOE)': 'Закон про оренду житла, Ley 29/1994 (BOE)', 'Закон о розничной торговле, Ley 7/1996 (BOE)': 'Закон про роздрібну торгівлю, Ley 7/1996 (BOE)',
 'Министерство инклюзии и миграций — режим иностранцев': 'Міністерство інклюзії та міграцій, режим іноземців',
 'Консульство Испании в Лондоне, виза без права на работу': 'Консульство Іспанії в Лондоні, віза без права на роботу',
 'Консульство Испании в Вашингтоне, виза без права на работу': 'Консульство Іспанії у Вашингтоні, віза без права на роботу',
 'Lugares de Nieve, 18 декабря 2026': 'Lugares de Nieve, 18 грудня 2026',
 'Регламент об иностранцах, Real Decreto': 'Регламент про іноземців, Real Decreto',
}

def yazyk(rel):
    if rel.startswith('en/'): return 'en'
    if rel.startswith('es/'): return 'es'
    if rel.startswith(('nl/', 'de/')): return rel[:2]
    return 'uk' if re.search(r'(^|/)ua(/|\.html$)|-ua\.html$', rel) else 'ru'

@lru_cache(None)
def ua_url(path):
    q = re.sub(r'(/index)?\.html$', '', path.strip('/'))
    if q in ('', 'index'): return '/ua'
    if re.search(r'(^|/)ua(/|$)|-ua$|^(en|es)(/|$)', q): return None
    d, _, s = q.rpartition('/')
    for x in (q + '/ua', q + '-ua', (d + '/' if d else '') + 'ua/' + s):
        if (SITE / (x + '.html')).is_file(): return '/' + x
        if (SITE / x / 'index.html').is_file(): return '/' + x + '/'
    return None

A = re.compile(r'(<a\b[^>]*>)(.*?)(?=</a>)', re.S)
HREF = re.compile(r'(\bhref=")([^"]*)(")')

def _href(h, L):
    if L == 'uk' and re.match(r'/go/(vnzh|chek|lovushki|otkazy|shtrafy|klimat|oshibki)$', h): return h + 'ua'
    m = re.match(r'(https://kalmykovgroup\.com)?(/[^?#]*)?(\?[^#]*)?(#.*)?$', h)
    if m and (m.group(1) or m.group(2)) and not h.startswith('//'):
        host, path, q, anc = m.group(1) or '', m.group(2) or '/', m.group(3) or '', m.group(4) or ''
        if path.rstrip('/') == '/yuristy/zayavka':
            if L != 'ru' and 'lang=' not in q: q = (q + '&amp;' if q else '?') + 'lang=' + {'uk': 'ua'}.get(L, L)
            return host + path + q + anc
        if L == 'uk' and path.startswith('/go/'):   # 31.12.2026 («да» Евгения): у украинских страниц своя метка (homeua, stua…), иначе их клики складывались с русскими
            return host + path + re.sub(r'(\bsrc=)([\w-]+)', lambda x: x.group(0) if x.group(2).endswith('ua') else x.group(0) + 'ua', q, count=1) + anc
        if L == 'uk' and not path.startswith(('/go/', '/p/', '/tg/', '/img/')):
            u = ua_url(path)
            if u: return host + u + q + anc
        return h
    m = re.match(r'(https://t\.me/kalmykov_spain_bot\?start=)([a-z0-9-]+)_([a-z0-9]+)$', h)   # 22.12.2026: бот отвечает по-украински, если ключ или метка на …ua
    if m and L == 'uk':
        k, src = m.group(2), m.group(3)
        if k in ('vnzh', 'chek', 'lovushki', 'otkazy', 'shtrafy', 'klimat', 'oshibki'): k += 'ua'
        return m.group(1) + k + '_' + (src if k.endswith('ua') or src.endswith('ua') else src + 'ua')
    m = re.match(r'https://www\.discovercars\.com(/(?:ru|es|uk))?(/[^?]*)?(\?.*)?$', h)
    if m and L in ('ru', 'uk', 'es'):
        rest = (m.group(2) or '').rstrip('/')
        return 'https://www.discovercars.com/' + ('es' if L == 'es' else 'ru') + (rest or ('/' if L == 'es' else '')) + (m.group(3) or '')
    return h

def pravka(s, L):
    def a(m):
        tag, body = m.group(1), m.group(2)
        if SW.search(tag) or RU_TXT.match(re.sub(r'<[^>]+>', '', body)): return m.group(0)
        return HREF.sub(lambda x: x.group(1) + _href(x.group(2), L) + x.group(3), tag, count=1) + body
    s = A.sub(a, s)
    if L == 'uk':
        for k, v in {**SLOVA, **ISTOCH}.items(): s = s.replace('>' + k + '<', '>' + v + '<')
        s = s.replace(' — новости Испании', ' — новини Іспанії')   # 22.12.2026: заголовок страницы в Google у 109 украинских новостей
        s = s.replace('(PDF російською)', '')
        for k, v in ISTOCH.items():
            if k.startswith(('Регламент', 'Инструкция')): s = s.replace(k, v)
    return s

def stranicy():
    for p in sorted(SITE.rglob('*.html')):
        rel = p.relative_to(SITE).as_posix()
        if not rel.startswith(('google', 'yandex', '_')): yield p, rel

def run():
    n = 0
    for p, rel in stranicy():
        s = p.read_text(encoding='utf-8'); t = pravka(s, yazyk(rel))
        if t != s: p.write_text(t, encoding='utf-8'); n += 1
    # 22.12.2026: страница 404 без шапки и вставок сборщиков, правится только в tools/404_src.html
    (SITE / '404.html').write_text((Path(__file__).resolve().parent / '404_src.html').read_text(encoding='utf-8'), encoding='utf-8')
    return n

# ——— проверка ———
# Бренд в подписи ссылки → что обязано быть в адресе
BREND = {
 'Trip.com': r'/trip/|trip\.com', 'Booking': r'booking', 'DiscoverCars': r'discovercars|/go/avto|arenda-avto|rental|alquil|seguro-al|strahovka-pri', 'Aviasales': r'aviasales|/go/(bilety|aviaapp)',
 'GetYourGuide': r'getyourguide|/go/muzei', 'Trainline': r'trainline', 'Omio': r'omio', 'Airalo': r'airalo|esim', 'Yesim': r'yesim|/go/esim|esim', 'Simbye': r'simbye|107814|esim',
 'NordVPN': r'15545954|vpn|nord|saily', 'Surfshark': r'15438560|surfshark', 'Kiwitaxi': r'kiwitaxi', 'Radical Storage': r'radicalstorage|/go/bagazh', 'Tiqets': r'tiqets', 'Viator': r'viator|tripadvisor',
 'Etsy': r'etsy', 'Amazon': r'amazon|/go/(v16|anker|medicube)', 'AliExpress': r'/go/ali', 'Iberdrola': r'iberdrola|calc|kalk|svet', 'Vio': r'vio\.com',
}
SHUM = re.compile(r'(boe|gob|gva)\.es|\.(es|com)/.*(noticias|actualidad|economia)|/novosti/|/polezno/|/guides/|/guias/', re.I)

RU_SLOVA = re.compile(r"(?<![А-Яа-яёЁіїєґІЇЄҐ’'])(источники|правительств[оауе]|правительством|и|что|как|или|если|есть|нет|только|можно|нужно|нужен|нужна|чтобы|где|когда|она|они|его|подробнее|делать|новости|Испании|Испания|сколько|стоит|после|деньги|работа|жизнь|также|дней|недели|человек|квартиры|страны|налоги|законы|здесь|который|которая|которые|которыми|какие|почему|теперь|больше|меньше|лучше|бесплатно|бесплатный|написать|отправить|заявку оставить|покупка квартиры|аренда|переезд|июля|августа|сентября|октября|ноября|декабря|января|февраля|марта|апреля|июня)(?![А-Яа-яёЁіїєґІЇЄҐ’'])", re.I)

def check():
    bad = []
    go = (SITE / 'functions/go/[key].js').read_text(encoding='utf-8')
    keys = set(re.findall(r"^\s*'?([a-z0-9-]+)'?:\s*(?:'http|WA\(|\{ slug)", go, re.M)) | set(re.findall(r"key === '([a-z0-9-]+)'", go))
    for blk in re.findall(r'const (?:BUY|FREE) = \{([^}]*)\}', go): keys |= set(re.findall(r"'?([a-z0-9]+)'?:", blk))
    red = {l.split()[0] for l in (SITE / '_redirects').read_text().splitlines() if l.startswith('/')}
    pages = {rel: p.read_text(encoding='utf-8') for p, rel in stranicy()}
    ids = {r: set(re.findall(r'\bid="([^"]+)"', s)) for r, s in pages.items()}
    def naiti(path):
        q = path.strip('/')
        for x in ((q, q + '.html', q + '/index.html') if q else ('index.html',)):
            if (SITE / x).is_file(): return x
    snyato = set(re.findall(r"'([\w-]+)':", re.search(r'const SNYATO = \{(.*?)\n?\};', (SITE / 'functions' / 'go' / '[key].js').read_text(encoding='utf-8'), re.S)[1]))
    for rel, s in pages.items():
        L = yazyk(rel)
        if pravka(s, L) != s: bad.append((rel, 'ссылка или подпись не на том языке, запустить tools/ssylki_yazyk.py'))
        chist = re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->', '', s, flags=re.S)
        for tag, body in A.findall(chist):
            m = HREF.search(tag)
            if not m: continue
            h = m.group(2).replace('&amp;', '&'); t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body)).strip()
            if h.startswith('#'):
                if len(h) > 1 and h[1:] not in ids[rel]: bad.append((rel, f'нет якоря {h} «{t[:50]}»'))
                continue
            if h.startswith('https://hotels.kalmykovgroup.com/?'): bad.append((rel, f'отели ведут на пустую главную «{t[:50]}», нужно /go/oteli'))
            x = re.match(r'(?:https://kalmykovgroup\.com)?(/[^?#]*)(?:\?[^#]*)?(?:#(.*))?$', h)
            if x and not h.startswith('//'):
                path = x.group(1); g = re.match(r'/go/([^/]+)', path)
                if g:
                    if g.group(1) != 'tp' and not re.fullmatch(r'yt-[\w-]{11}|otel-lp[0-9a-f]+-\d{6}-1', g.group(1)) and g.group(1) not in keys: bad.append((rel, f'нет ключа /go/{g.group(1)} «{t[:50]}»'))
                elif not path.startswith(('/p/', '/tg/', '/montazh/start')) and path not in red and path.rstrip('/') not in red:
                    f = naiti(path)
                    if not f: bad.append((rel, f'битая ссылка {path} «{t[:50]}»'))
                    elif x.group(2) and f in ids and x.group(2) not in ids[f]:
                        from urllib.parse import unquote
                        if unquote(x.group(2)) not in ids[f]: bad.append((rel, f'нет якоря {path}#{x.group(2)} «{t[:50]}»'))
            if ('sponsored' in tag or '/go/' in h) and len(t) < 60 and not SHUM.search(h):
                for b, rx in BREND.items():
                    if re.search(r'(?<![\w.])' + re.escape(b) + r'(?![\w])', t) and not re.search(rx, h, re.I): bad.append((rel, f'подпись «{t[:50]}», а ссылка {h[:80]}'))
        txt = re.sub(r'<[^>]+>', ' ', re.sub(r'<head>.*?</head>', '', chist, flags=re.S))
        if L == 'uk':
            w = sorted(set(re.findall(r"[А-Яа-яёЁіїєґІЇЄҐ’']*[ыэъёЫЭЪЁ][А-Яа-яёЁіїєґ’']*", txt)))
            if w: bad.append((rel, 'русские слова: ' + ', '.join(w[:8])))
            # 22.12.2026: русские фразы без букв ыэъё («Что делать», «Подробнее», «новости Испании») раньше не ловились
            t2 = ' '.join(re.findall(r'<title>(.*?)</title>', s)) + ' ' + ' '.join(re.findall(r'<meta (?:name|property)="(?:description|og:title|og:description)" content="([^"]*)"', s)) + ' ' + txt
            w = sorted(set(x.lower() for x in RU_SLOVA.findall(t2)))
            if w: bad.append((rel, 'русские слова: ' + ', '.join(w[:8])))
        # 26.12.2026 (Евгений: «на тот ли язык, на ту ли экскурсию»): полные ссылки Travelpayouts — проект, язык и город совпадают со страницей
        if L in ('en', 'es', 'ru', 'uk'):
            for q in set(re.findall(r'href="https://tp\.media/r\?([^"]*)"', chist)):
                q = parse_qs(q.replace('&amp;', '&')); trs, u = q.get('trs', [''])[0], q.get('u', [''])[0]
                if trs != {'en': '605856', 'es': '605857'}.get(L, '604874'): bad.append((rel, f'чужой проект Travelpayouts trs={trs}: {u[:90]}'))
                if q.get('marker') != ['809770']: bad.append((rel, 'ссылка партнёра без нашей метки: ' + u[:90]))
                ispan = bool(re.search(r'\.es/|/es-ES/|/es-es/|/es/', u))
                if re.search(r'viator|getyourguide', u) and ispan != (L == 'es'): bad.append((rel, 'экскурсия на другом языке: ' + u[:90]))
                if re.search(r'viator|getyourguide', u) and not urlparse(u).path.strip('/').replace('es-ES', ''): bad.append((rel, 'экскурсия ведёт на общую главную партнёра: ' + u[:90]))
        if re.search(r'valens|valenc|falyas|fallas', rel) and re.search(r'href="(https://kalmykovgroup\.com)?/go/ekskursii', chist): bad.append((rel, 'в статье о Валенсии /go/ekskursii (Tripster) открывает всю Испанию, нужно /go/muzei'))
        # 24.12.2026: «Facebook» внизу EN/ES вёл на нашу же главную, YouTube — на несуществующий канал, снятый партнёр оставался в статьях
        for h, t in re.findall(r'<a\b[^>]*href="([^"]*)"[^>]*>\s*(?:<[^>]*>\s*)*(Facebook|Instagram|TikTok|YouTube)\b', chist):
            if re.match(r'(https://kalmykovgroup\.com)?/(fb|ig|tt|yt)$', h): bad.append((rel, f'«{t}» ведёт на нашу главную: {h}'))
        for h in set(re.findall(r'https://www\.youtube\.com/@([\w.-]+)', chist)):
            if h != 'StartSpainLife': bad.append((rel, 'чужой или несуществующий канал YouTube @' + h))
        for k in set(re.findall(r'/go/([A-Za-z0-9_-]+)', chist)) & snyato: bad.append((rel, f'снятый партнёр /go/{k}'))
        # 24.12.2026: опечатка из испанского (no contributiva), новости отменённой истории на главной, политика «форм нет» при живых формах
        if re.search('екотрибутивн', txt): bad.append((rel, 'опечатка: некотрибутивный, надо неконтрибутивный'))
        if rel in ('en/index.html', 'es/index.html'):
            for h in set(re.findall(r'href="(/(?:en/guides|es/guias)/2026[^"]*)"', s)):
                f = naiti(h)
                if f and 'data-glavnaya' in (SITE / f).read_text(encoding='utf-8'): bad.append((rel, 'на главной устаревшая новость ' + h))
        if re.search(r'no tiene (registro ni )?formularios que guarden|no forms that store', txt): bad.append((rel, 'политика говорит, что форм нет, а они есть'))
        if L in ('en', 'es', 'nl', 'de'):
            w = re.findall(r'[А-Яа-яёіїєґ]{3,}', txt)
            if w: bad.append((rel, 'кириллица: ' + ', '.join(w[:8])))
            if 't.me/kalmykov_spain_bot' in chist: bad.append((rel, 'ссылка на бота, а бот отвечает по-русски'))
    for b in bad: print(*b, sep=' | ')
    print('ВСЁ СОВПАДАЕТ' if not bad else f'Расхождений: {len(bad)}')
    return bad

if __name__ == '__main__':
    if '--check' in sys.argv: sys.exit(1 if check() else 0)
    print('поправлено страниц:', run())
