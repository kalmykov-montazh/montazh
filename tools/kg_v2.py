#!/usr/bin/env python3
"""Kalmykov Group — единый вид всех внутренних страниц (v2, 10.12.2026, одобрено Евгением).

Что делает с каждой страницей sait/ (кроме главных RU/UA/EN/ES и служебных файлов):
  1. шапка как на главной (логотип, разделы, языки, WhatsApp) — на языке страницы;
  2. шрифт Manrope + слой /kg-article.css последним;
  3. body получает класс kgs (общий вид) — формы, карточки, кнопки, списки;
  4. новости и статьи «Полезное» (div.lay > article.card) — редакционный вид (класс kga):
     рубрика, заголовок, автор и дата, фото 16:9, Telegram-кнопки, текст, метки, автор,
     «По теме статьи» справа и «Читайте также» под статьёй — по теме, подобранной автоматически.
Тексты, адреса, мета-теги, JSON-LD, формы и скрипты не трогает. Повторный запуск ничего не ломает.

Запуск: python3 tools/kg_v2.py            — все страницы
        python3 tools/kg_v2.py файл.html   — одна страница
Вызывается в конце novosti_build.py, polezno_build.py, intl_build.py (новые страницы выходят сразу в этом виде).
"""
import os, re, sys, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIT = os.path.join(ROOT, 'sait')
CSS_V = '3'   # 16.12.2026 песочный стиль: новая версия, чтобы браузеры взяли свежий CSS
MARK = '<!--kg-v2-->'

SKIP = {'karmen-proba/index.html', '404.html', 'index.html', 'ua.html', 'en/index.html', 'es/index.html', 'googleff1495450774c840.html',
        'yandex_e8fb6e7bd373e00e.html'}
SKIP_DIRS = ('otel', '_', 'functions', 'tg-test', 'soc', 'pins', 'escuelas-captura', 'prazdniki', 'img')

WA_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5A9.4 9.4 0 0 0 3.9 16.6L2.5 21.5l5-1.3A9.4 9.4 0 1 0 12 2.5Zm5.5 13.3c-.2.6-1.3 1.2-1.8 1.3-.5 0-1 .2-3.3-.7a11.6 11.6 0 0 1-4.6-4.1c-.4-.5-1.1-1.5-1.1-2.9a3.1 3.1 0 0 1 1-2.3 1 1 0 0 1 .8-.4h.5c.2 0 .4 0 .6.5l.9 2c0 .2.1.4 0 .6l-.4.6-.4.5c-.1.2-.3.3-.1.6a8.7 8.7 0 0 0 1.6 2 7.9 7.9 0 0 0 2.3 1.4c.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.7-.1l1.9.9c.3.1.5.2.5.3a2.4 2.4 0 0 1-.2 1.4Z"/></svg>')

NAV = {
    'ru': [('/#h-ng', 'Гайды', '/gaidy/'), ('/shkoly/', 'Языковые школы', '/shkoly/'), ('/specialisty/', 'Специалисты', ('/specialisty/', '/yuristy/', '/ipoteka/', '/strahovka/', '/rastamozhka/')),
           ('/poezdki/', 'Поездки', '/poezdki/'), ('/novosti/', 'Новости', '/novosti/'), ('/polezno/', 'Полезное', '/polezno/')],
    'uk': [('/ua#h-ng', 'Гайди', '/gaidy/'), ('/shkoly/ua', 'Мовні школи', '/shkoly/'), ('/specialisty/ua', 'Фахівці', ('/specialisty/', '/yuristy/', '/ipoteka/', '/strahovka/', '/rastamozhka/')),
           ('/poezdki/ua', 'Поїздки', '/poezdki/'), ('/novosti/', 'Новини', '/novosti/'), ('/polezno/', 'Корисне', '/polezno/')],
    'en': [('/en/schools/', 'Language schools', '/en/schools/'), ('/en/lawyers/', 'Lawyers', '/en/lawyers/'), ('/en/mortgage/', 'Mortgage', '/en/mortgage/'),
           ('/en/insurance/', 'Insurance', '/en/insurance/'), ('/en/guides/', 'Guides', '/en/guides/')],
    'es': [('/es/escuelas/', 'Escuelas de español', '/es/escuelas/'), ('/es/abogados/', 'Abogados', '/es/abogados/'), ('/es/hipoteca/', 'Hipoteca', '/es/hipoteca/'),
           ('/es/seguros/', 'Seguros', '/es/seguros/'), ('/es/guias/', 'Guías', '/es/guias/')],
}
NAV['nl'] = [('/en/guides/', 'English guides', '/en/guides/')]; NAV['de'] = [('/en/guides/', 'English guides', '/en/guides/')]   # 24.12.2026: отдельные страницы, меню не переводим
HOME = {'ru': '/', 'uk': '/ua', 'en': '/en/', 'es': '/es/', 'nl': '/en/', 'de': '/en/'}
LANGS = [('ru', 'RU', '/'), ('uk', 'UA', '/ua'), ('en', 'EN', '/en/'), ('es', 'ES', '/es/')]


