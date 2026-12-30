#!/usr/bin/env python3
# Раздел «Полезное» на сайте kalmykovgroup.com/polezno/ (решение Евгения 21.11.2026: «да, и задачу под статьи»).
# Статья = ответ на вопрос, который люди ищут в Google годами (не новость). Делаются из снятых роликов и постов.
# Источник: sait/polezno/_src/<адрес>.md — шапка «ключ: значение» до строки «---», дальше текст:
#   «## Заголовок», абзацы через пустую строку, «- пункт», «1. шаг», «> жёлтая плашка», **жирный**, [текст](ссылка)
# Ключи шапки: title, description, date (ГГГГ-ММ-ДД), tema (Аренда/Документы/Деньги/Транспорт/Жизнь…),
#   partner (адрес страницы партнёра без «/», например yuristy — кнопка появится, когда страница есть), video (id YouTube)
# Запуск: python3 tools/polezno_build.py — делает страницы, список /polezno/, блок «Полезное» на главной, sitemap.xml
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from novosti_design2 import redesign_polezno, redesign_index  # 23.11.2026 новый вид
import re, html, json, datetime, urllib.parse
from pathlib import Path
DRIVE = ''  # 23.11.2026: Travelpayouts Drive ОТКЛЮЧЁН — перекидывал людей на Яндекс Путешествия (Targeted Offers). Не возвращать

SITE = Path(__file__).resolve().parent.parent / 'sait'
DIR = SITE / 'polezno'
SRC = DIR / '_src'
BASE = 'https://kalmykovgroup.com'
TG_SITE = 'https://t.me/+ulrttlJoXAM0ZWM8'   # пригласительная «Сайт — статьи» канала новостей (02.12.2026)
MONTHS = ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря']
GAIDY = [  # большие гайды с PDF (раздел /gaidy/, делались вручную)
    ('/gaidy/shtrafy-v-ispanii', 'Штрафы в Испании: 15 самых частых'),
    ('/gaidy/vnzh-posle-vremennoy-zashchity', 'Временная защита → ВНЖ на 4 года'),
    ('/gaidy/lovushki-arendy-v-ispanii', '17 ловушек аренды'),
    ('/gaidy/pochemu-slozhno-snyat-kvartiru-v-ispanii', 'Почему сложно снять квартиру'),
    ('/gaidy/gde-zhit-v-ispanii-klimat-i-arenda', 'Где жить: климат и цены аренды'),
]

def esc(s): return html.escape(s, quote=True)

def inline(s):
    s = esc(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    def link(m):
        url = html.unescape(m.group(2))
        ext = url.startswith('http') and 'kalmykovgroup.com' not in url
        if url.startswith('/go/') or re.match(r'https://(?:tp\.media/|[a-z0-9-]+\.tpk\.ro/|(?:www\.)?kalmykovgroup\.com/go/|addrevenue\.io/|www\.awin1\.com/|(?:www\.)?aviasales\.com/|www\.discovercars\.com/)', url):  # 09.12.2026: партнёрские /go/ в тексте — новая вкладка и rel=sponsored
            return f'<a href="{esc(url)}" target="_blank" rel="sponsored noopener">{m.group(1)}</a>'
        return f'<a href="{esc(url)}"' + (' target="_blank" rel="noopener"' if ext else '') + f'>{m.group(1)}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, s)

def parse(path):
    text = path.read_text(encoding='utf-8').replace('\r\n', '\n').replace('﻿', '')
    head, _, body = text.partition('\n---\n')
    meta = {}
    for l in head.split('\n'):
        if ':' in l:
            k, v = l.split(':', 1); meta[k.strip().lower()] = v.strip()
    meta['slug'] = path.stem
    meta['body'] = body.strip()
    meta.setdefault('tema', 'Жизнь')
    meta.setdefault('date', datetime.date.today().isoformat())
    return meta

def foto(alt, src):
    """Своё фото в статье: размеры в коде (страница не прыгает), ленивая загрузка, подпись под снимком."""
    p = SITE / src.lstrip('/')
    if not p.exists(): print('ФОТО НЕТ:', src); return ''
    d = p.read_bytes(); i = 2; w = h = 0      # ширина и высота из заголовка JPEG, без Pillow (на GitHub его может не быть)
    while i < len(d) - 9:
        mk, ln = d[i + 1], int.from_bytes(d[i + 2:i + 4], 'big')
        if mk in (0xC0, 0xC1, 0xC2): h, w = int.from_bytes(d[i + 5:i + 7], 'big'), int.from_bytes(d[i + 7:i + 9], 'big'); break
        i += 2 + ln
    return (f'<figure class="foto" style="margin:18px 0"><img src="{src}" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy" '
            f'style="display:block;width:100%;height:auto;max-height:560px;object-fit:cover;border-radius:14px">'
            f'<figcaption style="font-size:13px;opacity:.7;margin-top:6px">{esc(alt)}</figcaption></figure>')

def og_foto(fn):
    """Есть своё фото в статье — оно же картинка для соцсетей и мессенджеров вместо общей og.jpg."""
    def w(*a, **k):
        s = fn(*a, **k)
        m = re.search(r'<figure class="foto"[^>]*><img src="([^"]+)"', s)
        if not m: return s
        # 24.12.2026: картинка и в разметке Article/NewsArticle, иначе Google её не берёт
        s = re.sub(re.escape(BASE) + r'/og(-en|-es|-ua)?\.jpg', BASE + m.group(1), s, count=1)
        return s if '"image"' in s else re.sub(r'("dateModified": )', lambda x: f'"image": ["{BASE}{m.group(1)}"], ' + x.group(1), s, count=1)
    return w

def render(body):
    out, block, kind = [], [], None
    def flush():
        nonlocal block, kind
        if not block: return
        if kind == 'p': out.append('<p>' + '<br>'.join(inline(x) for x in block) + '</p>')
        elif kind == 'ul': out.append('<ul>' + ''.join(f'<li>{inline(x)}</li>' for x in block) + '</ul>')
        elif kind == 'ol': out.append('<ol class="steps">' + ''.join(f'<li>{inline(x)}</li>' for x in block) + '</ol>')
        elif kind == 'table':
            rs = [[c.strip() for c in x.strip('|').split('|')] for x in block if not re.fullmatch(r'[|\s:-]+', x)]
            td = 'style="text-align:left;padding:9px 10px;border-bottom:1px solid #E3E8EF;vertical-align:top"'
            row = lambda r, t: '<tr>' + ''.join(f'<{t} {td}>{inline(c)}</{t}>' for c in r) + '</tr>'
            out.append('<div style="overflow-x:auto;margin:14px 0"><table style="border-collapse:collapse;width:100%;font-size:15px">'
                       + row(rs[0], 'th') + ''.join(row(r, 'td') for r in rs[1:]) + '</table></div>')
        elif kind == 'box': out.append('<div class="box">' + '<br>'.join(inline(x) for x in block) + '</div>')
        block, kind = [], None
    for raw in body.split('\n'):
        l = raw.strip()
        if not l: flush(); continue
        if l.startswith('### '): flush(); out.append(f'<h3>{inline(l[4:])}</h3>'); continue  # 26.11.2026: вопросы FAQ
        m = re.fullmatch(r'!\[([^\]]+)\]\((/foto/[\w./-]+)\)', l)   # 18.12.2026: наши фото «![подпись](/foto/файл.jpg)», подпись = alt для Google Картинок
        if m: flush(); out.append(foto(m.group(1), m.group(2))); continue
        if l.startswith('|') and l.endswith('|'):   # 18.12.2026: таблицы «| a | b |», первая строка — шапка
            if kind != 'table': flush(); kind = 'table'
            block.append(l); continue
        if kind == 'table': flush()
        if l.startswith('## '): flush(); out.append(f'<h2>{inline(l[3:])}</h2>'); continue
        m = re.match(r'^(- |• |\d+[.)] |> )(.*)', l)
        k = {'- ': 'ul', '• ': 'ul', '> ': 'box'}.get(m.group(1), 'ol') if m else 'p'
        if k != kind: flush(); kind = k
        block.append(m.group(2) if m else l)
    flush()
    return '\n'.join(out)

FAQ_RE = re.compile(r'(частые вопросы|часто задаваемые|часті питання|часті запитання|поширені питання|faq|frequently asked|preguntas frecuentes|veelgestelde vragen|häufige fragen)', re.I)

def faq_ld(body):
    # 26.11.2026 (SEO, решение Евгения «раскручиваем через Google»): блок «## Частые вопросы» + «### Вопрос» + ответ
    # превращается в разметку FAQPage — Google может показывать вопросы прямо в выдаче
    qa, on, q, ans = [], False, None, []
    def push():
        if q and ans: qa.append({'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': ' '.join(ans)}})
    for raw in body.split('\n'):
        l = raw.strip()
        if l.startswith('## ') and not l.startswith('### '):
            push(); q, ans = None, []; on = bool(FAQ_RE.search(l)); continue
        if not on: continue
        if l.startswith('### '): push(); q, ans = re.sub(r'\*\*', '', l[4:]).strip(), []; continue
        if l and q:
            t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', re.sub(r'\*\*', '', re.sub(r'^(- |• |\d+[.)] |> )', '', l)))
            ans.append(t)
    push()
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': qa} if len(qa) >= 2 else None

