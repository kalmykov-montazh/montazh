# 31.12.2026 (Евгений 18:13): робот пинов сам берёт фото из архива «Брокер/Посты/Фото» по описанию «_темы фото.json».
# Новые фото подхватываются сами: появилось в архиве, внесли теги в опись — с этого часа участвует в выборе.
# Без описания фото НЕ берётся. Повторов нет: взятое записывается в sait/pins/queue.json, раздел 'foto'.
# Список файлов робот кладёт в foto.txt (rclone lsf, как в ekonomika.yml). Нет списка — работают фото из tools/pin_src
import hashlib, json, os, re, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageOps, ImageStat
REMOTE = 'montazh:Брокер/Посты/'
# это в пины не идёт никогда
BAN = {'Максим', 'семья', 'я', 'лицо человека', 'не публиковать', 'дубль кадра', 'архив', 'украина', 'харьков', 'египет', 'турция', 'греция', 'чехия',
       'франция', 'дьяковцы', 'война', 'дети', 'детский сад', 'дети без лиц', 'протест', 'палатки', 'полиция', 'каннабис', 'номера машин', 'лица кассиров',
       'человек в кадре', 'люди', 'толпа', 'туристы', 'чек', 'митинг', 'пикет', 'политика', 'забастовка', 'мусор', 'кража велосипеда', 'бездомные', 'пожар',
       'каритас', 'разрушения', 'последние 4 цифры карты', 'карточка поста', 'деньги', 'юмор', 'реклама', 'рождество', 'украшения', 'ёлка', 'вертеп', 'хэллоуин',
       'чёрная пятница', 'табличка', 'объявления', 'афиша', 'продажа', 'агентство', 'документы', 'ремонт', 'стройка', 'салон красоты', 'граффити', 'алкоголь',
       'сигареты', 'отель', 'техника', 'электроника', 'шашлык', 'праздник', 'концерт', 'работа', 'зал', 'спорт', 'обменка', 'больница', 'здоровье', 'аптека'}
# тема → (нужен хотя бы один тег, что ещё нельзя, запасные фото из tools/pin_src)
VLC = ['f_b12.jpg', 'f_b16.jpg', 'f_b24.jpg', 'f_b25.jpg', 'f_a25.jpg', 'f_a21.jpg', 'f_b35.jpg', 'n_ayunt.jpg', 'n_turia.jpg', 'n_calle.jpg', 'n_palmas.jpg', 'n_catedral.jpg']
VIDY = {'ночь', 'вечер', 'магазин', 'покупки', 'цены', 'еда', 'авто', 'машина', 'животные', 'витрина', 'интерьер'}
TEMY = {
    'gorod': ({'площадь', 'площадь мэрии', 'площадь Королевы', 'архитектура', 'фонтан', 'парк', 'пальмы'}, VIDY, VLC),
    'noch': ({'площадь', 'площадь мэрии', 'площадь Королевы', 'архитектура', 'фонтан'}, VIDY - {'ночь', 'вечер'}, ['f_b21.jpg', 'f_b36.jpg', 'f_b33.jpg', 'n_torres.jpg']),
    'more': ({'море', 'пляж', 'набережная'}, VIDY - {'вечер'}, ['f_a40.jpg', 'f_a44.jpg', 'n_mar.jpg', 'vlc_20260830_194703.jpg', 'n_saplaya.jpg', 'f_a43.jpg']),
    'rynok': ({'центральный рынок', 'фрукты', 'овощи', 'апельсины'}, {'ночь', 'мясо', 'Меркадона', 'Консум', 'авто'}, ['n_fruta1.jpg', 'n_fruta2.jpg', 'n_fruta3.jpg', 'n_fruta4.jpg', 'n_mercado1.jpg']),
    'eda': ({'паэлья', 'морепродукты', 'хамон'}, {'ночь', 'авто', 'консервы'}, ['n_paella.jpg', 'f_a46.jpg', 'n_marisco.jpg']),
    'kafe': ({'кафе', 'кофе', 'терраса'}, {'ночь', 'авто', 'магазин', 'цены'}, ['n_cafe.jpg', 'n_cafe2.jpg', 'f_a44.jpg']),
    'apelsiny': ({'апельсины', 'деревья', 'пальмы'}, VIDY, ['n_naranjo.jpg', 'f_b22.jpg', 'f_b10.jpg', 'f_b26.jpg']),
    'gory': ({'горы', 'скалы', 'Гарби'}, {'ночь', 'вечер', 'авто', 'машина'}, ['n_garbi.jpg', 'n_gatos.jpg', 'f_a19.jpg']),
    'transport': ({'автобус'}, {'ночь', 'авто'}, ['f_a28.jpg', 'f_a7.jpg', 'f_a6.jpg']),
    'dom': ({'дом', 'многоэтажки'}, VIDY | {'гараж', 'квартира'}, ['f_b11.jpg', 'f_b10.jpg', 'f_a21.jpg', 'f_a17.jpg', 'f_b22.jpg']),
    'ucheba': ({'азулежу', 'библиотека', 'учёба', 'памятник', 'церковь'}, {'ночь', 'авто', 'магазин'}, ['f_b3.jpg', 'f_b5.jpg', 'f_b45.jpg', 'f_b26.jpg']),
    'fallas': ({'фальяс', 'фалья', 'ниноты', 'маскелета'}, {'авто'}, ['n_falla1.jpg', 'n_falla2.jpg', 'fallas_20260313_214621.jpg', 'fallas_20260313_224200.jpg', 'fallas_20260313_230422.jpg',
               'fallas_20260319_221651.jpg', 'fallas_20260313_222246.jpg', 'fallas_20260311_234119.jpg', 'fallas_20260310_181622.jpg', 'fallas_20260313_225509.jpg', 'n_traje.jpg', 'fallas_20260313_230503.jpg']),
    'iskusstva': (set(), set(), ['vlc_20260221_173651.jpg', 'vlc_20260221_173827.jpg', 'vlc_20260221_173901.jpg', 'vlc_20260221_174113.jpg', 'n_hemis.jpg']),
}
# статья → тема, первая подошедшая
PO_ADRESU = [('fallas', r'fall|mascleta'), ('iskusstva', r'arts|artes'), ('eda', r'albufera|paella'), ('rynok', r'cost-of-living|precios|cheap|barat|sales|rebajas'),
             ('transport', r'airport|aeropuerto|train|tren|luggage|consigna|flight'), ('more', r'ferry|boat|navegacion'), ('gory', r'road-trip|en-coche|day-trips|escapadas'),
             ('ucheba', r'spanish-(?!citiz)|espanol|student|estudiante|phrases|frases|camp'), ('kafe', r'packing|maleta'),
             ('dom', r'rent|alquil|piso|apartment|home|vivienda|landlord|propietario'), ('gorod', r'.')]
