# Pinterest: вертикальные картинки 1000×1500 и RSS-ленты для автопинов (решение Евгения 06.12.2026)
# Pinterest (бизнес-аккаунт Kalmykov Group, hola@kalmykovgroup.com) сам забирает ленты раз в сутки
# и делает пины на свои доски: каждая лента — своя доска.
#   sait/pins/rss-ru.xml   — гайды /polezno/ (RU)
#   sait/pins/rss-en.xml   — гайды /en/guides/
#   sait/pins/rss-es.xml   — гайды /es/guias/
#   sait/pins/rss-news.xml — новости /novosti/
# Картинка пина: фото (у новости — её фото, у статьи — одно из фото Валенсии по очереди), затемнение,
# крупный заголовок, внизу kalmykovgroup.com. Готовые картинки не пересоздаются.
# Запуск: python3 tools/pins_build.py  (робот .github/workflows/pins.yml)
import html, json, re, hashlib, datetime, sys
from pathlib import Path
from email.utils import format_datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import pin_foto            # 31.12.2026: фото из архива по темам
from pins_data import PINY  # 31.12.2026: пины, написанные руками
SITE = ROOT / 'sait'
OUT = SITE / 'pins'
IMG = OUT / 'img'
BASE = 'https://kalmykovgroup.com'
FONT = str(ROOT / 'fonts' / 'montserrat-800.ttf')
W, H = 1000, 1500
MADRID = ZoneInfo('Europe/Madrid')
LIMIT = 60
# 06.12.2026: 3–5 картинок на статью (разные фото) — Pinterest любит свежие пины на ту же ссылку.
# Вариант N появляется в ленте через STEP*N дней после статьи, чтобы пины шли постепенно, а не пачкой
VARIANTS = 4
STEP = 6

FEEDS = {
    'ru': ('polezno', 'Kalmykov Group — гайды по жизни в Испании', 'ru'),
    'en': ('en/guides', 'Kalmykov Group — Spain travel guides', 'en'),
    'es': ('es/guias', 'Kalmykov Group — guías de viaje por España', 'es'),
    'news': ('novosti', 'Kalmykov Group — новости Испании', 'ru'),
}
# 06.12.2026: отдельная доска Фальяс — статьи всех языков, где в адресе или заголовке есть фальяс
FALLAS = re.compile(r'fall|фальяс|фальяс|falles', re.I)
SKIP = {'index'}
# 06.12.2026: пины на наши платные гайды — ведут на главную своего языка, где блок «Наши гайды» стоит первым
PRODUCTS = {
    'es': [dict(slug='chuleta-examen-dele-a2-2027', url=f'{BASE}/es/guias/examen-dele-a2-2027-nacionalidad', date='2026-12-30',
                title='Examen DELE A2 2027: chuleta con examen completo y audios',
                desc='Español para la nacionalidad: 50 preguntas con soluciones, audios, plantillas, fechas de 2027 y plan de 28 días. PDF 7 €'),
           dict(slug='guia-alquilar-vivienda-espana', url=f'{BASE}/es/', date='2026-12-06',
                title='Guía PDF: alquilar vivienda en España sin sorpresas',
                desc='Qué comprobar antes de pagar: propietario, contrato, fianza, estafas, entrada y salida. Leyes de diciembre de 2026, contactos y checklist. 19 €'),
           dict(slug='guia-fallas-2027-valencia', srcs=['fallas_20260313_225509.jpg','fallas_20260313_214621.jpg','fallas_20260319_221651.jpg','fallas_20260313_222246.jpg'], url=f'{BASE}/es/', date='2026-12-06',
                title='Guía PDF de las Fallas 2027 en Valencia: qué ver y cuándo',
                desc='Calendario día a día, mascletà, ruta de fallas, Nit del Foc, cremà, dónde dormir y cómo moverte. Con fotos reales. 9 €'),
           # 11.12.2026: 5 гайдов для латиноамериканцев (Евгений «делай» 03:47), ведут на ES-главную, где они в «Nuestras guías»
           dict(slug='guia-nacionalidad-espanola-2-anos', url=f'{BASE}/es/', date='2026-12-11',
                title='Nacionalidad española en 2 años para latinoamericanos: guía PDF',
                desc='Requisitos, CCSE y DELE, documentos por país, tasa, solicitud online y plazos reales de 2026. 19 €'),
           dict(slug='chuleta-examen-ccse-2027', url=f'{BASE}/es/', date='2026-12-12',
                title='Examen CCSE 2027: chuleta para aprobar a la primera',
                desc='25 preguntas, 15 aciertos para aprobar, datos que más se repiten, plan de 14 días y fechas de 2027. PDF 7 €'),
           dict(slug='guia-arraigo-2027', url=f'{BASE}/es/', date='2026-12-13',
                title='Arraigo 2027: los 5 caminos para tener papeles en España',
                desc='Sociolaboral, social, socioformativo, familiar y segunda oportunidad con el nuevo Reglamento. Requisitos y documentos. PDF 15 €'),
           dict(slug='guia-homologar-titulo-2027', url=f'{BASE}/es/', date='2026-12-14',
                title='Homologar tu título universitario en España en 2027',
                desc='Homologación o equivalencia, apostilla, tasas, plazos y el nuevo real decreto de enero de 2027. PDF 12 €'),
           dict(slug='guia-canje-carnet-2027', url=f'{BASE}/es/', date='2026-12-15',
                title='Canje del carnet de conducir en España: guía 2027',
                desc='Qué países tienen convenio con la DGT, el plazo de 6 meses, cita, documentos y exámenes. PDF 9 €')],
    'en': [dict(slug='dele-a2-cheat-sheet-2027', url=f'{BASE}/en/guides/dele-a2-exam-spanish-citizenship-2027', date='2026-12-30',
                title='DELE A2 exam 2027: cheat sheet with a full mock exam and audio',
                desc='Spanish for citizenship: 50 questions with answers, audio, email templates, 2027 dates and a 28-day plan. PDF €7'),
           dict(slug='guide-renting-home-spain', url=f'{BASE}/en/', date='2026-12-06',
                title='PDF guide: renting a home in Spain without nasty surprises',
                desc='What to check before you pay: landlord, contract, deposit, scams, moving in and out. Spanish law as of December 2026, contacts and checklist. €19'),
           dict(slug='guide-las-fallas-2027-valencia', srcs=['fallas_20260313_225509.jpg','fallas_20260313_214621.jpg','fallas_20260319_221651.jpg','fallas_20260313_222246.jpg'], url=f'{BASE}/en/', date='2026-12-06',
                title='Las Fallas 2027 in Valencia: PDF guide, what to see and when',
                desc='Day-by-day calendar, mascletà, falla route, Nit del Foc, cremà, where to stay and getting around. With real photos. €9')],
    'ru': [dict(slug='shpargalka-ekzamen-dele-a2-2027', url=f'{BASE}/polezno/ekzamen-dele-a2-dlya-grazhdanstva-ispanii-2027', date='2026-12-30',
                title='Экзамен DELE A2 для гражданства Испании: пробный экзамен с аудио',
                desc='50 вопросов с ответами, аудио, шаблоны писем, даты 2027 года и план на 28 дней. На русском и украинском, 7 €'),
           dict(slug='gaid-arenda-zhilya-v-ispanii', url=f'{BASE}/', date='2026-12-06',
                title='Гайд: аренда жилья в Испании — что проверить до оплаты',
                desc='Хозяин, договор, залог, мошенники, заезд и выезд. Законы декабря 2026, чек-лист. PDF 19 €'),
           dict(slug='gaid-priehal-v-ispaniyu', url=f'{BASE}/', date='2026-12-06',
                title='Гайд: приехал в Испанию — что делать по порядку',
                desc='Защита, TIE, прописка, банк, школа, работа. Телефоны и адреса по городам. PDF 19 €')],
}