def lang_of(rel, s):
    m = re.search(r'<html[^>]*lang="([a-z]{2})', s)
    l = m.group(1) if m else 'ru'
    if rel.startswith('en/'): l = 'en'
    if rel.startswith('es/'): l = 'es'
    if rel.endswith('ua.html') or l == 'ua': l = 'uk'
    return l if l in HOME else 'ru'


def header(rel, s, lang):
    url = '/' + rel.replace('index.html', '').replace('.html', '')
    nav = ''
    for href, txt, act in NAV[lang]:
        acts = act if isinstance(act, tuple) else (act,)
        on = ' class="on"' if any(url.startswith(a) for a in acts) else ''
        nav += '<a%s href="%s">%s</a>' % (on, href, txt)
    # языки: если у страницы есть свой переключатель (переводы статьи) — берём его ссылки
    own = re.search(r'<nav class="(?:langsw|ysw)"[^>]*>(.*?)</nav>', s, re.S)
    if own:
        ls = own.group(1)
        if 'lang="' not in ls:  # переключатель юристов: подписи RU/UA/EN/ES без lang
            ls = re.sub(r'<a ([^>]*)>(RU|UA|EN|ES)</a>', lambda m: '<a %s lang="%s">%s</a>' % (m.group(1), {'RU': 'ru', 'UA': 'uk', 'EN': 'en', 'ES': 'es'}[m.group(2)], m.group(2)), ls)
        ls = ls.replace('class=on', 'class="on"')
    else:
        # 16.12.2026: если у страницы есть переводы (hreflang) — переключатель ведёт на ту же страницу на другом языке
        alt = {a: re.sub(r'^https://kalmykovgroup\.com', '', b) for a, b in re.findall(r'<link rel="alternate" hreflang="([a-z]+)" href="([^"]+)"', s)}
        ls = ''.join('<a%s href="%s" lang="%s">%s</a>' % (' class="on"' if l == lang else '', alt.get(l, h), l, t) for l, t, h in LANGS)
    wa = {'ru': 'WhatsApp', 'uk': 'WhatsApp', 'en': 'WhatsApp', 'es': 'WhatsApp'}.get(lang, 'WhatsApp')
    return ('<header class="kg-top"><a class="kg-logo" href="%s"><img src="/favicon.svg" alt="" width="30" height="30"><span>Kalmykov <i>Group</i></span></a>'
            '<nav class="kg-nav" aria-label="Menu">%s</nav><nav class="langsw" aria-label="Language">%s</nav>'
            '<a class="kg-topwa" href="https://wa.me/34624916605" target="_blank" rel="noopener">%s<span>%s</span></a></header>'
            % (HOME[lang], nav, ls, WA_SVG, wa))


# ---------------- темы для новостей и статей ----------------
TOPICS = [
    ('ipoteka', 'Ипотека и покупка', r'ипотек|euribor|евribor|покупк[аи] жиль|купить квартир|нотариус', ['Ипотека', 'Покупка жилья']),
    ('arenda', 'Аренда и жильё', r'аренд|арендатор|жил[ьеё]ц|квартир|хозя[ие]в|жиль[ёея]|airbnb|туристическ[а-я]+ жиль|окупа', ['Аренда', 'Жильё']),
    ('dokumenty', 'Документы и ВНЖ', r'внж|nie|tie|временн[а-я]+ защит|гражданств|прописк|документ|миграц|паспорт|выбор|голосу|сертификат|цита|cita', ['Документы', 'ВНЖ']),
    ('transport', 'Транспорт и поездки', r'поезд|рейс|аэропорт|забастов|автобус|\bave\b|электрич(?!ест)|renfe|самолёт|самолет|\bдорог(?:а|и|е|у|ам|ах)\b|дорожн|авто(?!ном)|машин|дгт|dgt|бензин|дизел|парк[оу]в|такси|паром|метро', ['Транспорт', 'Поездки']),
    ('dengi', 'Деньги и цены', r'зарплат|налог|пенси|минималк|цен[аыу]|инфляц|свет|электричеств|счёт|счет|банк|ндс|\biva\b|автоном|аутономо|пособи|взнос|лотере|продукт|подорож|подешев', ['Деньги', 'Цены']),
]
DEFAULT = ('zhizn', 'Жизнь в Испании', '', ['Жизнь в Испании'])
POLEZNO_TOPIC = {'Аренда': 'arenda', 'Деньги': 'dengi', 'Документы': 'dokumenty', 'Жизнь': 'zhizn', 'Путешествия': 'transport', 'Транспорт': 'transport',
                 'Оренда': 'arenda', 'Гроші': 'dengi', 'Документи': 'dokumenty', 'Життя': 'zhizn', 'Подорожі': 'transport'}