MONTHS_UA = ['січня','лютого','березня','квітня','травня','червня','липня','серпня','вересня','жовтня','листопада','грудня']

def date_ru(iso, lang='ru'):
    d = datetime.date.fromisoformat(iso[:10]); return f'{d.day} {(MONTHS_UA if lang == "uk" else MONTHS)[d.month-1]} {d.year}'

def wa(text): return 'https://wa.me/34624916605?text=' + urllib.parse.quote(text)

# 04.12.2026 (Евгений): статьи продают платные гайды. Ключ шапки «gaid: priehal | arendagaid | videogaid» (через запятую),
# нет ключа — по теме: Аренда → гайд по аренде и видеогайд, Документы → «Приехал в Испанию». Ссылка /go/<ключ>?src=st → бот
GAID_BOX = {
    'priehal': ('📗', 'Гайд «Приехал в Испанию: что делать по порядку»', 'Защита, NIE и TIE, прописка, врач, банк, школа, работа и права. Все телефоны и адреса на одной странице, на русском и украинском', '19 € · купить в Telegram-боте'),
    'arendagaid': ('📘', 'Гайд «Аренда жилья в Испании»', 'Как проверить хозяина и квартиру, что должно быть в договоре, сколько денег нужно на заезд, как вернуть залог при выезде. Чек-лист для печати', '19 € · купить в Telegram-боте'),
    'fallasgaid': ('🔥', 'Гайд «Фальяс 2027 в Валенсии»', 'Календарь по дням, как смотреть масклету, маршрут по лучшим фальям, Ночь огня и сожжение, где жить и как передвигаться. С живыми фото, на русском и украинском', '4,95 € до 31 января (потом 9 €) · купить в Telegram-боте'),
    'videogaid': ('🎬', 'Видеогайд «Договор без ловушек»', '6 видео, таблица с калькулятором залога, чек-лист, словарик, фразы хозяину на испанском и учебный договор. Проверяете свой договор аренды сами, за один вечер', '29 € · купить в Telegram-боте'),
}
GAID_BOX.update({  # 10.12.2026: ещё 5 гайдов
    'pokupkagaid': ('🏠', 'Гайд «Покупка жилья в Испании 2027»', 'Гайд на 17 страниц и калькулятор расходов. Налоги по всем 17 регионам, ипотека, проверки до задатка и день у нотариуса', '19 € · купить в Telegram-боте'),
    'poiskgaid': ('🔑', 'Таблица поиска квартиры', 'Сравнение до 30 квартир по баллам, деньги на въезд, вопросы на просмотре, документы арендатора и права арендатора по закону 2027 года', '5 € · купить в Telegram-боте'),
    'hozyaingaid': ('📊', 'Таблица хозяина квартиры', 'Аренда по месяцам, расходы, амортизация, налог для резидентов и нерезидентов, ремонт за 15 дней и правила 2027 года', '9 € · купить в Telegram-боте'),
    'ispanskiygaid': ('🗣', 'Испанский для жизни в Испании', '100 фраз для врача, аптеки, банка, аренды, школы и миграционной службы, с произношением русскими буквами', '6 € · купить в Telegram-боте'),
    'delegaid': ('🎓', 'Шпаргалка «Экзамен DELE A2 2027»', 'Полный пробный экзамен с аудио и ответами, шаблоны писем, 3 фото с диалогами для устной части, словарик и план на 28 дней. На русском и украинском', '7 € · купить в Telegram-боте'),
    'valenciagaid': ('🌴', 'Валенсия за 3 дня', 'Маршрут по часам на 3 дня, еда, транспорт, Фальяс 2027, бюджет и планировщик поездки', '6 € · купить в Telegram-боте'),
})
GAID_BY_TEMA = {'Аренда': ['arendagaid', 'poiskgaid', 'videogaid'], 'Документы': ['priehal', 'ispanskiygaid'], 'Покупка': ['pokupkagaid', 'hozyaingaid'], 'Деньги': ['hozyaingaid'], 'Поездки': ['valenciagaid'], 'Жизнь': ['ispanskiygaid']}
# 06.12.2026: витрина Amazon (подборка «Primer piso en España») — в статьях про аренду и быт, с пометкой «партнёрская ссылка»
AMAZON_SHOP = 'https://www.amazon.es/shop/kalmykov.rieltor.valencia'
AMAZON_TEMY = {'Аренда', 'Быт', 'Жизнь', 'Покупка', 'Оренда', 'Життя'}
def amazon_box(a, lang='ru'):
    if a.get('tema', '') not in {'Аренда', 'Оренда', 'Быт', 'Покупка'} and not re.search(r'otklyucheniya|kvartir|hozyain|zalog|pereezd', a.get('slug', '')): return ''
    if lang == 'uk':
        return ('<div class="card" style="border:1px solid #E3E8EF"><h2 style="margin-top:0">🛒 Що купити в орендовану квартиру</h2>'
            '<p style="margin:0 0 12px">Осушувач від вогкості, обігрівач на зиму, вентилятор на літо, ущільнювачі для вікон, подовжувачі й перехідники. '
            'Зібрали перевірені речі з добрими відгуками в одну добірку на Amazon Іспанії, з доставкою додому</p>'
            f'<a class="go" href="{AMAZON_SHOP}?src=st" target="_blank" rel="sponsored noopener">Відкрити добірку на Amazon →</a>'
            '<p style="margin:10px 0 0;font-size:13px;color:#667085">Партнерське посилання: ціна для вас та сама, Amazon платить нам невеликий відсоток</p></div>\n')
    return ('<div class="card" style="border:1px solid #E3E8EF"><h2 style="margin-top:0">🛒 Что купить в съёмную квартиру</h2>'
            '<p style="margin:0 0 12px">Осушитель от сырости, обогреватель на зиму, вентилятор на лето, уплотнители для окон, удлинители и переходники. '
            'Собрали проверенные вещи с хорошими отзывами в одну подборку на Amazon Испании, с доставкой на дом</p>'
            f'<a class="go" href="{AMAZON_SHOP}?src=st" target="_blank" rel="sponsored noopener">Открыть подборку на Amazon →</a>'
            '<p style="margin:10px 0 0;font-size:13px;color:#667085">Партнёрская ссылка: цена для вас та же, Amazon платит нам небольшой процент</p></div>\n')