def meta(s, name, attr='name'):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)"', s)
    return html.unescape(m.group(1)) if m else ''

def parse(p):
    s = p.read_text(encoding='utf-8', errors='ignore')
    if 'noindex' in (meta(s, 'robots') or ''):
        return None
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    title = html.unescape(t.group(1)).strip() if t else p.stem
    title = re.sub(r'\s+[—|-]\s+(новости Испании|Kalmykov Group.*|kalmykovgroup\.com)$', '', title)
    title = re.sub(r'^\d{1,2} [а-яё]+:\s*', '', title)   # дата новости в начале — пин живёт годами
    title = title[:1].upper() + title[1:]
    d = re.search(r'"datePublished":\s*"([^"]+)"', s)
    m = re.search(r'"dateModified":\s*"([^"]+)"', s)
    date = (d.group(1) if d else '') or datetime.date.fromtimestamp(p.stat().st_mtime).isoformat()
    og = meta(s, 'og:image', 'property')
    return {'title': title, 'desc': meta(s, 'description'), 'date': date, 'og': og}

def to_dt(x):
    try:
        if len(x) == 10:
            return datetime.datetime.fromisoformat(x + 'T09:00:00+01:00')
        return datetime.datetime.fromisoformat(x)
    except Exception:
        return datetime.datetime.now(datetime.timezone.utc)

def photo_pool():
    pool = sorted((SITE / 'novosti' / 'img').glob('*.jpg'))
    return pool or [SITE / 'cover.jpg']

def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

# 18.12.2026: новые шаблоны ChatGPT (tools/pin_tpl.py). Включить — NEW_DESIGN = True, только после «да» Евгения на образцы
NEW_DESIGN = True
VIEWS = ['vlc_20260221_173901.jpg', 'vlc_20260221_174113.jpg', 'vlc_20260221_173651.jpg', 'vlc_20260830_194703.jpg',
         'vlc_20260221_173827.jpg', 'vlc_20260830_210007.jpg']   # свои фото Евгения, без лиц
# 18.12.2026: фото Евгения из «Брокер\\Посты\\Фото» (опись «_темы фото.json», 1 800+ снимков) по теме гайда.
# Новое фото — уменьшить до 1300 px, положить в tools/pin_src и дописать имя в нужную тему
FOTO = {
    'more': ['f_a9.jpg', 'f_a10.jpg', 'f_a12.jpg', 'f_a37.jpg', 'f_a40.jpg', 'f_a43.jpg', 'f_a44.jpg', 'f_a45.jpg'],
    'parom': ['f_a42.jpg', 'f_a40.jpg', 'f_a43.jpg'],
    'mashina': ['f_a19.jpg', 'f_a16.jpg', 'f_a10.jpg', 'f_a43.jpg'],
    'transport': ['f_a28.jpg', 'f_a29.jpg', 'f_a7.jpg', 'f_a6.jpg'],
    'eda': ['f_a46.jpg', 'f_a12.jpg', 'f_b23.jpg'],
    'rynok': ['f_a24.jpg', 'f_a35.jpg'],
    'zhilyo': ['f_b11.jpg', 'f_b22.jpg', 'f_b23.jpg', 'f_b10.jpg', 'f_a17.jpg', 'f_a21.jpg'],
    'dokumenty': ['f_b0.jpg', 'f_b21.jpg', 'f_b12.jpg', 'f_b16.jpg', 'f_a25.jpg'],
    'ucheba': ['f_b3.jpg', 'f_b5.jpg', 'f_b45.jpg', 'f_b26.jpg'],
    'gorod': ['f_b12.jpg', 'f_b16.jpg', 'f_b21.jpg', 'f_b24.jpg', 'f_b25.jpg', 'f_b30.jpg', 'f_b32.jpg', 'f_b35.jpg', 'f_b33.jpg', 'f_b36.jpg', 'f_a21.jpg', 'f_a25.jpg'],
    'rozhdestvo': ['f_b19.jpg', 'f_b40.jpg', 'f_b18.jpg', 'f_b20.jpg', 'f_b33.jpg'],
}
TEMY = [   # первая подошедшая по адресу статьи
    ('rozhdestvo', r'christmas|navidad|new-years|nochevieja|three-kings|reyes|rozhd|koroley|rasprodazhi'),
    ('gorod', r'10-d'),
    ('parom', r'ferry|parom|lodk'),
    ('mashina', r'car-rental|coche|arenda-avto|avto-|driving|licen[cs]e|prava|canje|road-trip|mashin|mayachok'),
    ('eda', r'albufera|paella'),
    ('transport', r'airport|aeropuerto|aeroport|train|tren|metro|flight|vuelo|luggage|consigna|kamery'),
    ('ucheba', r'spanish|espanol|ispansk|student|estudiante|ccse|degree|homolog|diplom|phrases|frases|camp|lager|shkol'),
    ('zhilyo', r'rent|alquil|-piso-|^piso|kvartir|apartment|landlord|propietario|hozya|home|vivienda|zalog|zhil|gaid-arenda'),
    ('dokumenty', r'nie-|arraigo|nacional|citizen|protec|zashchit|padron|propiska|90-180|residen|pmzh|chto-delat|moving|mudarse|pereezd|priehal|primeros|nachat|schet'),
    ('rynok', r'cheap|barat|deshev|kupit-teh|odezhd|shopping|emergency|apagon|otklyuch'),
    ('more', r'packing|maleta|veshchey|esim'),
]
def foto(slug, n):      # с 31.12.2026: фото подбирает pin_foto, старые списки FOTO/TEMY ниже остаются только для уже вышедших
    return pin_foto.vybrat(pin_foto.tema(slug), f'{slug}-v{n + 1}', ROOT / 'tools' / 'pin_src')