UA_TOPIC = {'ipoteka': ('Іпотека і купівля', ['Іпотека', 'Купівля житла']), 'arenda': ('Оренда і житло', ['Оренда', 'Житло']),
            'dokumenty': ('Документи і ВНЖ', ['Документи', 'ВНЖ']), 'transport': ('Транспорт і поїздки', ['Транспорт', 'Поїздки']),
            'dengi': ('Гроші і ціни', ['Гроші', 'Ціни']), 'zhizn': ('Життя в Іспанії', ['Життя в Іспанії'])}
UA_LINKS = {'/polezno/arenda-kvartiry-v-ispanii-polnyy-gayd': ('/polezno/ua/arenda-kvartiry-v-ispanii-polnyy-gayd', 'Оренда квартири в Іспанії: повний гайд', 'Ціни, документи, договір, застава'),
            '/gaidy/lovushki-arendy-v-ispanii': ('/gaidy/lovushki-arendy-v-ispanii-ua', 'Пастки оренди в Іспанії', 'Безкоштовний гайд з PDF'),
            '/yuristy/?src=statya': ('/yuristy/ua?src=statya', 'Перевірені юристи', 'ВНЖ, документи, податки, житло'),
            '/ipoteka/?src=statya': ('/ipoteka/ua?src=statya', 'Іпотека в Іспанії', 'Іпотечний брокер підбере банк'),
            '/gaidy/gde-zhit-v-ispanii-klimat-i-arenda': ('/gaidy/gde-zhit-v-ispanii-klimat-i-arenda-ua', 'Де жити в Іспанії', 'Клімат і ціни по містах'),
            '/gaidy/vnzh-posle-vremennoy-zashchity': ('/gaidy/vnzh-posle-vremennoy-zashchity-ua', 'ВНЖ після тимчасового захисту', 'Гайд: які є варіанти'),
            '/polezno/vremennaya-zashchita-v-ispanii-chto-dalshe-varianty-vnzh': ('/polezno/ua/vremennaya-zashchita-v-ispanii-chto-dalshe-varianty-vnzh', 'Тимчасовий захист у 2027 році', 'Що далі і яку посвідку обрати'),
            '/shkoly/?src=statya': (None, 'Мовні школи у Валенсії', 'Навчання, студентська віза, іспити'),
            '/poezdki/': (None, 'Сервіси для поїздок', 'Квитки, авто, готелі, трансфери'),
            '/polezno/arenda-avto-v-ispanii-bez-kreditnoy-karty': (None, 'Оренда авто без кредитної картки', 'Як взяти машину в Іспанії'),
            '/rastamozhka/?src=statya': (None, 'Розмитнення авто', 'Перереєстрація машини в Іспанії'),
            '/polezno/bazovyy-schet-v-banke-ispanii-3-evro': ('/polezno/ua/bazovyy-schet-v-banke-ispanii-3-evro', 'Базовий рахунок у банку за 3 €', 'Як відкрити рахунок в Іспанії'),
            '/specialisty/': (None, 'Усі перевірені фахівці', 'Іпотека, страхування, документи'),
            '/polezno/': (None, 'Корисне про життя в Іспанії', 'Розбори та інструкції')}