# 08.12.2026: AliExpress (CJ) — блок в КАЖДОЙ статье, раздел подбирается по теме. Ссылки /go/ali* со счётчиком, кука 3 дня:
# засчитывается любая покупка за 3 дня после перехода, поэтому ведём на раздел, а не на один товар
ALI = {
    'alitech': (('🔋', 'Пауэрбанки, фонари и зарядки', 'Пауэрбанки, налобные фонари, кемпинговые лампы и зарядки для телефона на AliExpress обычно в 2–3 раза дешевле, чем в магазинах Испании'),
                ('🔋', 'Павербанки, ліхтарі та зарядки', 'Павербанки, налобні ліхтарі, кемпінгові лампи та зарядки для телефона на AliExpress зазвичай у 2–3 рази дешевші, ніж у магазинах Іспанії')),
    'alidom': (('🏠', 'Мелочи для дома дешевле', 'Органайзеры, крючки, уплотнители для окон, ночники, коврики и всё, чего не хватает в съёмной квартире. На AliExpress то же самое заметно дешевле'),
               ('🏠', 'Дрібниці для дому дешевше', 'Органайзери, гачки, ущільнювачі для вікон, нічники, килимки й усе, чого бракує в орендованій квартирі. На AliExpress те саме помітно дешевше')),
    'aliavto': (('🚗', 'Автотовары с AliExpress', 'Держатели для телефона, видеорегистраторы, чехлы на сиденья, зарядки в прикуриватель и аптечки. Часто в разы дешевле, чем на заправках и в автосалонах'),
                ('🚗', 'Автотовари з AliExpress', 'Тримачі для телефона, відеореєстратори, чохли на сидіння, зарядки в прикурювач і аптечки. Часто в рази дешевше, ніж на заправках і в автосалонах')),
    'alinovym': (('🎁', 'Подарки на AliExpress', 'Игрушки, гаджеты, украшения и мелочи на подарок. Новым покупателям AliExpress даёт скидки на первый заказ, заказывать лучше заранее'),
                 ('🎁', 'Подарунки на AliExpress', 'Іграшки, гаджети, прикраси й дрібниці на подарунок. Новим покупцям AliExpress дає знижки на перше замовлення, замовляти краще заздалегідь')),
    'alisklad': (('📦', 'AliExpress со склада в Испании', 'Часть товаров AliExpress лежит на складах в Испании и приезжает за несколько дней, без долгого ожидания из Китая'),
                 ('📦', 'AliExpress зі складу в Іспанії', 'Частина товарів AliExpress лежить на складах в Іспанії й приїжджає за кілька днів, без довгого очікування з Китаю')),
}
def ali_key(a):
    t = (a.get('slug', '') + ' ' + a.get('title', '')).lower()
    if re.search(r'otklyucheniya|kemping|svet|esim|fonar', t): return 'alitech'
    if 'kofemashin' in t: return 'alidom'   # 29.12.2026: «mashin» ловило кофемашины и ставило автотовары
    if re.search(r'avto|mayachok|mashin|lodk', t): return 'aliavto'
    if re.search(r'podark|korol|rozhdestv|novyy-god', t): return 'alinovym'
    if a.get('tema', '') in {'Аренда', 'Оренда', 'Быт', 'Покупка'} or re.search(r'kvartir|hozyain|zalog|pereezd|propisk', t): return 'alidom'
    return None   # 17.12.2026: AliExpress только по теме статьи
def ali_box(a, lang='ru'):
    k = ali_key(a)
    if not k: return ''
    i, t, d = ALI[k][1 if lang == 'uk' else 0]
    btn = 'Дивитися на AliExpress' if lang == 'uk' else 'Смотреть на AliExpress'
    btn2 = 'Знижки новим покупцям' if lang == 'uk' else 'Скидки новым покупателям'
    note = ('Партнерське посилання: ціна для вас та сама, AliExpress платить нам невеликий відсоток' if lang == 'uk'
            else 'Партнёрская ссылка: цена для вас та же, AliExpress платит нам небольшой процент')
    second = '' if k == 'alinovym' else f' <a class="go" href="/go/alinovym?src=st" target="_blank" rel="sponsored noopener" style="background:#fff;color:#101F3B;border:1px solid #101F3B">{btn2} →</a>'
    return (f'<div class="card" style="border:1px solid #E3E8EF"><h2 style="margin-top:0">{i} {esc(t)}</h2>'
            f'<p style="margin:0 0 12px">{esc(d)}</p>'
            f'<a class="go" href="/go/{k}?src=st" target="_blank" rel="sponsored noopener">{btn} →</a>{second}'
            f'<p style="margin:10px 0 0;font-size:13px;color:#667085">{note}</p></div>\n')