NET = {'20261229_135813_057ed37c.jpg'}      # посмотрел глазами, в пин не годится (оранжевые заграждения)
USED = {}          # имя фото → пин; pins_build кладёт сюда q['foto'] и сохраняет обратно
_kesh = {}

def tema(slug): return next(t for t, rx in PO_ADRESU if re.search(rx, slug))

def _opis():
    if 'o' in _kesh: return _kesh['o']
    names, tags = [], {}
    f = Path(os.environ.get('FOTO_SPISOK', 'foto.txt'))
    if f.exists():
        names = [l.strip() for l in f.read_text('utf-8').splitlines() if l.strip().lower().endswith(('.jpg', '.jpeg'))]
        try:
            loc = os.environ.get('FOTO_TEMY')
            if not loc:
                loc = Path(tempfile.gettempdir()) / 'pin_temy.json'
                subprocess.run(['rclone', 'copyto', REMOTE + 'Фото/_темы фото.json', str(loc)], check=True, timeout=120)
            tags = json.loads(Path(loc).read_text('utf-8'))
        except Exception as e: print('::warning::опись фото не скачалась, беру фото из pin_src')
    _kesh['o'] = (names, tags); return _kesh['o']

def goditsya(tegi, t):
    nado, nelzya, _ = TEMY[t]; tegi = set(tegi)
    return bool(tegi & nado) and not tegi & (BAN | nelzya)

def kandidaty(t, klyuch, n=10):
    names, tags = _opis(); out = []
    for rel in names:
        b = rel.split('/')[-1]
        if b in USED or b in NET or 'замазано' in b or not goditsya(tags.get(b, []), t) or not re.match(r'\d{8}_\d{6}', b): continue
        ts = set(tags[b]); s = len(ts & TEMY[t][0]) * 3 + ('валенсия' in ts) * 2 + ('день' in ts) * 2 + ('небо' in ts) - 2 * ('улица' in ts and t != 'gorod')
        out.append((-s, hashlib.md5((klyuch + b).encode()).hexdigest(), rel))
    return [r for *_, r in sorted(out)[:n]]

def _kachat(rel):
    d = os.environ.get('FOTO_PAPKA'); b = rel.split('/')[-1]
    if d: p = Path(d) / b; return p if p.exists() else None
    p = Path(tempfile.gettempdir()) / ('pin_' + b)
    subprocess.run(['rclone', 'copyto', REMOTE + (rel if rel.startswith('Цены/') else 'Фото/' + rel), str(p)], check=True, timeout=120)
    return p

def lico(im):
    """Лицо в кадре. Проверить нечем (нет opencv 4.10) — считаем, что есть: чужих людей без спроса не публикуем"""
    try:
        import cv2, numpy as np
        g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY); k = 1200 / max(g.shape); g = cv2.resize(g, None, fx=k, fy=k)
        for x in ('haarcascade_frontalface_default.xml', 'haarcascade_profileface.xml'):
            if len(cv2.CascadeClassifier(cv2.data.haarcascades + x).detectMultiScale(g, 1.1, 9, minSize=(34, 34))): return True
        return False
    except Exception: return True

def ocenka(im, t=''):
    """Светлое, сочное, не размытое. 0 — не годится"""
    s = im.copy(); s.thumbnail((400, 400)); h, sat, v = s.convert('HSV').split()
    sv, na, r = ImageStat.Stat(v).mean[0], ImageStat.Stat(sat).mean[0], ImageStat.Stat(s.convert('L')).stddev[0]
    if min(im.size) < 900 or r < 28 or (sv < 105 and t not in ('noch', 'fallas')): return 0
    return round(min(sv, 185) / 185 + min(na, 70) / 100 + min(r, 70) / 70, 3)

def vybrat(t, pin, papka):
    """Лучшее неиспользованное фото темы: сначала архив, нет подходящего — запасное из pin_src, реже всего бывшее"""
    luch = None
    for rel in kandidaty(t, pin):
        try:
            p = _kachat(rel)
            if not p: continue
            im = ImageOps.exif_transpose(Image.open(p)).convert('RGB'); o = ocenka(im, t)
            if o and (luch is None or o > luch[0]) and not lico(im): luch = (o, rel, p)
        except Exception as e: print('фото не взялось:', type(e).__name__)
    if luch:
        USED[luch[1].split('/')[-1]] = pin; return luch[2]
    zap = TEMY[t][2]; raz = lambda x: sum(1 for k in USED if k.split('#')[0] == x)
    x = min(zap, key=lambda x: (raz(x), hashlib.md5((pin + x).encode()).hexdigest()))
    USED[f'{x}#{raz(x) + 1}'] = pin
    return Path(papka) / x