TXT = {'ru': {'news': 'Новости Испании', 'pol': 'Полезное', 'name': 'Евгений Калмыков', 'city': 'Валенсия', 'k': 'По теме статьи', 'rel': 'Читайте также',
              'alln': 'Все новости', 'tags': 'Темы',
              'bio': 'Живу в Валенсии и каждый день простыми словами разбираю новости Испании. Основатель %s, где собраны проверенные сервисы для переезда, жизни и путешествий'},
       'uk': {'news': 'Новини Іспанії', 'pol': 'Корисне', 'name': 'Євген Калмиков', 'city': 'Валенсія', 'k': 'На тему статті', 'rel': 'Читайте також',
              'alln': 'Усі новини', 'tags': 'Теми',
              'bio': 'Живу у Валенсії й щодня простими словами розбираю новини Іспанії. Засновник %s, де зібрані перевірені сервіси для переїзду, життя та подорожей'}}
UA_MON = ['січня', 'лютого', 'березня', 'квітня', 'травня', 'червня', 'липня', 'серпня', 'вересня', 'жовтня', 'листопада', 'грудня']

LINKS = {
    'arenda': [('/polezno/arenda-kvartiry-v-ispanii-polnyy-gayd', 'Аренда квартиры в Испании: полный гайд', 'Цены, документы, договор, залог'),
               ('/gaidy/lovushki-arendy-v-ispanii', 'Ловушки аренды в Испании', 'Бесплатный гайд с PDF'),
               ('/yuristy/?src=statya', 'Проверенные юристы', 'Консультация на русском и украинском')],
    'ipoteka': [('/ipoteka/?src=statya', 'Ипотека в Испании', 'Ипотечный брокер подберёт банк'),
                ('/gaidy/gde-zhit-v-ispanii-klimat-i-arenda', 'Где жить в Испании', 'Климат и цены по городам'),
                ('/yuristy/?src=statya', 'Проверенные юристы', 'Покупка жилья, наследство, налоги')],
    'dokumenty': [('/yuristy/?src=statya', 'Проверенные юристы', 'ВНЖ, модификация, документы'),
                  ('/gaidy/vnzh-posle-vremennoy-zashchity', 'ВНЖ после временной защиты', 'Гайд: какие есть варианты'),
                  ('/polezno/vremennaya-zashchita-v-ispanii-chto-dalshe-varianty-vnzh', 'Временная защита в 2027 году', 'Что дальше и какой ВНЖ выбрать'),  # 18.12.2026: серия ВНЖ
                  ('/shkoly/?src=statya', 'Языковые школы в Валенсии', 'Учёба, учебная виза, экзамены')],
    'transport': [('/poezdki/', 'Сервисы для поездок', 'Билеты, авто, отели, трансферы'),
                  ('/polezno/arenda-avto-v-ispanii-bez-kreditnoy-karty', 'Аренда авто без кредитной карты', 'Как взять машину в Испании'),
                  ('/rastamozhka/?src=statya', 'Растаможка авто', 'Перерегистрация машины в Испании')],
    'dengi': [('/polezno/bazovyy-schet-v-banke-ispanii-3-evro', 'Базовый счёт в банке за 3 €', 'Как открыть счёт в Испании'),
              ('/yuristy/?src=statya', 'Налоги и автономо', 'Юристы и налоговые специалисты'),
              ('/specialisty/', 'Все проверенные специалисты', 'Ипотека, страхование, документы')],
    'zhizn': [('/specialisty/', 'Проверенные специалисты', 'Юристы, ипотека, страхование'),
              ('/polezno/', 'Полезное о жизни в Испании', 'Разборы и инструкции'),
              ('/poezdki/', 'Сервисы для поездок', 'Билеты, авто, отели')],
}
LINKS_T = {'k': 'По теме статьи', 'rel': 'Читайте также', 'all_n': 'Все новости', 'all_p': 'Всё полезное'}


def topic_by_text(text):
    t = text.lower()
    best, bn = DEFAULT, 0
    for tp in TOPICS:
        n = len(re.findall(tp[2], t))
        if n > bn: best, bn = tp, n
    return best


def tinfo(key):
    for tp in TOPICS:
        if tp[0] == key: return tp
    return DEFAULT


_NEWS_CACHE = None