# 09.12.2026 (Евгений: «чтобы на разных статьях была реклама разных партнёрств»): второй блок покупок — партнёр по теме статьи,
# нет темы — по адресу статьи (детерминированно), чтобы в разных статьях стояли разные партнёры. Ключ шапки «partner_box: <ключ>» перебивает выбор.
# Ссылки — наши /go/<ключ> со счётчиком (sait/functions/go/[key].js)
PBOX = {
    # 29.12.2026: De'Longhi ES (Tradedoubler), только сайт и статьи
    'delonghi': (('☕', "Кофемашины De'Longhi", "В официальном магазине De'Longhi в Испании есть автоматы на зёрнах, рожковые и капсульные кофемашины. Сайт на испанском, доставка бесплатная от 49 €, вернуть покупку можно в течение 30 дней", "Смотреть De'Longhi", "De'Longhi"),
                 ('☕', "Кавомашини De'Longhi", "В офіційному магазині De'Longhi в Іспанії є автомати на зернах, ріжкові й капсульні кавомашини. Сайт іспанською, доставка безкоштовна від 49 €, повернути покупку можна протягом 30 днів", "Дивитися De'Longhi", "De'Longhi")),
    # 28.12.2026: Expondo ES (Webgains), 7 %
    'expondo': (('🍳', 'Оборудование для кафе, мастерской и салона', 'В магазине Expondo есть столы и техника для кухни, инструмент для мастерской, мебель для офиса и салона. Доставка по Испании бесплатная', 'Смотреть на Expondo', 'Expondo'),
                ('🍳', 'Обладнання для кафе, майстерні та салону', 'У магазині Expondo є столи й техніка для кухні, інструмент для майстерні, меблі для офісу та салону. Доставка по Іспанії безкоштовна', 'Дивитися на Expondo', 'Expondo')),
    # 21.12.2026: HONOR ES (Awin), 5 %
    'honor': (('📱', 'Смартфоны, ноутбуки и часы HONOR', 'Официальный магазин HONOR в Испании: телефоны, планшеты, ноутбуки, умные часы и наушники с доставкой по стране. Скидки и промокоды меняются каждый месяц', 'Смотреть HONOR', 'HONOR'),
              ('📱', 'Смартфони, ноутбуки й годинники HONOR', 'Офіційний магазин HONOR в Іспанії: телефони, планшети, ноутбуки, розумні годинники й навушники з доставкою по країні. Знижки та промокоди змінюються щомісяця', 'Дивитися HONOR', 'HONOR')),
    'tehnika': (('📱', 'Телефоны и гаджеты Xiaomi, OPPO, Vivo', 'Телефоны, планшеты, роутеры, роботы-пылесосы и экшн-камеры в интернет-магазине Gshopper, в том числе модели, которых нет в магазинах Испании. Перед покупкой сравните цену с испанскими магазинами', 'Смотреть на Gshopper', 'Gshopper'),
                ('📱', 'Телефони й гаджети Xiaomi, OPPO, Vivo', 'Телефони, планшети, роутери, роботи-пилососи й екшн-камери в інтернет-магазині Gshopper, зокрема моделі, яких немає в магазинах Іспанії. Перед покупкою порівняйте ціну з іспанськими магазинами', 'Дивитися на Gshopper', 'Gshopper')),
    'odezhda': (('👗', 'Недорогая женская одежда с доставкой в Испанию', 'Блузки, платья, брюки, худи и верхняя одежда в интернет-магазине Newchic, примерно от 14 до 42 долларов за вещь. Доставляют по Испании и всей Европе', 'Смотреть на Newchic', 'Newchic'),
                ('👗', 'Недорогий жіночий одяг з доставкою в Іспанію', 'Блузки, сукні, штани, худі й верхній одяг в інтернет-магазині Newchic, приблизно від 14 до 42 доларів за річ. Доставляють по Іспанії та всій Європі', 'Дивитися на Newchic', 'Newchic')),
    'kosmetika': (('🎀', 'Натуральная косметика и подарочные наборы', 'Веганская косметика и готовые подарочные наборы Vixxar с доставкой по Испании. Удобно, когда нужен подарок, а времени ходить по магазинам нет', 'Смотреть на Vixxar', 'Vixxar'),
                  ('🎀', 'Натуральна косметика й подарункові набори', 'Веганська косметика та готові подарункові набори Vixxar з доставкою по Іспанії. Зручно, коли потрібен подарунок, а часу ходити магазинами немає', 'Дивитися на Vixxar', 'Vixxar')),
    'petgood': (('🦴', 'Корм и всё для питомца с доставкой', 'Корм, лакомства, лежанки и игрушки для собак и кошек в магазине Petgood. Привозят по Испании, не нужно тащить мешки корма из супермаркета', 'Смотреть на Petgood', 'Petgood'),
                ('🦴', 'Корм і все для улюбленця з доставкою', 'Корм, ласощі, лежанки й іграшки для собак і котів у магазині Petgood. Привозять по Іспанії, не треба тягати мішки корму із супермаркету', 'Дивитися на Petgood', 'Petgood')),
    'fit2trip': (('🧳', 'Страховка в поездку онлайн', 'Если едете из Испании в другую страну, медицинскую страховку на поездку можно оформить онлайн за пару минут в Fit 2 Trip. Полис придёт на почту', 'Оформить страховку', 'Fit 2 Trip'),
                 ('🧳', 'Страховка в подорож онлайн', 'Якщо їдете з Іспанії в іншу країну, медичну страховку на поїздку можна оформити онлайн за кілька хвилин у Fit 2 Trip. Поліс прийде на пошту', 'Оформити страховку', 'Fit 2 Trip')),
    'nordpass': (('🔑', 'Все пароли в одном надёжном месте', 'Когда у вас десяток кабинетов (банк, Cl@ve, налоговая, школа, коммуналка), пароли легко потерять. NordPass хранит их надёжно и подставляет сам', 'Попробовать NordPass', 'NordPass'),
                 ('🔑', 'Усі паролі в одному надійному місці', 'Коли у вас десяток кабінетів (банк, Cl@ve, податкова, школа, комуналка), паролі легко загубити. NordPass зберігає їх надійно й підставляє сам', 'Спробувати NordPass', 'NordPass')),
    'talkual': (('🥕', 'Фрукты и овощи с фермы', 'Talkual привозит коробки фруктов и овощей прямо с испанских ферм, с доставкой на дом по Испании', 'Смотреть Talkual', 'Talkual'),
                ('🥕', 'Фрукти й овочі з ферми', 'Talkual привозить коробки фруктів і овочів просто з іспанських ферм, з доставкою додому по Іспанії', 'Дивитися Talkual', 'Talkual')),
    # 10.12.2026: English Army — духи, украшения, одежда (НЕ английский)
    'englisharmy': (('💄', 'Духи, украшения и одежда', 'В English Army продают духи известных марок, серьги, цепочки и одежду, с доставкой по Испании и ЕС', 'Смотреть English Army', 'English Army'),
                    ('💄', 'Парфуми, прикраси й одяг', 'В English Army продають парфуми відомих марок, сережки, ланцюжки й одяг, з доставкою по Іспанії та ЄС', 'Дивитися English Army', 'English Army')),
    # 10.12.2026: Tradedoubler — паромы Direct Ferries, свет Minspira, текстиль Resuinsa Home
    'paromy': (('⛴', 'Паромы на острова и в соседние страны', 'Если собираетесь на Майорку, Ибицу, в Марокко или Италию, на Direct Ferries можно сразу сравнить рейсы и цены разных паромных компаний и взять билет вместе с машиной', 'Смотреть паромы', 'Direct Ferries'),
               ('⛴', 'Пороми на острови й у сусідні країни', 'Якщо збираєтеся на Майорку, Ібіцу, у Марокко чи Італію, на Direct Ferries можна одразу порівняти рейси й ціни різних поромних компаній і взяти квиток разом з машиною', 'Дивитися пороми', 'Direct Ferries')),
    'lampy': (('💡', 'Лампы и свет для дома', 'Когда въезжаете в съёмную квартиру, часто не хватает нормального света. В магазине Minspira лампы потолочные, настольные и напольные с доставкой по Испании', 'Смотреть на Minspira', 'Minspira'),
              ('💡', 'Лампи й світло для дому', 'Коли заїжджаєте в орендовану квартиру, часто бракує нормального світла. У магазині Minspira лампи стельові, настільні й підлогові з доставкою по Іспанії', 'Дивитися на Minspira', 'Minspira')),
    'tekstil': (('🛏', 'Постельное бельё и полотенца', 'Квартиры в Испании сдают без постельного, поэтому его покупают сразу после переезда. Испанский производитель Resuinsa Home продаёт бельё, полотенца и пледы с доставкой', 'Смотреть Resuinsa Home', 'Resuinsa Home'),
                ('🛏', 'Постільна білизна й рушники', 'Квартири в Іспанії здають без постільної білизни, тому її купують одразу після переїзду. Іспанський виробник Resuinsa Home продає білизну, рушники й пледи з доставкою', 'Дивитися Resuinsa Home', 'Resuinsa Home')),
}
PBOX_RULES = [
    (r'kofemashin|kofevark', 'delonghi'),   # 29.12.2026
    (r'(^|-)(kafe|restoran\w*|kofeyn\w*|pekarn\w*|masterskaya|masterskuyu)(-|$)|otkryt-(bar|salon|biznes)|svoy-biznes|svoe-delo', 'expondo'),   # 28.12.2026: в статьях про своё дело; в ролики не ставим
    (r'tehnik|telefon|smartfon|noutbuk|gadzhet', 'honor'),
    (r'parom|baleary|mayork|ibits|menork|marokko|seuta|melil|kanary', 'paromy'),
    (r'sobak|koshk|pitom|zhivotn', 'petgood'),
    (r'podark|korol|rozhdestv|novyy-god', 'kosmetika'),
    (r'aeroport|dobratsya|arenda-avto|strahovka-pri-arende|kamery', 'fit2trip'),
    (r'esim|otklyucheniya|svet|mayachok|hozyain', 'honor'),   # 30.12.2026: было Gshopper, он с 02.01.2027 платит 2 %, HONOR 5 %
    (r'arenda-kvartiry|zalog', 'tekstil'),   # 17.12.2026: было «одежда» — не по теме
    (r'studencheskaya|kurs', 'tekstil'),   # 10.12.2026: раньше тут был Talkual как «английский» — ошибка
    (r'nie-i-tie|propiska|vremennaya-zashchita|bazovyy-schet', 'nordpass'),
    (r'falyas', 'odezhda'),
    (r'pereezd|vyezd|kvartir', 'tekstil'),
]
PBOX_POOL = ['honor', 'odezhda', 'kosmetika', 'nordpass', 'lampy', 'tekstil', 'englisharmy']
def pbox_key(a):
    k = a.get('partner_box', '').strip()
    if k in PBOX: return k
    t = a.get('slug', '')
    for rx, k in PBOX_RULES:
        if re.search(rx, t): return k
    return None   # 17.12.2026 (совещание): нет темы — второй магазин не ставим, раньше брали случайный из PBOX_POOL
def partner_box(a, lang='ru'):
    k = pbox_key(a)
    if not k: return ''
    i, t, d, btn, brand = PBOX[k][1 if lang == 'uk' else 0]
    note = (f'Партнерське посилання: ціна для вас та сама, {brand} платить нам невеликий відсоток' if lang == 'uk'
            else f'Партнёрская ссылка: цена для вас та же, {brand} платит нам небольшой процент')
    return (f'<div class="card" style="border:1px solid #E3E8EF"><h2 style="margin-top:0">{i} {esc(t)}</h2>'
            f'<p style="margin:0 0 12px">{esc(d)}</p>'
            f'<a class="go" href="/go/{k}?src=st" target="_blank" rel="sponsored noopener">{btn} →</a>'
            f'<p style="margin:10px 0 0;font-size:13px;color:#667085">{note}</p></div>\n')