def foto_staroe(slug, n):
    th = next((t for t, rx in TEMY if re.search(rx, slug)), None)
    pool = FOTO[th] if th else FOTO['gorod'] + VIEWS
    if re.search(r'valencia|valensiya|city-of-arts|ciudad-artes', slug) and th in (None, 'zhilyo') and not re.search('arts|artes', slug): pool = FOTO['gorod'] + VIEWS[:3]
    if re.search(r'city-of-arts|ciudad-artes', slug): pool = VIEWS[:3] + VIEWS[4:5]
    h = int(hashlib.md5(slug.encode()).hexdigest(), 16)
    return ROOT / 'tools' / 'pin_src' / pool[(h + n) % len(pool)]

SPECIAL = {
    'valencia-in-3-days-itinerary': ('route', 'Valencia', 'in 3 Days', 'Walking route, food and prices',
        [('Day 1', 'Old town'), ('Day 2', 'City of Arts and beach'), ('Day 3', 'Albufera')]),
    'spain-itinerary-10-days': ('route', 'Spain', 'in 10 Days', 'By fast train, with travel times',
        [('Stop 1', 'Madrid'), ('Stop 2', 'Valencia'), ('Stop 3', 'Barcelona')]),
    'spain-road-trip-itinerary-from-valencia': ('route', 'Spain Road Trip', '7 Days by Car', 'From Valencia and back, with driving times',
        [('1', 'Peñíscola and Morella'), ('2', 'Teruel'), ('3', 'Albarracín'), ('4', 'Cuenca')]),
    'moving-to-spain-checklist': ('check', 'Moving to Spain Checklist 2027',
        ['Choose your visa', 'Collect documents', 'Find a flat', 'Register your address', 'Get your TIE card'], 'Full list on the site'),
    'spain-packing-list': ('check', 'Spain Packing List by Season',
        ['Spring: clothes in layers', 'Summer: hat and sunscreen', 'Autumn: a light coat', 'Winter: a warm coat', 'All year: comfy flat shoes'], 'Full list on the site'),
    # 18.12.2026: те же статьи на испанском и русском
    'valencia-en-3-dias-ruta': ('route', 'Valencia', 'en 3 días', 'Ruta a pie, comida y precios',
        [('Día 1', 'Casco antiguo'), ('Día 2', 'Ciudad de las Artes y playa'), ('Día 3', 'Albufera')]),
    'espana-en-10-dias-ruta-en-tren': ('route', 'España', 'en 10 días', 'En tren rápido, con tiempos de viaje',
        [('1', 'Madrid'), ('2', 'Valencia'), ('3', 'Barcelona')]),
    'ruta-en-coche-desde-valencia-7-dias': ('route', 'Ruta en coche', '7 días', 'Desde Valencia, con tiempos y paradas',
        [('1', 'Peñíscola y Morella'), ('2', 'Teruel'), ('3', 'Albarracín'), ('4', 'Cuenca')]),
    'mudarse-a-espana-2027-lista-paso-a-paso': ('check', 'Mudarse a España: lista 2027',
        ['Elige el visado', 'Reúne los documentos', 'Busca piso', 'Empadrónate', 'Pide la TIE'], 'Lista completa en la web'),
    'que-llevar-en-la-maleta-viaje-a-espana': ('check', 'Qué llevar en la maleta a España',
        ['Primavera: ropa por capas', 'Verano: gorra y crema solar', 'Otoño: chubasquero', 'Invierno: abrigo', 'Siempre: zapatos cómodos'], 'Lista completa en la web'),
    'valensiya-za-3-dnya-marshrut': ('route', 'Валенсия', 'за 3 дня', 'Маршрут пешком, еда и цены',
        [('День 1', 'Старый город'), ('День 2', 'Город искусств и пляж'), ('День 3', 'Альбуфера')]),
    'ispaniya-za-10-dney-marshrut': ('route', 'Испания', 'за 10 дней', 'На скоростном поезде, время в пути',
        [('1', 'Мадрид'), ('2', 'Валенсия'), ('3', 'Барселона')]),
    'marshrut-na-mashine-iz-valensii-na-7-dney': ('route', 'На машине', 'за 7 дней', 'Из Валенсии и обратно, сколько ехать',
        [('1', 'Пеньискола и Морелья'), ('2', 'Теруэль'), ('3', 'Альбаррасин'), ('4', 'Куэнка')]),
    'chek-list-pereezda-v-ispaniyu-2027': ('check', 'Переезд в Испанию: чек-лист 2027',
        ['Выбрать визу', 'Собрать документы', 'Найти жильё', 'Сделать прописку', 'Получить карту TIE'], 'Полный список на сайте'),
    'chto-vzyat-v-ispaniyu-spisok-veshchey': ('check', 'Что взять с собой в Испанию',
        ['Весна: одежда слоями', 'Лето: крем и головной убор', 'Осень: непромокаемая куртка', 'Зима: тёплая куртка', 'Всегда: удобная обувь'], 'Полный список на сайте'),
}

def short(desc, n=64):
    t = re.split(r'(?<=[.!?])\s|:\s', desc.strip())[0].rstrip('.')
    if len(t) <= n: return t
    cut = t[:n + 1]
    return (cut[:cut.rfind(',')] if cut.rfind(',') > 16 else cut[:cut.rfind(' ')]).rstrip(' ,')

def new_pin(slug, title, desc, src, out, n=0):
    import pin_tpl as T
    sp = SPECIAL.get(slug)
    if sp:
        im = T.route(src, *sp[1:]) if sp[0] == 'route' else T.checklist(src, *sp[1:], center=(.5, .5))
    else:
        h = int(hashlib.md5(f'{slug}{n}'.encode()).hexdigest(), 16)
        im = T.answer(src, title, short(desc), '', [T.WARM, T.GOLD, T.LIGHT][h % 3], (.5, .25))
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, 'JPEG', quality=82, optimize=True)

def make_pin(title, src, out):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    im = ImageOps.fit(im, (W, H), Image.LANCZOS)
    shade = Image.new('L', (1, H))
    for y in range(H):
        shade.putpixel((0, y), int(70 + 150 * (y / H) ** 1.3))
    dark = Image.new('RGB', (W, H), (8, 10, 16))
    im = Image.composite(dark, im, shade.resize((W, H)))
    d = ImageDraw.Draw(im)
    size = 86
    while size > 44:
        f = ImageFont.truetype(FONT, size)
        lines = wrap(d, title, f, W - 120)
        if len(lines) <= 6: break
        size -= 6
    lh = int(size * 1.18)
    y = H - 230 - lh * len(lines)
    d.rectangle([60, y - 40, 200, y - 30], fill=(255, 213, 74))
    for ln in lines:
        d.text((60, y), ln, font=f, fill='white')
        y += lh
    fb = ImageFont.truetype(FONT, 38)
    d.text((60, H - 120), 'kalmykovgroup.com', font=fb, fill=(255, 213, 74))
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, 'JPEG', quality=74, optimize=True)