def news_index():
    """Все новости: slug, заголовок без даты, картинка, тема (по заголовку и началу текста)."""
    global _NEWS_CACHE
    if _NEWS_CACHE is not None: return _NEWS_CACHE
    out = []
    d = os.path.join(SAIT, 'novosti')
    for f in sorted(os.listdir(d), reverse=True):
        if not f.endswith('.html') or f == 'index.html': continue
        s = open(os.path.join(d, f), encoding='utf-8').read()
        m = re.search(r'<h1>(.*?)</h1>', s, re.S)
        if not m: continue
        t = re.sub(r'<.*?>', '', m.group(1))
        t = re.sub(r'^\d{1,2} [а-яё]+:\s*', '', t).strip()
        t = t[:1].upper() + t[1:]
        desc = re.search(r'<meta name="description" content="([^"]*)"', s)
        out.append({'slug': f[:-5], 'title': t, 'img': img_of(f[:-5]),
                    'topic': topic_by_text(t + ' ' + (desc.group(1) if desc else ''))[0]})
    _NEWS_CACHE = out
    return out


def img_of(slug):
    for d in ('img-wide', 'img'):
        if os.path.exists(os.path.join(SAIT, 'novosti', d, slug + '.jpg')):
            return '/novosti/%s/%s.jpg' % (d, slug)
    return ''


MON = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']