# 17.12.2026 (совещание Claude, GPT, Muse; решение Евгения): в каждой статье ОДИН главный блок — специалист или наш сервис по теме.
# Первое совпадение по адресу статьи, потом по теме. Ссылки /go/<ключ>?src=st_spec — в счётчике видно, что клик из этого блока
SPEC = {
    'yuristy': (('⚖️', 'Юристы по ВНЖ, документам и налогам', 'Если ваш случай сложнее, чем в статье, юристы, с которыми я работаю, разберут его на первой бесплатной консультации и скажут, какой путь подходит именно вам', 'Записаться на консультацию'),
                ('⚖️', 'Юристи з ВНЖ, документів і податків', 'Якщо ваш випадок складніший, ніж у статті, юристи, з якими я працюю, розберуть його на першій безкоштовній консультації й скажуть, який шлях підходить саме вам', 'Записатися на консультацію')),
    'ipoteka': (('🏦', 'Ипотека в Испании через брокера', 'Брокер сравнивает предложения банков за вас, работает с нерезидентами и помогает, если банк уже отказал', 'Узнать условия'),
                ('🏦', 'Іпотека в Іспанії через брокера', 'Брокер порівнює пропозиції банків за вас, працює з нерезидентами й допомагає, якщо банк уже відмовив', 'Дізнатися умови')),
    'rastamozhka': (('🚙', 'Растаможка авто и обмен прав', 'Перерегистрация машины на испанские номера, растаможка, обмен прав и покупка авто на аукционах, под ключ', 'Узнать стоимость'),
                    ('🚙', 'Розмитнення авто й обмін прав', 'Перереєстрація машини на іспанські номери, розмитнення, обмін прав і купівля авто на аукціонах, під ключ', 'Дізнатися вартість')),
    'shkoly': (('🎓', 'Языковые школы Валенсии', 'Курсы испанского, подготовка к DELE и учебная виза. У каждой школы своя форма, заявка уходит сразу в школу', 'Выбрать школу'),
               ('🎓', 'Мовні школи Валенсії', 'Курси іспанської, підготовка до DELE та навчальна віза. У кожної школи своя форма, заявка йде одразу до школи', 'Обрати школу')),
    'razbor': (('📝', 'Разбор договора аренды до подписи', 'Прочитаю ваш договор и скажу, какие пункты опасны и что попросить изменить, пока вы ещё не отдали залог. Стоит 80 €', 'Отправить договор'),
               ('📝', 'Розбір договору оренди до підпису', 'Прочитаю ваш договір і скажу, які пункти небезпечні й що попросити змінити, поки ви ще не віддали заставу. Коштує 80 €', 'Надіслати договір')),
    'iberdrola': (('💡', 'Свет и газ дешевле', 'Возьмите свой счёт за свет и сравните с тарифами Iberdrola. Если выходит дешевле, договор оформляется онлайн за несколько минут', 'Сравнить тарифы'),
                  ('💡', 'Світло й газ дешевше', 'Візьміть свій рахунок за світло й порівняйте з тарифами Iberdrola. Якщо виходить дешевше, договір оформлюється онлайн за кілька хвилин', 'Порівняти тарифи')),
    # 18.12.2026 (Евгений: «Фальяс продаём уже сейчас, максимально»), убрать после 19.03.2027
    'falyas': (('🔥', 'Отели на Фальяс, 15–20 марта', 'Поиск уже открыт на эти даты, цены настоящие. Условия отмены видно до оплаты, поэтому номер с бесплатной отменой можно взять сейчас и спокойно сравнивать дальше', 'Смотреть отели на Фальяс'),
               ('🔥', 'Готелі на Фальяс, 15–20 березня', 'Пошук уже відкритий на ці дати, ціни справжні. Умови скасування видно до оплати, тому номер із безкоштовним скасуванням можна взяти зараз і спокійно порівнювати далі', 'Дивитися готелі на Фальяс')),
    'oteli': (('🏨', 'Отели по оптовым ценам', 'Наш сайт бронирования: те же отели, что на больших сайтах, часто дешевле. Оплата и поддержка у партнёра Nuitee', 'Найти отель'),
              ('🏨', 'Готелі за оптовими цінами', 'Наш сайт бронювання: ті самі готелі, що на великих сайтах, часто дешевше. Оплата й підтримка в партнера Nuitee', 'Знайти готель')),
    'strahovka': (('🛡', 'Страховка в Испании', 'Страховка квартиры, здоровья, жизни и питомца. Специалист подберёт вариант и объяснит условия на русском', 'Подобрать страховку'),
                  ('🛡', 'Страховка в Іспанії', 'Страховка квартири, здоров’я, життя й улюбленця. Фахівець підбере варіант і пояснить умови українською', 'Підібрати страховку')),
    'bbva': (('💳', 'Счёт в BBVA с бонусом', 'Если открываете счёт в испанском банке, по коду приглашения BBVA даёт бонус', 'Получить код'),
             ('💳', 'Рахунок у BBVA з бонусом', 'Якщо відкриваєте рахунок в іспанському банку, за кодом запрошення BBVA дає бонус', 'Отримати код')),
}
SPEC_RULES = [
    (r'obmen-voditelskih-prav|rastamozh|perereg', 'rastamozhka'),
    (r'kursy-ispanskogo|lager|ispanskie-frazy|studencheskaya', 'shkoly'),
    (r'ipotek|kupit-kvartiru|pokupk', 'ipoteka'),
    (r'otklyucheniya-sveta|elektrich|tarif', 'iberdrola'),
    (r'falyas', 'falyas'),
    (r'valensiya-za|rozhdestvo|gde-zhit', 'oteli'),
    (r'strahovka-dlya-sobaki', 'strahovka'),
    (r'bazovyy-schet', 'bbva'),
    (r'arenda-kvartir|hozyain|zalog|iskat-kvartir|voyti-v-kvartiru', 'razbor'),
    (r'arraigo|vnzh|zashchit|nie-i-tie|propiska|ccse|grazhdan|diplom|nalog|autonom|deklarac', 'yuristy'),
]
SPEC_BY_TEMA = {'Документы': 'yuristy', 'Покупка': 'ipoteka', 'Аренда': 'razbor'}
def spec_key(a):
    k = a.get('spec', '').strip()
    if k in SPEC: return k
    for rx, k in SPEC_RULES:
        if re.search(rx, a.get('slug', '')): return k
    return SPEC_BY_TEMA.get(a.get('tema', ''))
def spec_box(a, lang='ru'):
    k = spec_key(a)
    if not k: return ''
    i, t, d, btn = SPEC[k][1 if lang == 'uk' else 0]
    return (f'<div class="card" style="background:#16294a;color:#fff;border:2px solid #d4a24c"><h2 style="margin-top:0;color:#f5c518">{i} {esc(t)}</h2>'
            f'<p style="margin:0 0 14px">{esc(d)}</p>'
            f'<a class="go" href="/go/{k}?src=st{"ua" if lang == "uk" and k == "falyas" else "_spec"}" target="_blank" rel="noopener">{esc(btn)} →</a>{calc_link(k, lang)}</div>\n')

# 17.12.2026: калькуляторы (tools/kalkulyatory_build.py) — второй кнопкой в блоке специалиста
CALC = {'rastamozhka': ('/kalkulyator/rastamozhka/', 'Посчитать растаможку', 'Порахувати розмитнення'),
        'iberdrola': ('/kalkulyator/svet/', 'Посчитать свой счёт за свет', 'Порахувати свій рахунок за світло')}
def calc_link(k, lang):
    if k not in CALC: return ''
    u, ru, ua = CALC[k]
    return (f' <a class="go" href="{u}{"ua" if lang == "uk" else ""}" style="background:#fff;color:#16294a;box-shadow:none;border:1px solid #d4a24c">'
            f'{ua if lang == "uk" else ru} →</a>')