# 18.12.2026: у каждого пина своя метка — видно, какой пин привёл человека и покупку (sait/pin.js подхватывает её).
def utm(board, name):
    return f"&utm_source=pinterest&utm_medium=social&utm_campaign={board}&utm_content={name}"

NOVYE = set()      # что выпущено в этот запуск
def pin_row(key, it, v, pool, when):
    name = it['slug'] + (f'-v{v + 1}' if v else '')
    out = IMG / key / f"{name}.jpg"
    if f"{key}/{it['slug']}#{v + 1}" in NOVYE: out.unlink(missing_ok=True)      # картинка осталась от старого вида — рисуем заново
    if not out.exists():
        src = None
        if key == 'news' and not v:
            c = SITE / 'novosti' / 'img' / f"{it['slug']}.jpg"
            src = c if c.exists() else None
        if src is None and it.get('srcs'):
            src = ROOT / 'tools' / 'pin_src' / it['srcs'][v % len(it['srcs'])]
        if src is None:
            h = int(hashlib.md5((it['slug'] + str(v)).encode()).hexdigest(), 16)
            if NEW_DESIGN and key != 'news':      # к гайдам — свои фото Валенсии, чужие по теме картинки новостей не берём
                src = foto(it['slug'], v)
            else: src = pool[h % len(pool)]
        try:
            new_pin(it['slug'], it['title'], it['desc'], src, out, v) if NEW_DESIGN else make_pin(it['title'], src, out)
        except Exception as e:
            print('картинка не вышла', name, str(e)[:80]); return None
    img = f"{BASE}/pins/img/{key}/{name}.jpg"
    link = f"{it['url']}?src=pin" + (f"&v={v + 1}" if v else '') + utm(key, f"{it['slug']}-v{v + 1}")
    return (f"<item><title>{html.escape(it['title'])}</title><link>{html.escape(link)}</link>"
            f"<guid isPermaLink=\"false\">{it['url']}#{v + 1}</guid><pubDate>{format_datetime(when)}</pubDate>"
            f"<description>{html.escape(it['desc'])}</description>"
            f"<enclosure url=\"{img}\" type=\"image/jpeg\" length=\"{out.stat().st_size}\"/>"
            f"<media:content url=\"{img}\" medium=\"image\" type=\"image/jpeg\" width=\"{W}\" height=\"{H}\"/></item>")

# 10.12.2026 (Евгений «да»): дополнительная пачка пинов Фальяс EN/ES — свои фото Евгения 9–20 марта 2026,
# разные заголовки под поиск Pinterest, ведут на наши статьи. Только в ленту rss-fallas.xml, выходят по 2 в день.
FALLAS_EXTRA = [
    # (адрес статьи, фото в tools/pin_src, заголовок на картинке, описание пина)
    ('en/guides/las-fallas-valencia-2027', 'fallas_20260313_130010.jpg', 'Fallas 2027 dates: the main days are 15 to 19 March', 'When to go to Las Fallas in Valencia, the key days and how to plan your trip'),
    ('en/guides/where-to-stay-las-fallas-valencia', 'fallas_20260309_231459.jpg', 'Where to stay for Fallas 2027 in Valencia: the best areas', 'Old Town, Ruzafa, the beach or a quiet area on the metro. Prices and when to book'),
    ('en/guides/what-are-las-fallas-valencia-explained', 'fallas_20260310_181606.jpg', "What is Las Fallas? Valencia's fire festival explained", 'Fallas, ninots, the mascletà and why everything burns on 19 March'),
    ('en/guides/what-are-las-fallas-valencia-explained', 'fallas_20260312_174901.jpg', 'Mascletà in Valencia: every day at 2 pm from 1 to 19 March', 'Where it happens, when to arrive and why you need earplugs'),
    ('en/guides/what-are-las-fallas-valencia-explained', 'fallas_20260313_224200.jpg', 'Las Fallas for free: what you can see without paying', 'The fallas in the streets, the mascletà, the flower offering and the Cremà are free'),
    ('en/guides/where-to-stay-las-fallas-valencia', 'fallas_20260313_230422.jpg', 'When to book a hotel for Las Fallas 2027', 'Prices go up fast in March. Which nights to book and which areas are cheaper'),
    ('en/guides/las-fallas-valencia-2027', 'fallas_20260311_234119.jpg', 'Planning a trip to Las Fallas 2027 in Valencia', 'Dates, where to stay, getting around and practical tips'),
    ('en/guides/what-are-las-fallas-valencia-explained', 'fallas_20260310_181622.jpg', 'Ninots: the giant figures of Las Fallas that end up in flames', 'What a ninot is, how much a falla costs and which one is saved from the fire'),
    ('es/guias/que-son-las-fallas-de-valencia', 'fallas_20260313_230503.jpg', 'Fallas 2027: los días grandes son del 15 al 19 de marzo', 'Qué pasa cada día de las Fallas y cómo organizar el viaje a Valencia'),
    ('es/guias/fallas-2027-donde-alojarse', 'fallas_20260310_181712.jpg', 'Dónde alojarse en Fallas 2027: los mejores barrios de Valencia', 'Ciutat Vella, Ruzafa, la playa o un barrio tranquilo con metro. Precios y cuándo reservar'),
    ('es/guias/que-son-las-fallas-de-valencia', 'fallas_20260310_181655.jpg', 'Qué son las Fallas de Valencia, explicado fácil', 'Fallas, ninots, mascletà y por qué todo arde el 19 de marzo'),
    ('es/guias/fallas-2027-donde-alojarse', 'fallas_20260309_231509.jpg', 'Cuándo reservar hotel para Fallas 2027', 'En marzo los precios suben rápido. Qué noches reservar y qué barrios salen más baratos'),
    ('es/guias/que-son-las-fallas-de-valencia', 'fallas_20260313_225513.jpg', 'Mascletà en Valencia: cada día a las 14:00 del 1 al 19 de marzo', 'Dónde es, cuándo llegar y por qué hacen falta tapones'),
    ('es/guias/que-son-las-fallas-de-valencia', 'fallas_20260313_222253.jpg', 'Fallas gratis: todo lo que puedes ver sin pagar', 'Las fallas en la calle, la mascletà, la Ofrenda y la Cremà son gratis'),
    # 18.12.2026 (план Pinterest, «да» 02:02): вторая пачка до марта, темы под запросы. Выходят через общую очередь
    ('en/guides/las-fallas-valencia-transport-safety-tips', 'fallas_20260313_130011.jpg', 'What to pack for Las Fallas: March weather in Valencia', 'What to wear in March, earplugs, a power bank and the small things most visitors forget'),
    ('en/guides/las-fallas-valencia-transport-safety-tips', 'fallas_20260313_222254.jpg', 'Las Fallas with kids: what to know before you go', 'Noise, crowds, firecrackers and how to enjoy Fallas in Valencia with children'),
    ('en/guides/las-fallas-valencia-transport-safety-tips', 'fallas_20260313_224909.jpg', 'Getting around Valencia during Las Fallas: metro, taxi, car', 'Night metro, closed stations, streets closed to cars and how to get in from the airport'),
    ('en/guides/what-are-las-fallas-valencia-explained', 'fallas_20260321_215431.jpg', 'The Ofrenda: flowers for the Virgin on 17 and 18 March', 'The flower offering of Las Fallas in Plaza de la Virgen, when it happens and what you will see'),
    ('en/guides/what-are-las-fallas-valencia-explained', 'fallas_20260319_212348.jpg', 'The Cremà: the night Valencia burns its Fallas, 19 March', 'What happens on the last night of Las Fallas 2027 and what time the fires start'),
    ('en/guides/where-to-stay-las-fallas-valencia', 'fallas_20260313_225457.jpg', 'Quiet areas to stay during Las Fallas 2027', 'Benimaclet, Campanar and the beach: calmer and often cheaper, a metro ride from the centre'),
    ('en/guides/las-fallas-valencia-2027', 'fallas_20260321_215744.jpg', 'Las Fallas 2027 day by day: from the mascletà to the Cremà', 'Plantà on 15 and 16 March, flower offering on 17 and 18, Cremà on Friday 19 March'),
    ('es/guias/fallas-valencia-transporte-seguridad-consejos', 'fallas_20260313_130011.jpg', 'Qué llevar a las Fallas: el tiempo en marzo en Valencia', 'Ropa para marzo, tapones, batería externa y lo que casi todos olvidan'),
    ('es/guias/fallas-valencia-transporte-seguridad-consejos', 'fallas_20260313_222254.jpg', 'Fallas con niños: lo que hay que saber antes de ir', 'Ruido, multitudes, petardos y cómo disfrutar de las Fallas en familia'),
    ('es/guias/fallas-valencia-transporte-seguridad-consejos', 'fallas_20260313_224909.jpg', 'Cómo moverse por Valencia en Fallas: metro, taxi y coche', 'Metro de noche, estaciones cerradas, calles cortadas y cómo llegar desde el aeropuerto'),
    ('es/guias/que-son-las-fallas-de-valencia', 'fallas_20260321_215447.jpg', 'La Ofrenda de flores de las Fallas: 17 y 18 de marzo', 'El manto de flores de la Virgen en Valencia, cuándo es y qué vas a ver'),
    ('es/guias/que-son-las-fallas-de-valencia', 'fallas_20260319_212348.jpg', 'La Cremà: la noche en que Valencia quema las Fallas', 'Qué pasa el 19 de marzo de 2027 y a qué hora empieza a arder todo'),
]
FALLAS_START = datetime.datetime(2026, 12, 10, 5, 0, tzinfo=datetime.timezone.utc)