def article(s, rel, lang='ru'):
    """Редакционный вид для div.lay > article.card (новости и «Полезное»)."""
    is_news = rel.startswith('novosti/')
    T = TXT['uk' if lang == 'uk' else 'ru']
    a0 = s.find('<article class="card">')
    a1 = s.find('</article>', a0)
    if a0 < 0 or a1 < 0: return s
    art = s[a0 + len('<article class="card">'):a1]
    h1m = re.search(r'<h1>.*?</h1>', art, re.S)
    dm = re.search(r'<p class="date">(.*?)</p>', art, re.S)
    if not h1m or not dm: return s
    h1 = h1m.group(0)
    tagm = re.search(r'<a class="tag"[^>]*>(.*?)</a>', art[:h1m.start()])
    imgm = re.search(r'<img [^>]*>', art[:h1m.start()]) or (re.search(r'<img [^>]*>', art[h1m.end():dm.start()]))
    after = art[dm.end():]
    tg = re.findall(r'<a class="btn navy"[^>]*>.*?</a>', after[:4000], re.S)
    body = after
    for b in tg: body = body.replace(b, '', 1)
    body = body.strip()

    title_txt = re.sub(r'<.*?>', '', h1)
    if is_news:
        desc = re.search(r'<meta name="description" content="([^"]*)"', s)
        tp = topic_by_text(title_txt + ' ' + (desc.group(1) if desc else '') + ' ' + re.sub(r'<.*?>', ' ', body[:1500]))
    else:
        tp = tinfo(POLEZNO_TOPIC.get(tagm.group(1) if tagm else '', 'zhizn'))
        if lang == 'uk': tp = (tp[0], UA_TOPIC[tp[0]][0], tp[2], UA_TOPIC[tp[0]][1])
        if tagm: tp = (tp[0], tagm.group(1), tp[2], [tagm.group(1)] + [x for x in tp[3] if x != tagm.group(1)])

    # «Что делать» / «Коротко» — мягкая подложка
    body = re.sub(r'(<h2>Что делать</h2>\s*<(ol|ul)>.*?</\2>)', r'<div class="kga-todo">\1</div>', body, flags=re.S)

    date = dm.group(1)
    d_txt, _, rest = date.partition(' · ')
    m = re.search(r'(\d{1,2}) ([а-яё]+) (\d{4})', d_txt)
    if not m: m = re.search(r'(\d{1,2}) ([а-яёіїєґ]+) (\d{4})', d_txt)
    mons = UA_MON if (m and m.group(2) in UA_MON) else MON
    iso = '%s-%02d-%02d' % (m.group(3), mons.index(m.group(2)) + 1, int(m.group(1))) if m and m.group(2) in mons else ''
    place = rest.replace(T['name'] + ', ', '').replace(T['name'], '').strip(' ,') or T['city']
    hero = ''
    if imgm:
        slug = os.path.basename(rel)[:-5]
        src = img_of(slug) if is_news else ''
        im = imgm.group(0)
        if src: im = re.sub(r'src="[^"]*"', 'src="%s"' % src, im)
        im = re.sub(r'\sstyle="[^"]*"', '', im).replace('loading="lazy"', 'fetchpriority="high"')
        im = im.replace('alt=""', 'alt="%s"' % H.escape(title_txt, quote=True))
        hero = '<figure class="kga-hero">%s</figure>' % im

    sec, sec_href = (T['news'], '/novosti/') if is_news else (T['pol'], '/polezno/')
    tag_href = re.search(r'href="([^"]*)"', tagm.group(0)).group(1) if tagm else ''
    when = ('<time datetime="%s">%s</time>' % (iso, d_txt)) if iso else '<span>%s</span>' % d_txt
    new = (
        ('<p class="kga-kick"><a href="%s">%s</a><i></i>' % (sec_href, sec) + ('<a href="%s">%s</a></p>' % (tag_href, tp[1]) if tag_href else '<span>%s</span></p>' % tp[1]))
        + h1
        + '<p class="date kga-meta"><img src="/photo.jpeg" alt="" width="28" height="28"><b>%s</b><span class="sep"></span>%s<span class="sep"></span><span>%s</span></p>' % (T['name'], when, H.escape(place))
        + hero
        + ('<div class="kga-tg">' + ''.join(tg) + '</div>' if tg else '')
        + '<div class="kga-body">' + body + '</div>'
        + '<div class="kga-tags" aria-label="%s">' % T['tags'] + ''.join('<span>%s</span>' % t for t in tp[3]) + '</div>'
        + '<div class="kga-author"><img src="/photo.jpeg" alt="%s" width="64" height="64" loading="lazy"><div><b>%s</b>' % (T['name'], T['name'])
        + '<p>%s</p></div></div>' % (T['bio'] % ('<a href="%s">Kalmykov Group</a>' % ('/ua' if lang == 'uk' else '/')))  # подпись автора — решение 13.12.2026
    )
    s = s[:a0] + '<article class="card">' + new + s[a1:]

    # справа: «По теме статьи» (без ссылки на саму эту страницу)
    me = '/' + rel[:-5]
    links = [l for l in LINKS[tp[0]] if not l[0].split('?')[0].rstrip('/').endswith(me.rstrip('/'))][:3]
    if lang == 'uk':
        links = [(UA_LINKS[u][0] or u, UA_LINKS[u][1], UA_LINKS[u][2]) if u in UA_LINKS else (u, t, sb) for u, t, sb in links]
    lk = ''.join('<a href="%s"><span>%s<small>%s</small></span></a>' % l for l in links)
    if '</aside>' in s and 'kga-links' not in s:
        s = s.replace('</aside>', '<div class="card kga-links"><p class="k">%s</p>%s</div>\n</aside>' % (T['k'], lk), 1)

    # под статьёй: «Читайте также» — 3 свежие новости той же темы с фото
    slug = os.path.basename(rel)[:-5]
    allnews = [n for n in news_index() if n['slug'] != slug and n['img']]
    if lang == 'uk':  # 11.12.2026: в украинских статьях — только новости, у которых есть украинский заголовок
        ua_fix(''); allnews = [n for n in allnews if n['title'] in _UA_D] or allnews
    same = [n for n in allnews if n['topic'] == tp[0]]
    pick = (same + [n for n in allnews if n not in same])[:3]
    if pick and 'kga-rel' not in s:
        cards = ''.join('<a href="/novosti/%s"><img src="%s" alt="" loading="lazy"><span>%s</span><b>%s</b></a>'
                        % (n['slug'], n['img'], (UA_TOPIC[n['topic']][0] if lang == 'uk' else tinfo(n['topic'])[1]), H.escape(n['title'])) for n in pick)
        rel_html = ('<section class="kga-rel" aria-label="%s"><h2>%s<a href="/novosti/">%s</a></h2><div class="kga-grid">%s</div></section>\n'
                    % (T['rel'], T['rel'], T['alln'], cards))
        i = s.find('</aside></div>')
        if i > 0:
            i += len('</aside></div>')
            s = s[:i] + '\n' + rel_html + s[i:]
    return s.replace('<body class="kgs">', '<body class="kgs kga">', 1)


TPK = re.compile(r'https?://(?:([a-z0-9-]+)\.)?tpk\.ro/([A-Za-z0-9]+)(?:\?erid=([A-Za-z0-9]+))?')


def retp(s):
    """10.12.2026: короткие ссылки Travelpayouts *.tpk.ro → наш адрес /go/tp/… (Avast блокирует домен tpk.ro)."""
    return TPK.sub(lambda m: 'https://kalmykovgroup.com/go/tp/%s/%s%s' % (m.group(1) or '_', m.group(2), ('?erid=' + m.group(3)) if m.group(3) else ''), s)