# 17.12.2026: блок доверия для Google и нейросетей — когда проверено, кто автор, на что опирается.
# Поле «sources:» в шапке .md: «Название | https://…; Название | https://…»
def trust_box(a, lang='ru'):
    d = date_ru(a.get('updated', a['date']), lang)
    src = [x.split('|', 1) for x in a.get('sources', '').split(';') if '|' in x]
    li = ''.join(f'<li><a href="{esc(u.strip())}" target="_blank" rel="noopener nofollow">{esc(n.strip())}</a></li>' for n, u in src)
    if lang == 'uk':
        who = 'Автор: Євген Калмиков. Живу у Валенсії й щодня простими словами розбираю новини Іспанії. Засновник Kalmykov Group, де зібрані перевірені сервіси для переїзду, життя й подорожей'
        h, chk = 'Звідки інформація', f'Перевірено {d}'
    else:
        who = 'Автор: Евгений Калмыков. Живу в Валенсии и каждый день простыми словами разбираю новости Испании. Основатель Kalmykov Group, где собраны проверенные сервисы для переезда, жизни и путешествий'
        h, chk = 'Откуда информация', f'Проверено {d}'
    lst = f'<ul class="src">{li}</ul>' if li else ''
    return f'<div class="card" style="font-size:15px"><h2 style="margin-top:0">{h}</h2><p style="margin:0 0 8px"><b>{chk}.</b> {who}</p>{lst}</div>\n'


def gaid_box(a):
    keys = [k.strip() for k in a.get('gaid', '').split(',') if k.strip() in GAID_BOX] or GAID_BY_TEMA.get(a.get('tema', ''), [])
    if re.search(r'фальяс|fallas|falles', (a.get('slug', '') + a.get('title', '')), re.I) and 'fallasgaid' not in keys: keys = ['fallasgaid'] + keys
    if not keys: return ''
    cards = ''.join(
        f'<a href="/go/{k}?src=st" target="_blank" rel="noopener" style="display:block;background:#fff;border:1px solid #E3E8EF;border-radius:16px;padding:14px 16px;margin-top:10px;text-decoration:none;color:#17243A">'
        f'<b style="display:block;font-size:16px;margin-bottom:4px">{i} {esc(t)}</b><span style="display:block;font-size:14px;color:#667085;line-height:1.45">{esc(d)}</span>'
        f'<span style="display:inline-block;margin-top:10px;background:#101F3B;color:#fff;border-radius:10px;padding:7px 12px;font-size:13.5px;font-weight:700">{esc(b)} →</span></a>'
        for k in keys for i, t, d, b in [GAID_BOX[k]])
    return ('<div class="card" style="background:#F6EBD0;border:1px solid #E8D29A"><h2 style="margin-top:0">Хотите всё по шагам, без поиска по форумам?</h2>'
            '<p style="margin:0">В статье коротко. В гайде подробно, с телефонами, ссылками и чек-листом. PDF придёт в Telegram сразу после оплаты</p>' + cards + '</div>\n')

def after_first_p(h, block):  # 11.12.2026: карточка гайда сразу после первого абзаца статьи
    i = h.find('</p>')
    return h if (i < 0 or not block) else h[:i + 4] + block + h[i + 4:]

def gaid_top(a):
    keys = [k.strip() for k in a.get('gaid', '').split(',') if k.strip() in GAID_BOX] or GAID_BY_TEMA.get(a.get('tema', ''), [])
    if re.search(r'фальяс|fallas|falles', (a.get('slug', '') + a.get('title', '')), re.I) and 'fallasgaid' not in keys: keys = ['fallasgaid'] + keys
    if not keys: return ''
    i, t, d, b = GAID_BOX[keys[0]]
    return (f'<a href="/go/{keys[0]}?src=st_top" target="_blank" rel="noopener" style="display:flex;gap:12px;align-items:center;background:#FFF8DB;border:1px solid #E8D29A;border-radius:14px;padding:10px 14px;margin:4px 0 18px;text-decoration:none;color:#17243A">'
            f'<span style="font-size:26px">{i}</span><span style="flex:1"><b style="display:block;font-size:15px">{esc(t)}</b><span style="font-size:13.5px;color:#667085">{esc(b)}</span></span>'
            f'<span style="background:#101F3B;color:#fff;border-radius:9px;padding:6px 10px;font-size:13px;font-weight:700;white-space:nowrap">→</span></a>')

CSS = '''*{box-sizing:border-box}body{margin:0;background:#eef1f5;color:#16233a;font:17px/1.65 Manrope,Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
.w{max-width:820px;margin:0 auto;padding:20px 16px 90px}a{color:#2f6fd6}.back{display:inline-block;margin-bottom:14px;font-weight:700;text-decoration:none}
.card{background:#fff;border-radius:20px;padding:26px;box-shadow:0 2px 10px rgba(22,41,74,.07);margin-bottom:16px}
h1{font-size:28px;line-height:1.25;color:#16294a;margin:0 0 8px}.card h2{font-size:21px;color:#16294a;margin:26px 0 10px;display:flex;gap:9px;align-items:center}
.card h2:before{content:"";width:6px;height:18px;background:#f5c518;border-radius:2px;flex:none}.date{color:#5f6b7a;font-size:14px;margin:0 0 16px}
.card h3{font-size:18px;color:#16294a;margin:18px 0 6px}.lead{font-size:18px}.card p{margin:0 0 14px}.steps{padding-left:22px}.card li{margin:6px 0}
.box{background:#fff8db;border-left:5px solid #f5c518;padding:14px 16px;margin:12px 0 16px;border-radius:6px}
.tag{display:inline-block;background:#eef2f8;color:#16294a;border-radius:999px;padding:2px 12px;font-size:13px;font-weight:700;text-decoration:none;margin-bottom:10px}
.cta2{background:#16294a;color:#fff;border-radius:20px;padding:24px;margin:16px 0}.cta2 b{display:block;font-size:20px;margin-bottom:8px;color:#f5c518}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}.go{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:#ff6b4a;color:#fff;font-weight:700;text-decoration:none;border-radius:14px;padding:14px 18px;box-shadow:0 5px 0 #c94a2f}
.go.tg{background:#2aa1da;box-shadow:0 5px 0 #1b78a6}.go.wa{background:#25d366;box-shadow:0 5px 0 #179c4a}
.more a{display:block;padding:12px 0;border-bottom:1px solid #dde3ea;text-decoration:none;font-weight:700;color:#16294a}.more a:last-child{border:0}
.yt{position:relative;padding-top:56.25%;border-radius:14px;overflow:hidden;margin:6px 0 14px}.yt iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.muted{color:#64707b;font-size:14px}.list a{display:block;padding:12px 0;border-bottom:1px solid #dde3ea;text-decoration:none;color:#16294a}.list a b{display:block}.list a span{color:#64707b;font-size:14px}
@media (max-width:640px){h1{font-size:23px}.card{padding:18px}}'''

def head(title, desc, canon, ld, alts=''):
    return (f'<!doctype html>\n<html lang="ru"><head><meta charset="utf-8"><meta name="yandex-verification" content="e8fb6e7bd373e00e"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">\n'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">\n'
            f'<link rel="canonical" href="{canon}">{alts}<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">\n'
            f'<meta property="og:image" content="{BASE}/og.jpg"><meta name="twitter:card" content="summary_large_image"><meta property="og:url" content="{canon}">\n'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#0a0a0d"><script src="/pwa.js" defer></script>\n'
            f'<style>{CSS}</style><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{DRIVE}<link rel="stylesheet" href="/kg-pages.css?v=1"></head>\n')

UA_SRC = DIR / '_src_ua'   # 26.11.2026: украинские версии статей (тот же адрес файла, что у русской)

def alt_links(a, ua_ok):
    # hreflang между языками одной статьи: ru /polezno/<a>, uk /polezno/ua/<a>, en/es по alt_en / alt_es
    al = {'ru': f'{BASE}/polezno/{a["slug"]}'}
    if ua_ok: al['uk'] = f'{BASE}/polezno/ua/{a["slug"]}'
    if a.get('alt_en'): al['en'] = f'{BASE}/en/guides/{a["alt_en"]}'
    if a.get('alt_es'): al['es'] = f'{BASE}/es/guias/{a["alt_es"]}'
    if len(al) < 2: return ''
    return ''.join(f'<link rel="alternate" hreflang="{k}" href="{v}">' for k, v in al.items())