FALLAS_2 = datetime.datetime(2026, 12, 18, 2, 0, tzinfo=datetime.timezone.utc)
def fallas_when(i):
    return FALLAS_START + datetime.timedelta(hours=12 * i) if i < 14 else FALLAS_2

def fallas_extra_row(i):
    path, src, title, desc = FALLAS_EXTRA[i]
    when = fallas_when(i)
    out = IMG / 'fallas' / f'extra-{i + 1}.jpg'
    if not out.exists():
        try:
            (new_pin('', title, desc, ROOT / 'tools' / 'pin_src' / src, out, i) if NEW_DESIGN
             else make_pin(title, ROOT / 'tools' / 'pin_src' / src, out))
        except Exception as e:
            print('картинка не вышла', out.name, str(e)[:80]); return None
    img = f"{BASE}/pins/img/fallas/{out.name}"
    link = f"{BASE}/{path}?src=pin&v=f{i + 1}" + utm('fallas', f'extra-{i + 1}')
    return (f"<item><title>{html.escape(title)}</title><link>{html.escape(link)}</link>"
            f"<guid isPermaLink=\"false\">fallas-extra-{i + 1}</guid><pubDate>{format_datetime(when)}</pubDate>"
            f"<description>{html.escape(desc)}</description>"
            f"<enclosure url=\"{img}\" type=\"image/jpeg\" length=\"{out.stat().st_size}\"/>"
            f"<media:content url=\"{img}\" medium=\"image\" type=\"image/jpeg\" width=\"{W}\" height=\"{H}\"/></item>")