def strip(s):
    """Убирает добавки v2 (шапку, стили, класс) — для сборщиков, которые берут русскую страницу как образец перевода."""
    iz = re.search(r'<!--iz:([\w-]+) ', s)   # 29.12.2026: страница заявки в новом виде, образец лежит отдельно (tools/zayavki_vid.py)
    if iz: s = open(os.path.join(ROOT, 'tools', 'zayavki_src', iz.group(1) + '.html'), encoding='utf-8').read()
    if '<!--nvc-->' in s:   # 29.12.2026: новый вид (tools/novyy_vid.py)
        import novyy_vid; s = novyy_vid.ubrat(s)
    if MARK not in s: return s
    s = re.sub(r'<header class="kg-top">.*?</header>', '', s, count=1, flags=re.S)
    s = re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2\?family=Manrope[^"]*"><link rel="stylesheet" href="/kg-article.css\?v=[^"]*">', '', s, count=1)
    s = s.replace(MARK, '', 1).replace(' class="kgs"', '', 1).replace('class="kgs ', 'class="', 1)
    return s


def process(rel):
    p = os.path.join(SAIT, rel)
    s = open(p, encoding='utf-8').read()
    if MARK in s or '<body' not in s or '/zayavki.css' in s: return False   # zayavki.css — новый вид 29.12.2026, шапка своя
    if 'class="kga"' in s:  # пробная страница 10.12 — убрать старую шапку, собрать заново нельзя: исходник уже переставлен
        s = s.replace('<body class="kga">', '<body class="kgs kga">', 1)
        s = s.replace('/kg-article.css?v=1', '/kg-article.css?v=' + CSS_V)
        s = s.replace('</head>', MARK + '</head>', 1)
        open(p, 'w', encoding='utf-8').write(s); return True
    lang = lang_of(rel, s)
    # 1. стили
    css = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap">'
           '<link rel="stylesheet" href="/kg-article.css?v=%s">' % CSS_V)
    s = s.replace('</head>', css + MARK + '</head>', 1)
    # 2. body + шапка
    hdr = header(rel, s, lang)
    m = re.search(r'<body([^>]*)>', s)
    attrs = m.group(1)
    if 'class="' in attrs:
        attrs = attrs.replace('class="', 'class="kgs ', 1)
    else:
        attrs += ' class="kgs"'
    s = s[:m.start()] + '<body%s>' % attrs + hdr + s[m.end():]
    # старый переключатель языков в верхней строке статей EN/ES больше не нужен (он теперь в шапке)
    s = re.sub(r'(<div class="topbar">.*?)<nav class="langsw"[^>]*>.*?</nav>', r'\1', s, count=1, flags=re.S)
    # эмодзи в начале заголовков разделов (юристы и др.) — правило Евгения 03.12.2026: без эмодзи-плашек
    s = re.sub(r'(<section class="yc"><h2>)[^\w<]+\s*', r'\1', s)
    # 3. статьи
    if rel.startswith(('novosti/', 'polezno/')) and '<div class="lay"><article class="card">' in s:
        s = s.replace('<body class="kgs">', '<body class="kgs">', 1)
        s = article(s, rel, lang)
    if lang == 'uk':  # 11.12.2026: всё, что дописано после перевода (меню, гайды, «Читайте також»), — тоже по-украински
        s = ua_fix(s)
    open(p, 'w', encoding='utf-8').write(s)
    return True


_UA_D = None


def ua_fix(s):
    global _UA_D
    import ua_build, json as _j
    if _UA_D is None:
        d = _j.load(open(os.path.join(SAIT, '_i18n', 'ua.json'), encoding='utf-8'))
        t = os.path.join(SAIT, '_i18n', 'ua-titles.json')
        tt = _j.load(open(t, encoding='utf-8')) if os.path.exists(t) else {}
        dd = dict(tt)
        for k, v in tt.items():  # заголовки новостей без даты впереди (так их показывает «Читайте також»)
            k2 = re.sub(r'^\d{1,2} [а-яё]+:\s*', '', k).strip(); v2 = re.sub(r'^\d{1,2} [а-яіїєґʼ\']+:\s*', '', v).strip()
            if k2 and v2: dd.setdefault(k2[:1].upper() + k2[1:], v2[:1].upper() + v2[1:])
        dd.update(d); _UA_D = dd
    return ua_build.translate(s, _UA_D)[0]