@og_foto
def article(a, items, lang='ru', ua_ok=False):
    canon = f'{BASE}/polezno/{a["slug"]}' if lang == 'ru' else f'{BASE}/polezno/ua/{a["slug"]}'
    ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': a['title'][:110], 'description': a.get('description', ''),
          'datePublished': a['date'], 'dateModified': a.get('updated', a['date']), 'inLanguage': 'uk' if lang == 'uk' else 'ru',
          'author': {'@type': 'Person', 'name': 'Ievgen Kalmykov', 'url': BASE + '/'},
          'publisher': {'@type': 'Organization', 'name': 'Kalmykov Group', 'url': BASE + '/'}, 'mainEntityOfPage': canon}
    fq = faq_ld(a['body'])
    if fq: ld = [ld, fq]
    video = f'<div class="yt"><iframe src="https://www.youtube-nocookie.com/embed/{esc(a["video"])}" title="{esc(a["title"])}" loading="lazy" allowfullscreen></iframe></div>' if a.get('video') else ''
    if a.get('video_sboku'): video += f'<!--video-sboku {esc(a["video_sboku"])}|{esc(a.get("video_nazvanie", a["title"]))}-->'   # 28.12.2026: своё видео в колонке «Видео по теме», без плеера в тексте
    btns = []
    p = a.get('partner', '').strip('/ ')
    if p and ((SITE / p).is_dir() or (SITE / f'{p}.html').exists()):
        btns.append(f'<a class="go" href="/{esc(p)}">Написать специалисту</a>')
    btns.append(f'<a class="go wa" href="{esc(wa("Здравствуйте! Пишу с сайта, после статьи «" + a["title"] + "»"))}" target="_blank" rel="noopener">Задать вопрос в WhatsApp</a>')
    btns.append(f'<a class="go tg" href="{TG_SITE}" target="_blank" rel="noopener">Новости Испании в Telegram</a>')
    # 23.11.2026 (Евгений): строку «Реклама…» не показываем в тексте статьи — переносим вниз страницы мелким шрифтом
    body_lines, ad = [], ''
    for l in a['body'].split('\n'):
        if l.strip().startswith('Реклама'): ad = l.strip()
        else: body_lines.append(l)
    body = '\n'.join(body_lines)
    import foto_temy; body = foto_temy.vstavit(a['slug'], body, lang)   # 24.12.2026
    ad_html = f'<br><span style="font-size:11px;color:#8a94a0">{esc(ad)}</span>' if ad else ''
    import pohozhie; blizkie = pohozhie.podobrat(a, items, 6)   # 24.12.2026: близкие по смыслу, на каждую статью есть ссылка
    if lang == 'uk':  # 26.11.2026: в украинской статье — украинские заголовки и украинские версии, где они есть
        more = ''.join(f'<a href="/polezno/{"ua/" if (UA_SRC / (x["slug"] + ".md")).exists() else ""}{x["slug"]}">→ {esc(x.get("ua_title") or x["title"])}</a>' for x in blizkie)
    else:
        more = ''.join(f'<a href="/polezno/{x["slug"]}">→ {esc(x["title"])}</a>' for x in blizkie)
    more += ''.join(f'<a href="{u}">→ {esc(t)} (гайд с PDF)</a>' for u, t in GAIDY[:2])
    return (head(a['title'], a.get('description', ''), canon, ld, alt_links(a, ua_ok)) +
            f'<body><div class="w"><a class="back" href="/polezno/">← Полезное</a>\n'
            f'<article class="card"><a class="tag" href="/polezno/#{esc(a["tema"])}">{esc(a["tema"])}</a><h1>{esc(a["title"])}</h1>'
            f'<p class="date">{date_ru(a.get("updated", a["date"]), lang)} · {"Євген Калмиков, Валенсія" if lang == "uk" else "Евгений Калмыков, Валенсия"}</p>\n{video}{after_first_p(render(body), gaid_top(a))}{spec_box(a, lang)}{gaid_box(a)}{amazon_box(a, lang)}{ali_box(a, lang)}{partner_box(a, lang)}{trust_box(a, lang)}\n</article>\n'
            f'<div class="cta2"><b>Остались вопросы по своей ситуации?</b>Напишите — дам контакт проверенного специалиста по вашему вопросу. '
            f'<div class="btns">{"".join(btns)}</div></div>\n'
            f'<div class="card more"><h2 style="margin-top:0">Ещё по теме</h2>{more}</div>\n'
            f'<p class="muted">Информация общая и не заменяет консультацию юриста. Законы меняются — дата проверки указана сверху. · <a href="/">kalmykovgroup.com</a>{ad_html}</p>\n'
            '</div><script src="/pin.js?v=1"></script></body></html>\n')

def index(items):
    canon = f'{BASE}/polezno/'
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Полезное о жизни в Испании', 'url': canon}
    temy = []
    for x in items:
        if x['tema'] not in temy: temy.append(x['tema'])
    groups = ''.join(
        f'<div class="card list" id="{esc(t)}"><h2 style="margin-top:0">{esc(t)}</h2>' +
        ''.join(f'<a href="/polezno/{x["slug"]}"><b>{esc(x["title"])}</b><span>{esc(x.get("description", ""))}</span></a>' for x in items if x['tema'] == t) +
        '</div>' for t in temy)
    gaidy = ''.join(f'<a href="{u}"><b>{esc(t)}</b></a>' for u, t in GAIDY)
    return (head('Полезное о жизни в Испании — аренда, документы, деньги, быт', 'Короткие понятные ответы на частые вопросы о жизни в Испании: аренда, залог, прописка, ВНЖ, банки, транспорт. Проверено по законам и официальным источникам.', canon, ld) +
            '<body><div class="w"><a class="back" href="/">← kalmykovgroup.com</a>\n'
            '<div class="card"><h1>Полезное о жизни в Испании</h1><p class="lead" style="margin:0">Короткие ответы на вопросы, которые задают чаще всего: аренда, документы, деньги, быт. Каждая статья проверена по закону и официальным источникам, дата проверки — в начале статьи.</p></div>\n'
            f'<div class="card list"><h2 style="margin-top:0">Большие гайды с PDF</h2>{gaidy}</div>\n{groups}\n'
            f'<p class="muted"><a href="/novosti/">Новости Испании</a> · <a href="{TG_SITE}" target="_blank" rel="noopener">Новости каждый день в Telegram</a> · <a href="/">kalmykovgroup.com</a></p>\n'
            '</div></body></html>\n')

def update_home(items):
    p = SITE / 'index.html'
    s = p.read_text(encoding='utf-8')
    # 29.12.2026: новый вид главной — робот меняет только 3 заголовка между метками
    li = ''.join(f'<li><a href="/polezno/{x["slug"]}">{esc(x["title"])}</a></li>' for x in items[:3])
    li += ''.join(f'<li><a href="{u}">{esc(t)}</a></li>' for u, t in GAIDY[:max(0, 3 - len(items))])
    block = f'<!--gaidy--><ul>{li}</ul><!--/gaidy-->'
    s2 = re.sub(r'<!--gaidy-->.*?<!--/gaidy-->', lambda m: block, s, flags=re.S)
    if s2 != s: p.write_text(s2, encoding='utf-8')

def update_sitemap(items):
    p = SITE / 'sitemap.xml'
    s = p.read_text(encoding='utf-8')
    s = re.sub(r'\s*<url><loc>https://kalmykovgroup\.com/polezno/[^<]*</loc>.*?</url>', '', s)
    s = re.sub(r'\s*</urlset>\s*$', '', s)
    s = re.sub(r'</url><url>', '</url>\n  <url>', s)
    last = max((x.get('updated', x['date']) for x in items), default=datetime.date.today().isoformat())
    add = f'\n  <url><loc>{BASE}/polezno/</loc><lastmod>{last[:10]}</lastmod></url>'
    if UA_SRC.is_dir(): add += f'\n  <url><loc>{BASE}/polezno/ua/</loc><lastmod>{last[:10]}</lastmod></url>'   # 20.12.2026
    add += ''.join(f'\n  <url><loc>{BASE}/polezno/{x["slug"]}</loc><lastmod>{x.get("updated", x["date"])[:10]}</lastmod></url>' for x in items)
    if UA_SRC.is_dir():
        add += ''.join(f'\n  <url><loc>{BASE}/polezno/ua/{f.stem}</loc><lastmod>{x.get("updated", x["date"])[:10]}</lastmod></url>' for x in items for f in [UA_SRC / (x['slug'] + '.md')] if f.exists())
    p.write_text(s + add + '\n</urlset>\n', encoding='utf-8')

