#!/usr/bin/env python3
# Канал «Испания: экономика и цены | Kalmykov Group» (t.me/ispaniya_ekonomika), решение Евгения 28.11.2026.
# Задача Claude «Экономика Испании: посты в канал» кладёт посты в ekonomika/vhod/*.txt (формат — ekonomika/README.md).
# Этот скрипт (его запускает .github/workflows/ekonomika.yml):
#   - новые файлы из ekonomika/vhod → очередь sait/ekonomika/_data.json
#   - к каждому посту своё фото из «Брокер/Посты/Фото» (скачано в папку из аргумента), обрезка 16:9 → sait/ekonomika/img/<slug>.jpg
# Публикует в канал по одному посту с перерывом sait/functions/tg/econ-sync.js (вызов из novosti-sait.yml каждые 20 минут).
import json, re, sys, random, datetime, zoneinfo, subprocess
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
VHOD = ROOT / 'ekonomika' / 'vhod'
OUT = ROOT / 'sait' / 'ekonomika'
DATA = OUT / '_data.json'
USED = OUT / '_foto_used.json'
TZ = zoneinfo.ZoneInfo('Europe/Madrid')
TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
  ['a','b','v','g','d','e','e','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','h','ts','ch','sh','sch','','y','','e','yu','ya']))


def slugify(s):
    s = ''.join(TR.get(c, c) for c in s.lower())
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:60].strip('-') or 'post'


def parse(text):
    """Шапка из строк «@ключ: значение», потом заголовок, потом абзацы.
    23.12.2026: @тизер бывает в 2 строки. Раньше вторая строка становилась заголовком, а «@фото-тема» попадала в текст поста.
    Теперь шапка — всё до последней строки «@…», строка без @ внутри неё продолжает предыдущий ключ"""
    lines = [l.rstrip() for l in text.replace('\r\n', '\n').replace('\ufeff', '').split('\n')]
    marks = [n for n, l in enumerate(lines) if re.match(r'@[\w-]+\s*:', l)]
    i = marks[-1] + 1 if marks else 0
    meta, key = {}, None
    for l in lines[:i]:
        m = re.match(r'@([\w-]+)\s*:(.*)$', l)
        if m:
            key = m.group(1).strip().lower()
            meta[key] = m.group(2).strip()
        elif l.strip() and key:
            meta[key] = (meta[key] + ' ' + l.strip()).strip()
    # @тизер стоит последним и сам в 2 строки: продолжение идёт вплотную, а дальше через пустую строку заголовок и текст
    if key == 'тизер' and i < len(lines) and lines[i].strip():
        j = i
        while j < len(lines) and lines[j].strip():
            j += 1
        if len([1 for blok in re.split(r'\n\s*\n', '\n'.join(lines[j:])) if blok.strip()]) >= 2 and len(lines[j + 1].strip()) <= 95:
            meta[key] = ' '.join([meta[key]] + [l.strip() for l in lines[i:j]]).strip()
            i = j
    body = lines[i:]
    while body and not body[0].strip():
        body.pop(0)
    title = re.sub(r'(?<!\.)\.$', '', body[0].strip()) if body else ''
    paras, cur = [], []
    for l in body[1:]:
        if l.strip():
            cur.append(l.strip())
        elif cur:
            paras.append(' '.join(cur)); cur = []
    if cur:
        paras.append(' '.join(cur))
    return meta, title, paras


REMOTE = 'montazh:Брокер/Посты/Фото/'
# 23.12.2026: фото магазинов и ценников живут в «Посты/Цены/<месяц>/<магазин>»; в списке у них путь «Цены/…»
def _put(rel): return ('montazh:Брокер/Посты/' if rel.startswith('Цены/') else REMOTE) + rel