def all_pages():
    for dp, dn, fn in os.walk(SAIT):
        r = os.path.relpath(dp, SAIT)
        if r != '.' and any(part.startswith(SKIP_DIRS) for part in r.split(os.sep)): continue
        for f in fn:
            if not f.endswith('.html'): continue
            rel = os.path.normpath(os.path.join(r, f)).replace(os.sep, '/')
            if rel in SKIP: continue
            yield rel


def retp_all():
    n = 0
    for dp, dn, fn in os.walk(SAIT):
        r = os.path.relpath(dp, SAIT)
        if r.split(os.sep)[0] in ('functions',): continue
        for f in fn:
            if not f.endswith(('.html', '.md', '.json', '.js', '.txt')): continue
            p = os.path.join(dp, f)
            try: s = open(p, encoding='utf-8').read()
            except Exception: continue
            if 'tpk.ro' not in s: continue
            t = retp(s)
            if t != s: open(p, 'w', encoding='utf-8').write(t); n += 1
    return n


def run_all():
    print('kg_v2: ссылки tpk.ro заменены в файлах', retp_all())
    n = 0
    for rel in all_pages():
        try:
            if process(rel): n += 1
        except Exception as e:  # одна кривая страница не должна ломать сборку
            print('kg_v2: пропуск', rel, e)
    print('kg_v2: обновлено страниц', n)
    try:  # 13.12.2026: второй дизайнерский проход — список новостей, каталог «Полезного», содержание статей (tools/kg_v3.py)
        import kg_v3; kg_v3.polish_all()
    except Exception as e: print('kg_v3:', e)
    try:  # 11.12.2026: связь языковых версий (hreflang) — одинаковый полный набор на всех версиях страницы
        import hreflang_fix; hreflang_fix.main()
    except Exception as e: print('hreflang_fix:', e)
    print('kg_v2: переключатель языков по переводам обновлён на страницах', langsw_all())
    try:  # 29.12.2026: страницы заявок в новом виде (tools/zayavki_vid.py)
        import zayavki_vid; zayavki_vid.run_all()
    except Exception as e: print('ОШИБКА zayavki_vid:', repr(e))
    try:  # 29.12.2026: новости, статьи и все остальные страницы в новом виде (tools/novyy_vid.py)
        import novyy_vid; novyy_vid.run_all()
    except Exception as e: print('ОШИБКА novyy_vid:', repr(e))
    try:  # 01.01.2027: Telegram-каналы внизу страниц услуг и после заявки (tools/kanaly_niz.py), всегда последним
        import kanaly_niz; kanaly_niz.run_all()
    except Exception as e: print('ОШИБКА kanaly_niz:', repr(e))
    try:  # 18.12.2026: карта сайта по языкам и разделам (sait/sitemap-*.xml)
        import sitemap_razdely; sitemap_razdely.main()
    except Exception as e: print('sitemap_razdely:', e)
    try:  # 22.12.2026: языки ссылок и подписей — самым последним шагом. Раньше проверка шла ДО шапки, и меню украинских страниц партнёров снова вело на русские
        import ssylki_yazyk; print('ssylki_yazyk: поправлено страниц', ssylki_yazyk.run())
    except Exception as e: print('ssylki_yazyk:', e)
    return n


def langsw_all():
    """16.12.2026: у страниц с переводами (hreflang) кнопки RU/UA/EN/ES шапки ведут на ту же страницу на другом языке."""
    n = 0
    for rel in all_pages():
        p = os.path.join(SAIT, rel)
        s = open(p, encoding='utf-8').read()
        m = re.search(r'(<header class="kg-top">.*?<nav class="langsw"[^>]*>)(.*?)(</nav>)', s, re.S)
        if not m or 'hreflang="' not in s[:s.find('</head>')]: continue
        alt = {a: re.sub(r'^https://kalmykovgroup\.com', '', b) for a, b in re.findall(r'<link rel="alternate" hreflang="([a-z]+)" href="([^"]+)"', s[:s.find('</head>')])}
        if len(alt) < 2: continue
        new = re.sub(r'(<a(?: class="on")? href=")([^"]*)(" lang="(\w+)">)', lambda mm: mm.group(1) + alt.get(mm.group(4), mm.group(2)) + mm.group(3), m.group(2))
        if new != m.group(2):
            s = s[:m.start(2)] + new + s[m.end(2):]
            open(p, 'w', encoding='utf-8').write(s); n += 1
    return n


if __name__ == '__main__':
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            rel = os.path.relpath(os.path.abspath(a), SAIT).replace(os.sep, '/')
            print(rel, process(rel))
    else:
        run_all()