# 24.12.2026 (Евгений «да» 23:45): 12 пинов под запросы из Pinterest Trends, свои фото, без его лица. Ведут на статьи.
# (лента, номер, адрес статьи, шаблон, фото, заголовок, строки чек-листа или подпись, кнопка или цвет, описание пина)
ZAPROS_KOGDA = datetime.datetime(2026, 12, 24, 23, 0, tzinfo=datetime.timezone.utc)
ZAPROS = [
    ('en', 1, 'en/guides/moving-to-spain-checklist', 'check', 'vlc_20260221_173901.jpg', 'Moving to Spain Checklist',
     ['Choose the right visa', 'Gather your documents', 'Find a place to live', 'Register your address', 'Get your TIE card'], 'Full list + PDF planner',
     'Moving abroad checklist for Spain: visa, documents, housing, address registration and TIE card, step by step'),
    ('en', 2, 'en/guides/spain-packing-list', 'answer', 'f_b23.jpg', 'What to Pack for Spain in March', 'Clothes, shoes and what most people forget', 'WARM',
     'Spain packing list for spring: what to wear in March, day and night temperatures, shoes and what to leave at home'),
    ('fallas', 3, 'en/guides/where-to-stay-las-fallas-valencia', 'answer', 'fallas_20260313_230422.jpg', 'Las Fallas 2027: Where to Stay in Valencia', 'Best areas, prices and when to book', 'GOLD',
     'Where to stay in Valencia for Las Fallas 2027: Old Town, Ruzafa, the beach or a quiet area on the metro'),
    ('en', 4, 'en/guides/spanish-phrases-for-living-in-spain', 'check', 'f_b45.jpg', 'Spanish Phrases for Travelers',
     ['¿Cuánto cuesta? How much is it?', 'No entiendo. I do not understand', 'Me duele aquí. It hurts here', 'Es una urgencia. An emergency', '¿Lo puede repetir? Can you repeat it?'], 'More phrases on the site',
     'Useful Spanish phrases with pronunciation: at the doctor, bank, pharmacy and when renting a home'),
    ('en', 5, 'en/guides/spain-packing-list', 'check', 'f_b12.jpg', 'Study Abroad in Spain: Packing List',
     ['School letter and insurance', 'Photos for your cards', 'Two plug adapters', 'Medicines for the first weeks', 'One warm set for the room'], 'Full list on the site',
     'Study abroad packing list for a semester in Spain: papers, clothes, adapters and what is cheaper to buy there'),
    ('en', 6, 'en/guides/spanish-courses-valencia-how-to-choose-a-school', 'answer', 'f_b26.jpg', 'Learn Spanish in Valencia, Spain', 'Schools, prices and how to choose', 'LIGHT',
     'How to learn Spanish in Spain: types of courses, language school prices in Valencia, free classes and start dates in 2027'),
    ('en', 7, 'en/guides/valencia-in-3-days-itinerary', 'answer', 'vlc_20260221_174113.jpg', 'Valencia, Spain: What to Do in 3 Days', 'Old town, City of Arts, beach and Albufera', 'GOLD',
     'Valencia Spain itinerary for 3 days: walking route, where to eat, prices and getting around'),
    ('en', 8, 'en/guides/spain-itinerary-10-days', 'answer', 'f_a17.jpg', 'Madrid, Valencia and Barcelona in 10 Days', 'Spain itinerary by fast train', 'WARM',
     '10 days in Spain by train: Madrid, Valencia and Barcelona with travel times and how many nights to stay'),
    ('en', 9, 'en/guides/spain-road-trip-itinerary-from-valencia', 'answer', 'f_a40.jpg', 'Spain Road Trip: 7 Days from Valencia', 'Castles, walled towns and driving times', 'LIGHT',
     'Spain road trip itinerary for a week: Peñíscola, Morella, Teruel, Albarracín and Cuenca, with driving times'),
    ('fallas', 10, 'en/guides/las-fallas-valencia-transport-safety-tips', 'check', 'fallas_20260313_214621.jpg', 'Las Fallas 2027 Packing List',
     ['Earplugs for the mascletà', 'Comfortable shoes', 'Warm jacket for the night', 'Power bank', 'Small bag with a zip'], 'Full tips on the site',
     'What to bring to Las Fallas in Valencia: March weather, earplugs, shoes and small things visitors forget'),
    ('es', 11, 'es/guias/que-llevar-en-la-maleta-viaje-a-espana', 'check', 'vlc_20260221_173827.jpg', 'Lista de maleta para viajar a España',
     ['Documentos y copia en el móvil', 'Zapatos cómodos', 'Una capa de abrigo', 'Adaptador de enchufe', 'Batería externa'], 'Lista completa en la web',
     'Lista de maleta para un viaje a España según la época del año: ropa, documentos y qué dejar en casa'),
    ('fallas', 12, 'es/guias/que-son-las-fallas-de-valencia', 'answer', 'fallas_20260311_234119.jpg', 'Fallas de Valencia 2027: qué ver y cuándo', 'Fechas, actos y lo que es gratis', 'WARM',
     'Fallas de Valencia 2027: calendario del 28 de febrero al 19 de marzo, mascletà, Ofrenda, Cremà y qué ver gratis'),
]

def zapros_row(z):
    import pin_tpl as T
    key, n, path, kind, src, title, a, b, desc = z
    out = IMG / key / f'z{n}.jpg'
    if not out.exists():
        src = ROOT / 'tools' / 'pin_src' / src
        im = T.checklist(src, title, a, b, center=(.5, .5)) if kind == 'check' else T.answer(src, title, a, '', getattr(T, b), (.5, .4))
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out, 'JPEG', quality=82, optimize=True)
    img = f"{BASE}/pins/img/{key}/{out.name}"
    link = f"{BASE}/{path}?src=pin&v=z{n}" + utm(key, f'z{n}')
    return (f"<item><title>{html.escape(title)}</title><link>{html.escape(link)}</link>"
            f"<guid isPermaLink=\"false\">zapros-{n}</guid><pubDate>{format_datetime(ZAPROS_KOGDA)}</pubDate>"
            f"<description>{html.escape(desc)}</description>"
            f"<enclosure url=\"{img}\" type=\"image/jpeg\" length=\"{out.stat().st_size}\"/>"
            f"<media:content url=\"{img}\" medium=\"image\" type=\"image/jpeg\" width=\"{W}\" height=\"{H}\"/></item>")

PINY_KOGDA = datetime.datetime(2026, 12, 31, 18, 0, tzinfo=datetime.timezone.utc)
# где на фото главное по высоте: 0 — верх, 1 — низ
FOKUS = {'fallas_20260313_130010.jpg': .12, 'fallas_20260313_224200.jpg': .22, 'fallas_20260311_234119.jpg': .15, 'n_cafe2.jpg': .85, 'n_cafe.jpg': .75,
         'fallas_20260313_230422.jpg': .42, 'fallas_20260319_221651.jpg': .4, 'f_b0.jpg': .4, 'n_naranjo.jpg': .4, 'n_ayunt.jpg': .4}
def piny_kartinka(z, src):
    import pin_tpl as T
    kind, a = z[3], z[5:-1]
    return {'plan': T.plan, 'big': T.big, 'prices': T.prices, 'check': T.checklist}[kind](src, *a, center=(.5, FOKUS.get(Path(src).name, .5)))
def cifry_net(z):
    """Цифры с картинки, которых нет на странице. Цены на сайте обновились — пин со старыми ценами не выходит"""
    p = SITE / (z[2] + '.html')
    if not p.exists(): return ['нет страницы']
    t = re.sub(r'<(script|style).*?</\1>', ' ', p.read_text(encoding='utf-8'), flags=re.S); t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    est = set(re.findall(r'\d+(?:[.,]\d+)*', t)) | {str(v) for k, v in {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}.items() if re.search(k, t, re.I)}
    return sorted(set(re.findall(r'\d+(?:[.,]\d+)*', str(z[5:]))) - est)
def piny_row(z):
    key, mk, path, kind, src = z[:5]; title, desc = z[5], z[-1]
    out = IMG / key / f'p-{mk}.jpg'
    if not out.exists():
        src = pin_foto.vybrat(src[5:], f'p-{mk}', ROOT / 'tools' / 'pin_src') if src.startswith('тема:') else ROOT / 'tools' / 'pin_src' / src
        out.parent.mkdir(parents=True, exist_ok=True)
        piny_kartinka(z, src).save(out, 'JPEG', quality=84, optimize=True)
    img = f"{BASE}/pins/img/{key}/{out.name}"
    link = f"{BASE}/{path}?src=pin&v={mk}" + utm(key, f'p-{mk}')
    return (f"<item><title>{html.escape(title)}</title><link>{html.escape(link)}</link>"
            f"<guid isPermaLink=\"false\">piny-{mk}</guid><pubDate>{format_datetime(PINY_KOGDA)}</pubDate>"
            f"<description>{html.escape(desc)}</description>"
            f"<enclosure url=\"{img}\" type=\"image/jpeg\" length=\"{out.stat().st_size}\"/>"
            f"<media:content url=\"{img}\" medium=\"image\" type=\"image/jpeg\" width=\"{W}\" height=\"{H}\"/></item>")