# 01.12.2026, Евгений: к посту «Свет 1 декабря» ушло случайное фото — мясо на харьковском рынке. «Ставь нормальные фотки:
# домик какой-то, вид Валенсии». Теперь фото выбирается ПО ТЕМЕ поста из разметки «_темы фото.json», а не случайно.
# Порядок: «@фото: имя.jpg» → «@фото-тема: дом, город» → тема по словам текста → спокойный вид Валенсии (дома, улицы, море).
TAGS_REMOTE = REMOTE + '_темы фото.json'
# никогда не берём: еда, рынок, люди крупным планом, архив (Харьков, Египет), протесты, праздники, реклама и т.п.
# 28.12.2026, Евгений: в канал ушло фото его сына. Семья и лица крупно — никогда, даже если имя файла указано в посте («@фото: …»)
SEMYA = {'Максим', 'семья'}
BAN = SEMYA | {'лицо человека', 'не публиковать', 'дубль кадра', 'архив', 'украина', 'харьков', 'египет', 'турция', 'греция', 'чехия', 'франция',
       'дьяковцы', 'война', 'еда', 'мясо', 'рыба', 'морепродукты', 'фрукты', 'напитки', 'рынок', 'центральный рынок',
       'шашлык', 'кухня', 'кафе', 'кофе', 'дети', 'я', 'протест', 'палатки', 'полиция', 'каннабис', 'салон красоты',
       'парикмахерская', 'здоровье', 'аптека', 'мусор', 'хэллоуин', 'балиса', 'обменка', 'реклама', 'табличка',
       'толпа', 'праздник', 'фиесты', 'парад', 'концерт', 'традиции', 'рождество', 'украшения', 'чёрная пятница',
       'одежда', 'бассейн', 'отель', 'документы'}
# спокойный вид Валенсии — запасной вариант и основа для «дом/свет/ипотека»
NICE = {'город', 'улица', 'валенсия', 'архитектура', 'дом', 'жильё', 'недвижимость', 'площадь', 'парк', 'море',
        'пальмы', 'закат', 'небо', 'набережная', 'деревья', 'испания', 'история'}
# тема поста по словам → какие теги фото подходят (магазин/цены — только для постов про магазины и продукты)
TOPICS = [
    (('свет', 'электр', 'квт', 'газ', 'отоплен', 'энерг', 'pvpc', 'счёт', 'счет'), {'дом', 'жильё', 'город', 'улица', 'вечер', 'ночь'}),
    (('ипотек', 'euribor', 'евribor', 'жиль', 'квартир', 'аренд', 'дом', 'недвиж', 'новострой'), {'дом', 'жильё', 'недвижимость', 'город', 'улица'}),
    (('бензин', 'дизел', 'топлив', 'заправк', 'машин', 'авто', 'дорог', 'транспорт', 'автобус', 'поезд', 'renfe'), {'транспорт', 'авто', 'машина', 'автобус'}),
    (('магазин', 'супермаркет', 'продукт', 'корзин', 'меркадон', 'mercadona', 'инфляц', 'цены на'), {'магазин', 'покупки', 'цены', 'Меркадона'}),
    (('пенси', 'зарплат', 'налог', 'ндс', 'iva', 'irpf', 'больничн', 'пособи', 'минималк', 'бюджет', 'ввп', 'дефицит', 'безработ'),
     {'город', 'архитектура', 'история', 'площадь', 'госучреждение', 'валенсия'}),
    (('туризм', 'турист', 'отпуск', 'отдых', 'пляж', 'море', 'самолёт', 'самолет', 'аэропорт', 'перелёт'), {'море', 'пляж', 'набережная', 'пальмы', 'путешествия'}),
]
# эти теги допустимы только к своей теме (иначе фото «Меркадона» не уйдёт к посту про пенсии)
ONLY_OWN = {'магазин', 'покупки', 'цены', 'Меркадона', 'техника', 'электроника', 'транспорт', 'авто', 'машина', 'автобус',
            'пляж', 'путешествия', 'госучреждение'}
