# -*- coding: utf-8 -*-
"""24.12.2026: у каждой статьи EN, ES, RU, UA есть своё фото Евгения. Раньше фото было у 10 статей, у остальных в разметке стояла одна
общая картинка og.jpg: Google не ставил фото в выдачу и не брал страницы в Discover (туда нужна картинка от 1200 точек).
Снимки — sait/foto/tema/*.jpg, 1200×675, без EXIF, людей крупно и номеров машин. Своё фото в тексте (![подпись](/foto/…)) главнее.
Новую тему добавить: снимок в папку, строка в PODPISI и правило в PRAVILA. Проверка — tools/test_roboty.py."""
import re

PODPISI = {  # ru, uk, en, es: только то, что на снимке
    'doroga': ('Проспект в Валенсии днём', 'Проспект у Валенсії вдень', 'An avenue in Valencia on a sunny day', 'Una avenida de Valencia en un día de sol'),
    'avtobus': ('Городской автобус EMT в Валенсии', 'Міський автобус EMT у Валенсії', 'An EMT city bus in Valencia', 'Un autobús de la EMT en Valencia'),
    'nebo': ('Вечернее небо над Валенсией', 'Вечірнє небо над Валенсією', 'Evening sky over Valencia', 'El cielo de Valencia al atardecer'),
    'more': ('Средиземное море у Валенсии', 'Середземне море біля Валенсії', 'The Mediterranean near Valencia', 'El Mediterráneo cerca de Valencia'),
    'rynok': ('Фруктовая лавка в Валенсии', 'Фруктова крамниця у Валенсії', 'A fruit shop in Valencia', 'Una frutería de Valencia'),
    'obuv': ('Витрина магазина в Валенсии', 'Вітрина магазину у Валенсії', 'A shop window in Valencia', 'Un escaparate de Valencia'),
    'katok': ('Каток на площади мэрии в Валенсии', 'Ковзанка на площі мерії у Валенсії', 'The Christmas ice rink on Valencia\'s town hall square', 'La pista de hielo de la plaza del Ayuntamiento de Valencia'),
    'flagi': ('Флаги Валенсии, Испании и Евросоюза', 'Прапори Валенсії, Іспанії та Євросоюзу', 'Flags of Valencia, Spain and the European Union', 'Banderas de la Comunitat Valenciana, España y la Unión Europea'),
    'balkony': ('Жилые дома в центре Валенсии', 'Житлові будинки в центрі Валенсії', 'Apartment buildings in central Valencia', 'Edificios de viviendas en el centro de Valencia'),
    'meriya': ('Площадь мэрии в Валенсии', 'Площа мерії у Валенсії', 'Valencia\'s town hall square', 'La plaza del Ayuntamiento de Valencia'),
    'muzey': ('Музей науки в Валенсии', 'Музей науки у Валенсії', 'The science museum in Valencia', 'El Museo de las Ciencias de Valencia'),
    'bankomat': ('Банкомат в Валенсии', 'Банкомат у Валенсії', 'A cash machine in Valencia', 'Un cajero automático en Valencia'),
    'apelsiny': ('Апельсиновое дерево в Валенсии', 'Апельсинове дерево у Валенсії', 'An orange tree in Valencia', 'Un naranjo en Valencia'),
}
PRAVILA = [(re.compile(r), f) for r, f in (   # первое совпадение по адресу статьи
    (r'fallas|falyas', 'meriya'),
    (r'christmas-in|navidad-en|rozhdest|new-years-eve|nochevieja|three-kings|reyes|korol|christmas-lights|winter-day|escapadas-navidad|prazdniki', 'katok'),
    (r'cafetera|coffee-machine|kofemashin|sales|rebajas|rasprod|clothes|(^|-)ropa|odezhd|electronics|tecnologia|tehnik', 'obuv'),
    (r'ferry|parom|boat|lodk|navegacion|ferris|borrasca|dana', 'more'),
    (r'airport-to|aeropuerto-de-.*-al|iz-aeroporta|train|(^|-)tren|(^|-)ave-|renfe|cercanias|high-speed|bus(es)?-|autobus', 'avtobus'),
    (r'(^|-)car-|coche|avto|v16|v-16|driving|carnet|voditelsk|prava-v|road|carretera|dgt|puente|long-weekend|na-mashine', 'doroga'),
    (r'landlord-keep|devolucion-fianza', 'balkony'),
    (r'arts-and|artes', 'muzey'),
    (r'medicos', 'flagi'),
    (r'strike|huelga|paro-|flight|vuelo|airport|aeropuerto|airlines|esim|weather|frio|ees|etias', 'nebo'),
    (r'bank|cuenta|schet|cost-of|cuanto-cuesta|skolko-stoit-uchit|skolko-deneg|iva-|vat', 'bankomat'),
    (r'landlord|propietario|hozyain|zalog|fianza', 'balkony'),
    (r'medicos|arraigo|vnzh|zashchit|protec|nie|tie|visa|visado|viza|ccse|dele-a2|grazhdanstv|nacional|citizen|degree|homolog|diplom|padron|propisk|pmzh|90-180|extranjer|itp|tax|nalog|poshlin|fees|tasas|register', 'flagi'),
    (r'rent|alquil|arend|flat|apartment|piso|kvartir|landlord|propietario|hozyain|zalog|fianza|home|vivienda|svet|luz|electric|damp|syrost|humedad|bed|sabanas|postel', 'balkony'),
    (r'packing|maleta|veshchey|moving|mudarse|pereezd|primeros|s-chego|outage|apagon|sveta', 'rynok'),
    (r'valencia|valensi|itinerary|marshrut|ruta|route|dias|barcelona', 'muzey'))]
YAZ = {'ru': 0, 'uk': 1, 'ua': 1, 'en': 2, 'es': 3}


def vybrat(slug):
    s = re.sub(r'^\d{4}-\d\d-\d\d-', '', slug)
    if re.search(r'(^|-)(car-rental|rental-car|alquiler-coche|alquilar-coche|arenda-avto|seguro-alquiler-coche|strahovka-pri-arende)', s): return 'doroga'
    return next((f for r, f in PRAVILA if r.search(s)), 'apelsiny')


def vstavit(slug, body, lang):
    """Нет своего фото — ставит снимок по теме после первого абзаца."""
    if re.search(r'^!\[[^\]]*\]\(/foto/', body, re.M): return body
    f = vybrat(slug); a, _, b = body.lstrip('\n').partition('\n\n')
    return f'{a}\n\n![{PODPISI[f][YAZ[lang]]}](/foto/tema/{f}.jpg)\n\n{b}' if b else body