# 18.12.2026 (Евгений «да», срочно): потолок — не больше DAY_MAX новых пинов в день на ВЕСЬ аккаунт.
# Раньше выходило около 75 в день, новому аккаунту это грозит блокировкой домена за спам.
#   — что и когда вышло, хранит sait/pins/queue.json (ключ «лента/имя картинки»)
#   — на одну и ту же страницу не чаще раза в URL_GAP дней
#   — в ленте лежит только вышедшее за KEEP дней, чтобы Pinterest не делал старое повторно
# Поменять темп — DAY_MAX и SLOTS.
# 31.12.2026 (Евгений «да» 18:13): было 5, стало 3 в день, каждый день, вдолгую. Суд в конце июня 2027
DAY_MAX = 3
# 24.12.2026 (Евгений «да» 23:20, после совещания с GPT и Muse): места дня раздаются по темам.
# 2 поездки и Фальяс, 1 чек-листы и наши PDF, 1 испанский и школы, 1 документы на испанском. Русских пинов больше нет:
# русских подписчиков в Pinterest мало, а язык сбивает алгоритм. Лента rss-ru.xml остаётся, новое в неё не идёт.
# Место = (лента, что искать в адресе страницы); None — любая страница ленты
# 31.12.2026: 1) Фальяс (после праздника — поездки), 2) Валенсия и что взять с собой, 3) по дням недели: переезд, цены, фразы, документы на испанском
R = re.compile
POEZD = R(r'valencia-in|itinerary|road-trip|packing|albufera|city-of-arts|day-trips|ferry')
PEREEZD = R(r'moving-to-spain-checklist|cost-of-living|spanish-phrases')
DOKUM = R(r'/(?:arraigo|nacional|homolog|canje|examen-|nie-|empadron|visado|mudarse|que-llevar|como-va-lo-mio|valencia-en|precios|cursos-de)|/es/$')
SHKOLY = R(r'spanish-(?!phrases|citiz|flat)|learn-spanish|studying-spanish|summer-camp|student-visa')
TRETIY = [PEREEZD, DOKUM, PEREEZD, SHKOLY, DOKUM, PEREEZD, DOKUM]      # пн … вс
FALLAS_DO = datetime.date(2027, 3, 17)
def slots(den):
    t = TRETIY[den.weekday()]
    return [('fallas', None) if den <= FALLAS_DO else ('en', POEZD), ('en', POEZD), ('es' if t is DOKUM else 'en', t)]
SPARE = [('en', PEREEZD), ('en', POEZD), ('es', DOKUM), ('fallas', None), ('en', None), ('es', None)]      # кто берёт место, если по теме дать нечего
# что вообще пиним: темы, которые ищут в Pinterest и под которые есть товар. Барселона и Мадрид отдельно — нет, своих фото оттуда нет
MOZHNO = {'en': R(POEZD.pattern + '|' + PEREEZD.pattern + '|' + SHKOLY.pattern + r'|dele-a2|ccse|degree-|nie-|empadron|renting-apartment|student|/en/$'),
          'es': R(DOKUM.pattern + r'|dele-a2|ciudad-artes|albufera|campamento|3-dias')}
CHUZHIE = R(r'barcelona|madrid|sevill?|alicante')
URL_GAP = 7
# 24.12.2026: было 3 дня. Pinterest читает ленту раз в сутки и часть пинов на той же доске делал заново (2–3 раза).
# 30 часов хватает на одно чтение, повтору взяться неоткуда
KEEP = 1.25
# 24.12.2026: что ищут в Pinterest по Испании (Trends, США): spain outfits, winter outfits, aesthetic, города. Про хозяев,
# залоги, счета и налоги не ищут, а с 18.12 они заняли 8 из 12 английских мест. На EN сначала поездки, остальное — когда поездок нет
POEZDKI = re.compile(r'fallas|valencia-in|itinerary|road-trip|packing|airport|barcelona|city-of-arts|albufera|day-trips|train|ferry|luggage|esim|car-rental|christmas|new-years|three-kings|january-sales|flight|boat|90-180|driving|summer-camp|spanish-(?:courses|phrases)|moving-to')
NE_POEZDKI = re.compile(r'renting|landlord|deposit-until|upfront')
def poezdka(key, url):
    s = url.rsplit('/', 1)[-1]
    return key != 'en' or bool(POEZDKI.search(s) and not NE_POEZDKI.search(s))
NEWS_FRESH = 3                                       # новость старше 3 дней в очередь не идёт
QUEUE = OUT / 'queue.json'
NEWS_SLUG = re.compile(r'\d{4}-\d\d-\d\d-')
SEASON = re.compile(r'christmas|navidad|new-years|nochevieja|three-kings|reyes|rozhd|novyj-god|novogod', re.I)
SEASON_END = datetime.datetime(2027, 1, 4, tzinfo=datetime.timezone.utc)

# 18.12.2026: доски под запросы. Лента sait/pins/rss-<ключ>.xml готовится всегда, но пины идут в неё только после того,
# как доска создана в Pinterest и лента к ней подключена — тогда вписать ключ в TOPICS_ON. До этого всё идёт в общие EN/ES.
# Порядок важен: берётся первая подошедшая тема (ищем в адресе статьи)
TOPICS = {
    'spanish':  ('en', 'Learn Spanish in Spain', re.compile(r'spanish-(course|summer|school|lesson|phrases)|learn-spanish|studying-spanish')),
    'routes':   ('en', 'Spain Itineraries and Road Trips', re.compile(r'10-days|road-trip|-train|car-rental|ferry|packing')),
    'moving':   ('en', 'Moving to Spain Checklist', re.compile(r'moving|cost-of-living|-visa|renting|apartment|landlord|mortgage|buying-a-home|nie-|arraigo|empadron|degree-|ccse|citizenship|90-180|driving-in|health|-bank')),
    'valencia': ('en', 'Valencia Travel Guide', re.compile(r'valencia|albufera')),
    'vervlc':   ('es', 'Qué ver en Valencia', re.compile(r'valencia|albufera')),
}
TOPICS_ON = {'moving', 'routes', 'valencia', 'vervlc', 'spanish'}      # 19–23.12.2026 — все 5 досок созданы, ленты подключены

def topic_of(key, slug, only_on=True):
    for t, (lang, _, rx) in TOPICS.items():
        if lang == key and rx.search(slug):
            return t if (t in TOPICS_ON or not only_on) else None
    return None