# 26.12.2026: к посту про свет встал ночной велосипед со снятым колесом. Такие кадры — только к новостям про это же
PLOHIE = {'кража велосипеда', 'бездомные', 'пожар', 'граффити'}
# Авторы пишут «дома», «улицы города», «площади», а метки у фото «дом», «улица», «площадь». Раньше такая просьба просто терялась
SLOVA = {'дома': 'дом', 'домов': 'дом', 'улицы': 'улица', 'города': 'город', 'площади': 'площадь', 'дороги': 'дорога', 'магазина': 'магазин',
         'вечером': 'вечер', 'вечерние': 'вечер', 'вечерняя': 'вечер', 'жилые': 'жильё', 'кварталы': 'дом'}


def _metki(tema):
    """«дома, улицы города» → {'дома', 'дом', 'улицы города', 'улица', 'город'}"""
    out = set()
    for t in re.split(r'[,;]', tema):
        if t := t.strip():
            out |= {t} | {SLOVA[w] for w in t.lower().split() if w in SLOVA}
    return out


def _load_tags():
    tmp = Path('/tmp/ek_tags.json')
    try:
        subprocess.run(['rclone', 'copyto', TAGS_REMOTE, str(tmp)], check=True, timeout=120)
        return json.loads(tmp.read_text('utf-8'))
    except Exception as e:
        print(f'::warning::разметка фото не скачалась: {e}')
        return {}


# 23.12.2026, Евгений: фото роскона было в архиве, но робот его не взял (теги «праздник» и «рождество» под запретом).
# Предмет из заголовка поста прямо стоит в тегах фото — берём такое фото первым
OBSHIE = {'люди', 'день', 'ночь', 'вечер', 'работа', 'вода', 'вход', 'скидка', 'скидки', 'природа', 'традиции', 'супермаркет', 'запрет', 'аренда'}


def _tochno(tegi, title):
    slova = re.findall(r'\w+', title.lower().replace('ё', 'е'))
    return {x for x in tegi - BAN - NICE - ONLY_OWN - OBSHIE if len(x) >= 5 and any(w.startswith(x.lower().replace('ё', 'е')) for w in slova)}


def _wanted(meta, title, paras):
    if meta.get('фото-тема'):
        return _metki(meta['фото-тема']), 'по @фото-тема'
    low = (title + ' ' + ' '.join(paras)).lower().replace('ё', 'е')
    best, hits = set(), 0
    for stems, tags in TOPICS:
        n = sum(low.count(st.replace('ё', 'е')) for st in stems)
        if n > hits:
            best, hits = tags, n
    return best, ('по словам текста' if best else 'вид Валенсии')