def build_ua(items, ua):
    # 26.11.2026: украинская версия статьи /polezno/ua/<адрес> — текст из _src/_src_ua/<адрес>.md (своя шапка title/description),
    # оформление и кнопки — как у русской, подписи переводятся словарём sait/_i18n/ua.json (ua_build.translate)
    out = DIR / 'ua'; out.mkdir(exist_ok=True)
    for f in out.glob('*.html'):
        if f.stem not in ua and f.name != 'index.html': f.unlink()
    if not ua: return
    import ua_build
    d = json.loads((SITE / '_i18n' / 'ua.json').read_text(encoding='utf-8'))
    t = SITE / '_i18n' / 'ua-titles.json'   # 11.12.2026: заголовки новостей в «Читайте також» — тоже по-украински
    if t.exists(): d = {**json.loads(t.read_text(encoding='utf-8')), **d}
    miss_all = []
    for slug, u in ua.items():
        ru = next((x for x in items if x['slug'] == slug), None)
        if not ru: continue
        a = {**ru, **{k: v for k, v in u.items() if k in ('title', 'description', 'body', 'updated', 'sources', 'video_nazvanie')}}
        h = redesign_polezno(article(a, items, lang='uk', ua_ok=True))
        h, miss = ua_build.translate(h, d)
        h = h.replace('<html lang="ru"', '<html lang="uk"').replace('href="/polezno/"', 'href="/ua"')
        (out / f'{slug}.html').write_text(h, encoding='utf-8')
        miss_all += miss
    miss_all = [m for m in dict.fromkeys(miss_all) if len(m) < 90]
    if miss_all: print('UA статьи — без перевода подписи:', miss_all[:15])

def build_ua_index(items, ua):
    # 20.12.2026 (Евгений: «чтобы язык соответствовал»): украинский список статей /polezno/ua/. Раньше «Корисне» с украинских страниц вело на русский список
    import ua_build
    d = json.loads((SITE / '_i18n' / 'ua.json').read_text(encoding='utf-8'))
    xs = [{**x, **{k: v for k, v in ua[x['slug']].items() if k in ('title', 'description')}} for x in items if x['slug'] in ua]
    if not xs: return
    h = redesign_index(index(xs), 'polezno')
    for x in xs: h = h.replace(f'href="/polezno/{x["slug"]}"', f'href="/polezno/ua/{x["slug"]}"')
    h, miss = ua_build.translate(h, d)
    for k, v in UA_INDEX.items(): h = h.replace(k, v)
    h = h.replace('<html lang="ru"', '<html lang="uk"', 1).replace('content="ru_RU"', 'content="uk_UA"')
    h = h.replace(f'<link rel="canonical" href="{BASE}/polezno/">', f'<link rel="canonical" href="{BASE}/polezno/ua/">').replace(f'property="og:url" content="{BASE}/polezno/"', f'property="og:url" content="{BASE}/polezno/ua/"')
    h = h.replace(f'"url": "{BASE}/polezno/"', f'"url": "{BASE}/polezno/ua/"')
    alt = f'<link rel="alternate" hreflang="ru" href="{BASE}/polezno/"><link rel="alternate" hreflang="uk" href="{BASE}/polezno/ua/">'
    h = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>', '', h).replace('</head>', alt + '</head>', 1)
    (DIR / 'ua' / 'index.html').write_text(h, encoding='utf-8')
    ri = DIR / 'index.html'; r = ri.read_text(encoding='utf-8')
    if f'hreflang="uk" href="{BASE}/polezno/ua/"' not in r: ri.write_text(re.sub(r'<link rel="alternate" hreflang="(ru|uk)"[^>]*>', '', r).replace('</head>', alt + '</head>', 1), encoding='utf-8')
    miss = [m for m in dict.fromkeys(miss) if re.search('[ыэъё]', m) and m not in UA_INDEX]
    if miss: print('UA список статей — без перевода:', miss[:15])

UA_INDEX = {
    'Новости каждый день в Telegram': 'Новини щодня в Telegram',
    # 24.12.2026: все гайды переведены
    'Штрафы в Испании: 15 самых частых': 'Штрафи в Іспанії: 15 найчастіших', 'Временная защита → ВНЖ на 4 года': 'Тимчасовий захист → ВНЖ на 4 роки',
    '17 ловушек аренды': '17 пасток оренди', 'Почему сложно снять квартиру': 'Чому складно зняти квартиру', 'Где жить: климат и цены аренды': 'Де жити: клімат і ціни оренди',
    'Полезное о жизни в Испании': 'Корисне про життя в Іспанії', 'аренда, документы, деньги, быт': 'оренда, документи, гроші, побут',
    'Короткие понятные ответы на частые вопросы о жизни в Испании: аренда, залог, прописка, ВНЖ, банки, транспорт. Проверено по законам и официальным источникам.': 'Короткі зрозумілі відповіді на часті запитання про життя в Іспанії: оренда, застава, прописка, ВНЖ, банки, транспорт. Перевірено за законами й офіційними джерелами.',
    'Короткие ответы на вопросы, которые задают чаще всего': 'Короткі відповіді на запитання, які ставлять найчастіше',
    'Каждая статья проверена по закону и официальным источникам, дата проверки — в начале статьи.': 'Кожна стаття перевірена за законом і офіційними джерелами, дата перевірки — на початку статті.',
    'Большие гайды с PDF': 'Великі гайди з PDF', 'Гайд · PDF': 'Гайд · PDF', 'Читать →': 'Читати →', 'Разделы': 'Розділи',
}

def main():
    try:  # 22.12.2026: «Цены в Валенсии» из sait/_i18n/ceny_valensiya.json, с 26.12
        import ceny_valensiya; ceny_valensiya.sobrat()
    except Exception as e: print('ceny_valensiya:', e)
    items = sorted((parse(f) for f in SRC.glob('*.md')), key=lambda x: (x.get('mesto', x.get('updated', x['date'])), x['date']), reverse=True)  # 18.12.2026: ключ mesto — правка старой статьи не поднимает её наверх списков
    fix = lambda h: h
    keep = {x['slug'] for x in items}
    for f in DIR.glob('*.html'):
        if f.stem not in keep and f.name != 'index.html': f.unlink()
    ua = {f.stem: parse(f) for f in UA_SRC.glob('*.md')} if UA_SRC.is_dir() else {}
    for a in items:
        (DIR / f'{a["slug"]}.html').write_text(fix(redesign_polezno(article(a, items, ua_ok=a['slug'] in ua))), encoding='utf-8')
    build_ua(items, ua)
    (DIR / 'index.html').write_text(fix(redesign_index(index(items), 'polezno')), encoding='utf-8')
    build_ua_index(items, ua)   # 20.12.2026
    update_home(items); update_sitemap(items)
    try:  # 26.11.2026: украинский заголовок статьи (ключ шапки ua_title) — для украинской главной
        import novosti_build; novosti_build.save_ua_titles({a['title']: a['ua_title'] for a in items if a.get('ua_title')})
    except Exception as e: print('ua_title:', e)
    print(f'Полезное: {len(items)} статей')
    # 22.11.2026: украинская главная — копия русской с переводом (tools/ua_build.py)
    try:
        import ua_build; ua_build.build()
    except Exception as e: print('ua_build:', e)
    try:  # 22.11.2026: /en/ и /es/ берут дизайн блока «Поездки» из index.html
        import intl_build; intl_build.main()
    except Exception as e: print('intl_build:', e)

if __name__ == '__main__':
    main()
    try:  # 10.12.2026: единый вид v2 (tools/kg_v2.py)
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)
    try:  # 16.12.2026: кнопка «заявка юристу» в карточке «Нужна помощь» (tools/help_yurist.py)
        import help_yurist; help_yurist.run()
    except Exception as e: print('help_yurist:', e)