def candidates(now, vyshlo=()):
    """Всё, что уже могло бы выйти: {лента: [dict(id, url, when, v, row)]}; картинка рисуется только при вызове row()."""
    pool = photo_pool()
    cand = {k: [] for k in [*FEEDS, 'fallas']}
    for key, (path, _, _) in FEEDS.items():
        items = []
        for p in (SITE / path).glob('*.html'):
            if p.stem in SKIP: continue
            if key != 'news' and NEWS_SLUG.match(p.stem): continue      # новости на EN/ES лежат среди гайдов, в пины не берём
            if SEASON.search(p.stem) and now > SEASON_END: continue      # рождественское после праздников не пиним
            it = parse(p)
            if not it: continue
            it['url'] = f'{BASE}/{path}/{p.stem}'
            it['slug'] = p.stem
            items.append(it)
        items.sort(key=lambda x: x['date'], reverse=True)
        if key in ('ru', 'news'): items = items[:LIMIT]
        for it in PRODUCTS.get(key, []) + items:
            dt = to_dt(it['date'])
            for v in range(VARIANTS if key != 'news' else 1):
                when = dt + datetime.timedelta(days=STEP * v)
                if v and now < when: continue
                cand[key].append(dict(id=f"{key}/{it['slug']}#{v + 1}", url=it['url'], when=when, v=v,
                                      row=lambda key=key, it=it, v=v, when=when: pin_row(key, it, v, pool, when)))
            if key not in ('news', 'ru') and FALLAS.search(it['slug'] + ' ' + it['title']):
                def frow(key=key, it=it, dt=dt):
                    r = pin_row(key, it, 0, pool, dt)
                    return r and r.replace('</guid>', '-fallas</guid>')
                cand['fallas'].append(dict(id=f"fallas/{key}-{it['slug']}", url=it['url'], when=dt, v=0, row=frow))
    for i, (path, *_) in enumerate(FALLAS_EXTRA):
        when = fallas_when(i)
        if now < when: continue
        cand['fallas'].append(dict(id=f'fallas/extra-{i + 1}', url=f'{BASE}/{path}', when=when, v=0,
                                   row=lambda i=i: fallas_extra_row(i)))
    for i, z in enumerate(PINY):      # написанные руками идут первыми, внутри темы по порядку списка
        if f'piny/{z[1]}' not in vyshlo and cifry_net(z): print('::warning::пин', z[1], 'пропущен, на странице другие цифры'); continue
        cand[z[0]].append(dict(id=f'piny/{z[1]}', url=f'{BASE}/{z[2]}', when=PINY_KOGDA, v=0, first=1000 - i, row=lambda z=z: piny_row(z)))
    for z in ZAPROS:
        if now >= ZAPROS_KOGDA:
            cand[z[0]].append(dict(id=f'zapros/{z[1]}', url=f'{BASE}/{z[2]}', when=ZAPROS_KOGDA, v=0, first=1, row=lambda z=z: zapros_row(z)))
    return cand

def release(cand, q, now):
    """Выпускает сегодняшние места. q['out'] = {id: {'t': время, 'url': страница}}."""
    out = q['out']
    today = now.astimezone(MADRID).date()
    day = lambda t: datetime.datetime.fromisoformat(t).astimezone(MADRID).date()
    left = DAY_MAX - sum(1 for x in out.values() if day(x['t']) == today)
    if q.get('full_day') == today.isoformat(): left = 0
    last = {}
    for x in out.values():
        last[x['url']] = max(last.get(x['url'], ''), x['t'])

    def pick(slot):
        key, rx = slot
        best = None
        for c in cand[key]:
            if c['id'] in out or (rx and not rx.search(c['url'])): continue
            if key == 'news' and now - c['when'] > datetime.timedelta(days=NEWS_FRESH): continue
            if key in MOZHNO and not c.get('first') and (CHUZHIE.search(c['url']) or not MOZHNO[key].search(c['url'])): continue
            t = last.get(c['url'])
            if t and now - datetime.datetime.fromisoformat(t) < datetime.timedelta(days=URL_GAP): continue
            rank = (c.get('first', 0), poezdka(key, c['url']), c['v'] == 0, c['when'])   # сначала поездки (EN), потом новые статьи, потом новые картинки старых
            if best is None or rank > best[0]: best = (rank, c)
        return best and best[1]

    n = 0
    for slot in slots(today)[DAY_MAX - left:] if left > 0 else []:
        for s in [slot] + [k for k in SPARE if k != slot]:
            c = pick(s)
            if not c: continue
            t = now.isoformat(timespec='seconds')
            out[c['id']] = {'t': t, 'url': c['url']}
            last[c['url']] = t
            n += 1
            print('вышел', c['id']); NOVYE.add(c['id'])
            break
    return n

def build(now=None):
    OUT.mkdir(exist_ok=True)
    now = now or datetime.datetime.now(datetime.timezone.utc)
    q = json.loads(QUEUE.read_text(encoding='utf-8')) if QUEUE.exists() else None
    cand = candidates(now, (q or {}).get('out', ()))
    if q is None:   # первый запуск: всё, что уже было в лентах, считаем вышедшим раньше; сегодняшний день полон
        q = {'full_day': now.astimezone(MADRID).date().isoformat(), 'out': {}}
        for lst in cand.values():
            for c in lst:
                t = min(c['when'], now).isoformat(timespec='seconds')
                q['out'][c['id']] = {'t': t, 'url': c['url'], 'old': 1}
    pin_foto.USED = q.setdefault('foto', {}); NOVYE.clear()
    release(cand, q, now)
    QUEUE.write_text(json.dumps(q, ensure_ascii=False, indent=0), encoding='utf-8')
    heads = {**{k: (t, l) for k, (_, t, l) in FEEDS.items()}, 'fallas': ('Fallas 2027 Valencia — Kalmykov Group', 'en')}
    heads.update({t: (f'{name} — Kalmykov Group', lang) for t, (lang, name, _) in TOPICS.items()})
    slug = lambda c: c['url'].rsplit('/', 1)[-1]
    for key, (ftitle, lang) in heads.items():
        src = ([c for c in cand[TOPICS[key][0]] if topic_of(TOPICS[key][0], slug(c), False) == key] if key in TOPICS
               else [c for c in cand[key] if not topic_of(key, slug(c))])
        done = sorted((c for c in src if c['id'] in q['out']), key=lambda c: q['out'][c['id']]['t'], reverse=True)
        fresh = [c for c in done if now - datetime.datetime.fromisoformat(q['out'][c['id']]['t']) < datetime.timedelta(days=KEEP)
                 and not q['out'][c['id']].get('old')]
        rows = [r for c in (fresh or done[:1]) for r in [c['row']()] if r]   # совсем пустую ленту Pinterest может отключить
        xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">'
               f'<channel><title>{html.escape(ftitle)}</title><link>{BASE}/</link><description>{html.escape(ftitle)}</description>'
               f'<language>{lang}</language>' + ''.join(rows) + '</channel></rss>\n')
        (OUT / f'rss-{key}.xml').write_text(xml, encoding='utf-8')
        print(key, len(rows))
    QUEUE.write_text(json.dumps(q, ensure_ascii=False, indent=0), encoding='utf-8')      # какие фото уже взяты

if __name__ == '__main__':
    build()