def pick_photo(listing, used, meta=None, title='', paras=()):
    """listing — список (rclone lsf) «Фото» и «Фото/использованные». Фото по теме поста, без еды, рынков и архива"""
    meta = meta or {}
    names = [l.strip() for l in Path(listing).read_text('utf-8').splitlines()
             if l.strip().lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
    tags = _load_tags()
    names = [n for n in names if not set(tags.get(n.split('/')[-1], [])) & SEMYA]
    if meta.get('фото'):
        exact = [n for n in names if n.split('/')[-1] == meta['фото']]
        if exact:
            rel = exact[0]
            tmp = Path('/tmp/ek_src' + Path(rel).suffix.lower())
            subprocess.run(['rclone', 'copyto', _put(rel), str(tmp)], check=True, timeout=180)
            print(f'::notice::фото {rel} — указано в посте')
            return rel, tmp
    wanted, how = _wanted(meta, title, paras)
    # 23.12.2026: к роскону встала ночная улица, хотя автор просил «еда, выпечка, магазин». Просят еду — фото магазина с едой можно (мясо, рыба, рынок и люди по-прежнему нет)
    ban = BAN - {'еда'} if wanted & {'еда', 'выпечка', 'хлеб'} else BAN
    if re.search(r'\b(краж|украл|украд|вор(ы|ов|ам)?\b)', title.lower()):
        wanted = wanted | {'кража велосипеда'}
    scored = []
    for n in names:
        t = set(tags.get(n.split('/')[-1], []))
        if (t & PLOHIE) - wanted:
            continue
        tochno = _tochno(t, title)
        if tochno and not t & (BAN - {'еда', 'праздник', 'рождество', 'традиции'}):
            scored.append((20, n, t))
            continue
        if not t or t & ban:
            continue                      # без разметки и «запрещённые» не берём никогда
        foreign = (t & ONLY_OWN) - wanted
        if foreign:
            continue                      # магазин/транспорт/пляж — только к своей теме
        hit = len(t & wanted)
        nice = len(t & NICE)
        if wanted and hit == 0 and not (t & NICE):
            continue
        scored.append((hit * 3 + min(nice, 3), n, t))
    if not scored:
        print('::warning::подходящего фото нет — пост без своего фото (econ-sync поставит общую картинку)')
        return None
    fresh = [x for x in scored if x[1].split('/')[-1] not in used]
    pool = fresh or scored
    top = max(x[0] for x in pool)
    cand = [x for x in pool if x[0] >= top - 1]   # лучшие по теме, среди них случайное — чтобы не повторяться
    sc, rel, t = random.choice(cand)
    print(f'::notice::фото {rel} [{", ".join(sorted(t))}] ← {how} ({", ".join(sorted(wanted)) or "—"})')
    tmp = Path('/tmp/ek_src' + Path(rel).suffix.lower())
    subprocess.run(['rclone', 'copyto', _put(rel), str(tmp)], check=True, timeout=180)
    return rel, tmp


def wide(src, dst):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    w, h = im.size
    if w / h > 16 / 9:
        nw = int(h * 16 / 9); l = (w - nw) // 2; im = im.crop((l, 0, l + nw, h))
    else:
        nh = int(w * 9 / 16); t = (h - nh) // 2; im = im.crop((0, t, w, t + nh))
    im = im.resize((1280, 720), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, 'JPEG', quality=86)


def main():
    foto_dir = sys.argv[1] if len(sys.argv) > 1 else ''  # файл со списком фото
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATA.read_text('utf-8')) if DATA.exists() else []
    used = json.loads(USED.read_text('utf-8')) if USED.exists() else []
    have = {it['file'] for it in data}
    now = datetime.datetime.now(TZ)
    added = []
    for f in sorted(VHOD.glob('*.txt')):
        if f.name in have:
            continue
        meta, title, paras = parse(f.read_text('utf-8'))
        if not title or not paras:
            print(f'::warning::пустой пост {f.name}'); continue
        if title.startswith('@') or any(p.startswith('@') for p in paras):  # 23.12.2026: служебная строка в тексте — не выпускаем
            print(f'::error::в тексте поста служебная строка «@…», не выпускаю: {f.name}'); continue
        slug = now.strftime('%Y%m%d') + '-' + slugify(title)
        if any(it['slug'] == slug for it in data):
            slug += '-' + now.strftime('%H%M')
        img = ''
        ph = None
        try:
            got = pick_photo(foto_dir, used, meta, title, paras) if foto_dir else None
            if got:
                ph = got[0].split('/')[-1]
                wide(got[1], OUT / 'img' / f'{slug}.jpg')
                img = f'ekonomika/img/{slug}.jpg'
                used.append(ph)
        except Exception as e:
            print(f'::warning::фото: {e}')
        data.append({
            'file': f.name, 'slug': slug, 'title': title, 'paras': paras,
            'emo': meta.get('значок', '💶'),
            'srochno': meta.get('срочно', '').lower() in ('да', 'yes', '1'),
            'news': meta.get('в_новости', '').lower() in ('да', 'yes', '1'),
            'teaser': meta.get('тизер', ''),
            'ad': meta.get('реклама', ''),
            'img': img, 'photo': ph or '',
            'added': now.isoformat(timespec='minutes'),
        })
        added.append(f'{f.name} → {slug} (фото: {ph or "нет"})')
    data = data[-200:]
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1), 'utf-8')
    USED.write_text(json.dumps(used[-400:], ensure_ascii=False, indent=0), 'utf-8')
    for a in added:
        print(f'::notice::в очереди: {a}')
    if not added:
        print('::notice::новых постов нет')


if __name__ == '__main__':
    main()
