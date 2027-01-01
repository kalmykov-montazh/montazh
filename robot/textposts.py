# Текстовые посты Facebook: 1 коротыш (цветной фон) утром + 1 короткий пост с фото днём + 1 длинный (с фото) ночью, сразу в 9 групп.
# С 25.10.2026: второй коротыш заменён постом с фото (папка «Фото-посты»); после выхода коротыш и фото-пост
# копируются заданием в «Посты!\Соцсети» (Threads; коротыш ещё в X и Bluesky). Новости («000 …») копирует новостная задача сама.
# Решения Евгения 15.10.2026 — файл проекта «Публикатор — коротыши и длинные посты (решения)».
#
# Папки: «Монтаж!\Посты!\Коротыши», «Длинные», «Фото», «Опубликовано», служебное — «Посты!\_служебное».
# Файл поста — .txt. Необязательные первые строки:
#   @тема: испания | новости | общая | юмор   (иначе «общая»; файл «000 …» — всегда «новости»)
#   @регион: тенериф, канар   (12.11.2026: группы с этими словами в названии — первыми)
#   Тематика групп (решение Евгения 27.10.2026): у каждой группы «жанр» — испания / юмор / мудрость /
#   интересное / эмиграция. Новости и испанские темы НЕ идут в юмор; юмор — только в юмор и общие.
#   @фото: имя.jpg         (длинные и фото-посты; иначе фото подбирается по теме текста — см. «фото по смыслу»)
#   @фото-тема: еда, дом   (необязательно: подсказка темы фото, теги из «Фото\_темы фото.json»)
#   @реклама: tefal | Сковородки для рыбы здесь   (18.12.2026, необязательно: своя реклама первым комментарием; «нет» — только канал)
#   @threads+:             (31.10.2026, необязательно, в любом месте текста) всё после — только для Threads,
#                          вставляется перед последним абзацем; Facebook-текст держим 300–400 знаков
#   Фото в Facebook: вертикаль выше 4:5 режется по центру до 4:5 (копия в «Робот\_tmp_фото»), см. photo_4x5
# Публикуем СРАЗУ, не отложкой: в отложке Facebook выключает «Поделиться в группах».
import json, random, re, shutil, datetime, time
from pathlib import Path
from common import ROOT, QUEUE, LOG, log, pause, human_click, human_type, warm_up, fb_clean, fb_note_comment

POSTS = ROOT / 'Брокер' / 'Посты'
SHORT, LONG, PHOTO, DONE = POSTS / 'Коротыши', POSTS / 'Длинные', POSTS / 'Фото', POSTS / 'Опубликовано'
# 23.12.2026 (Евгений: «чтобы робот не брал какое-нибудь мясо и не прицеплял непонятно куда»): фото магазинов, ценников
# и заправок живут в «Посты\Цены\<месяц>\<магазин>», в «Фото» их больше нет. Робот берёт оттуда снимок, только если он
# назван в посте («@фото: имя») или первое слово «@фото-тема» про магазин. Копия до правки — textposts.py.bak-2312ceny
PRICES = POSTS / 'Цены'
PRICE_HINTS = {'магазин', 'супермаркет', 'цены', 'ценник', 'меркадона', 'консум', 'lidl', 'продукты', 'рыба', 'морепродукты',
               'креветки', 'хамон', 'мясо', 'курица', 'масло', 'оливковое масло', 'молоко', 'яйца', 'фрукты', 'овощи', 'хлеб',
               'роскон', 'бензин', 'заправка', 'специи', 'напитки', 'скидка'}
PHOTOPOST = POSTS / 'Фото-посты'          # короткие посты с фото (2–4 строки), слот днём
SOCIAL = POSTS / 'Соцсети'               # задания для Threads / X / Bluesky (их отправляет blotato.py)
# УТРЕННЯЯ НОВОСТЬ (решение Евгения 10.11.2026 00:45, файл «FB — решения 10.11.2026»): с 11.11 слот коротыша
# заменён постом-новостью с фото, 11:10–12:10, не ближе 45 мин к рилсу. Текст — «Посты\Новости утро\000 ….txt»
# (кладёт задача «FB: утренняя новость»); пусто — берём из «Фото-посты»; и там пусто — ПРОПУСК.
# Коротыши не удалены, просто больше не публикуются. Копия до правки — textposts.py.bak-1011.
NEWS_AM = POSTS / 'Новости утро'
NEWS_FROM = datetime.date(2026, 11, 11)
NEWS_GAP = 45                             # минут минимум от рилса
# 4 НОВОСТИ В ДЕНЬ (решение Евгения 11.11.2026 22:39, план «1000 $ с монетизации Facebook»): с 12.11 фото-пост
# убран. Слот 1 (14:50–15:40) — «news_day» из «Новости день», новый слот 3 (17:50–19:40) — «news_evening» из
# «Новости вечер». Публикация как у утренней новости. Пустая папка — ПРОПУСК, фото-пост НЕ подставляется
# (и у утренней тоже). Между текстами ≥ 2 ч (окна так стоят), от рилса ≥ 45 мин. Копия до правки — *.bak-1111.
NEWS_DAY = POSTS / 'Новости день'
NEWS_EVE = POSTS / 'Новости вечер'
NEWS4_FROM = datetime.date(2026, 11, 12)
NEWS_KINDS = ('news', 'news_day', 'news_evening')
# 14.11.2026 (решение Евгения 16:10): украинская версия новости — файл с ТЕМ ЖЕ именем в «Посты\Новости UA».
# Есть файл — украинские группы (поле «язык»: «ua» в реестре) получают украинский текст отдельным постом с шапкой
# (до UA_LIMIT групп), а из русской раскидки эти группы убираются. Нет файла — всё как раньше. Копия до правки — textposts.py.bak-1411ua
NEWS_UA = POSTS / 'Новости UA'
UA_LIMIT = 6                               # первая группа + 5 добавленных
UA_NAME_RE = r'україн|[іїєґІЇЄҐ]'
UA_NOT_RE = r'[ыэъё]|украинц|новост|обьяв|объяв'
FOLDERS = {'short': SHORT, 'long': LONG, 'photo': PHOTOPOST, 'news': NEWS_AM, 'news_day': NEWS_DAY, 'news_evening': NEWS_EVE}
FOLDER_NAMES = {'short': 'Коротыши', 'long': 'Длинные', 'photo': 'Фото-посты', 'news': 'Новости утро',
                'news_day': 'Новости день', 'news_evening': 'Новости вечер'}
# куда копировать после выхода в Facebook (решение Евгения 25.10.2026)
# 01.01.2027 (решение Евгения): всё, что выходит в Facebook, идёт выжимкой во все три текстовые сети, ночной длинный тоже
CROSS = {k: ['threads', 'twitter', 'bluesky'] for k in ('short', 'photo', 'long', 'news', 'news_day', 'news_evening')}
USED_PHOTO = PHOTO / 'использованные'
SYS = POSTS / '_служебное'
GROUPS = SYS / 'группы.json'
DAYPLAN = SYS / 'план дней.json'

# фото-пост 14:50–15:40 с 26.10.2026 — ролики теперь 8:15/10:45/13:30/16:30
# окна времени: (вид, начало, конец) — время внутри окна каждый день случайное
WINDOWS = [('short', '09:10', '10:00'), ('photo', '14:50', '15:40'), ('long', '22:30', '25:30')]
NEWS_WINDOWS = [('news', '11:10', '12:10'), ('photo', '14:50', '15:40'), ('long', '22:30', '25:30')]
# с 12.11: номера слотов 0/1/2 прежние (чтобы не задвоить уже созданные), вечерняя новость — слот 3
NEWS4_WINDOWS = [('news', '11:10', '12:10'), ('news_day', '14:50', '15:40'), ('long', '22:30', '25:30'),
                 ('news_evening', '17:50', '19:40')]
# ВАРИАНТ Б (решение Евгения 18.11.2026 00:31, файл «FB — сильные ночные посты…»): с 18.11 два сильных поста
# уходят из дня в вечер и ночь. Слот 1 «news_day» (папка «Новости день», посты «С-…») — 21:30–22:30,
# слот 2 «long» (папка «Длинные», «002-…») — 01:30–02:45. Новости остаются утром и вечером. Через неделю (~25.11) — разбор.
# Уже созданные задания на новые дни переносятся сами (_move_strong_jobs). Копия до правки — textposts.py.bak-1811b
STRONG_FROM = datetime.date(2026, 11, 18)
STRONG_WINDOWS = [('news', '11:10', '12:10'), ('news_day', '21:30', '22:30'), ('long', '25:30', '26:45'),
                  ('news_evening', '17:50', '19:40')]
# 24.11.2026 15:09, «да» Евгения: с 30.11 третий сильный пост днём 14:30–15:30 (испанский обед), тест на неделю.
# Слот 4, вид «news_day» — берёт следующий «С-…» из той же папки «Новости день». Копия до правки — textposts.py.bak-2411s3
STRONG3_FROM = datetime.date(2026, 11, 25)   # 25.11.2026 01:54–02:15: Евгений — третий сильный с сегодня (было 30.11). Копия до правки — textposts.py.bak-2511s3now
STRONG3_WINDOWS = STRONG_WINDOWS + [('news_day', '14:30', '15:30')]
# 04.12.2026 ~13:05, «да» Евгения (разбор просадки 02–03.12): дневной сильный 14:30–15:30 УБРАН с 04.12.
# Совпало: с 25.11 (третий слот) просмотры дня упали со 115–250 тыс. до 47–110 тыс., хиты месяца все 21:40–01:50.
# Остаются: новость утро, новость вечер, сильный 21:30–22:30, длинный 01:30–02:45. Копия до правки — textposts.py.bak-0412s3off
STRONG3_OFF_FROM = datetime.date(2026, 12, 4)
# 28.12.2026 19:35, «да» Евгения: дневной сильный 14:30–15:30 ВОЗВРАЩАЕТСЯ с 29.12 (слот 4, «С-…» из «Новости день»).
# Новостей в профиль с 29.12 не больше 3 в день (файл «FB — новости: рубрики…»), поэтому всего текстов в день столько же.
# Разбор через неделю, ~05.01.2027. Копия до правки — textposts.py.bak2812s3
STRONG3_ON_FROM = datetime.date(2026, 12, 29)
TEXT_GAP = 120                            # минут минимум между двумя текстами

def _windows(day):
    if day >= STRONG3_ON_FROM or STRONG3_FROM <= day < STRONG3_OFF_FROM:
        return STRONG3_WINDOWS
    if day >= STRONG_FROM:
        return STRONG_WINDOWS
    if day >= NEWS4_FROM:
        return NEWS4_WINDOWS
    return NEWS_WINDOWS if day >= NEWS_FROM else WINDOWS

def _text_minutes(days, ds, skip_slot):
    """Минуты дня, на которые уже стоят другие тексты этого дня (ночной после полуночи — +24 ч)."""
    out = []
    for k, v in days.items():
        if not k.startswith(ds + ' ') or k == f'{ds} {skip_slot}' or v.get('статус') not in ('задание', 'готово'):
            continue
        try:
            h, m = map(int, v['время'].split(':')); x = h * 60 + m
            if v.get('вид') == 'long' and h < 12: x += 24 * 60
            out.append(x)
        except Exception: pass
    return out

def _reel_minutes(ds):
    """Минуты дня, на которые стоят рилсы FB (по «_задания/_план.json»)."""
    out = []
    for v in _jload(QUEUE / '_план.json', {}).values():
        if v.get('platform', 'fb') == 'fb' and v.get('date') == ds and v.get('time') and v.get('status') != 'ошибка':
            try:
                h, m = map(int, v['time'].zfill(5).split(':')); out.append(h * 60 + m)
            except Exception: pass
    return out

def _news_at(day, lo, hi, texts=()):
    """Случайная минута в [lo, hi], не ближе NEWS_GAP минут к рилсам этого дня (и TEXT_GAP к другим текстам);
    нельзя — самая далёкая от рилсов."""
    reels = _reel_minutes(day.isoformat())
    base = datetime.datetime.combine(day, datetime.time(0))
    a = int((lo - base).total_seconds() // 60) + (1 if lo.second else 0)
    b = int((hi - base).total_seconds() // 60)
    cand = list(range(a, b + 1))
    if not cand:
        return lo
    ok = [x for x in cand if all(abs(x - r) >= NEWS_GAP for r in reels) and all(abs(x - t) >= TEXT_GAP for t in texts)]
    if not ok:
        ok = [x for x in cand if all(abs(x - r) >= NEWS_GAP for r in reels)]
    x = random.choice(ok) if ok else max(cand, key=lambda x: min([abs(x - r) for r in reels] or [999]))
    return base + datetime.timedelta(minutes=x)

def _replace_news_jobs(days, now):
    """С 11.11 вместо уже созданного коротыша — новость; новость, которая оказалась ближе 45 мин к рилсу, — новое время."""
    for add in (0, 1):
        day = now.date() + datetime.timedelta(days=add)
        if day < NEWS_FROM:
            continue
        ds = day.isoformat()
        e = days.get(f'{ds} 0')
        if not e or e.get('статус') != 'задание':
            continue
        f_old = None
        for f in QUEUE.glob('*_fbtext_*.json'):
            try: j = json.loads(f.read_text(encoding='utf-8-sig'))
            except Exception: continue
            if j.get('day') == ds and j.get('slot') == 0 and not j.get('retry'):
                f_old, j_old = f, j
        if f_old is None:
            continue
        at_old = datetime.datetime.strptime(j_old['at'], '%Y-%m-%d %H:%M')
        if j_old.get('kind') == 'news':
            if at_old < now + datetime.timedelta(minutes=30):
                continue
            m = at_old.hour * 60 + at_old.minute
            if all(abs(m - r) >= NEWS_GAP for r in _reel_minutes(ds)):
                continue
        _, a, b = NEWS_WINDOWS[0]
        start = datetime.datetime.combine(day, datetime.time(0)) + _td(a)
        end = datetime.datetime.combine(day, datetime.time(0)) + _td(b)
        if end < now + datetime.timedelta(minutes=10):
            continue
        at = _news_at(day, max(start, now + datetime.timedelta(minutes=5)), end)
        job = {'platform': 'fbtext', 'kind': 'news', 'day': ds, 'slot': 0, 'at': f'{at:%Y-%m-%d %H:%M}'}
        (QUEUE / f'{at:%Y-%m-%d_%H%M}_fbtext_news.json').write_text(json.dumps(job, ensure_ascii=False), encoding='utf-8')
        f_old.unlink(missing_ok=True)
        days[f'{ds} 0'] = {'вид': 'news', 'время': f'{at:%H:%M}', 'статус': 'задание'}
        log(f"РАСКЛАДКА текст news {at:%Y-%m-%d %H:%M} (вместо {j_old.get('kind')} {at_old:%H:%M})")

def _replace_photo_jobs(days, now):
    """11.11.2026: уже созданный фото-пост (слот 1) на 12.11 и дальше — заменить дневной новостью «news_day»."""
    for add in (0, 1, 2):
        day = now.date() + datetime.timedelta(days=add)
        if day < NEWS4_FROM:
            continue
        ds = day.isoformat()
        e = days.get(f'{ds} 1')
        if not e or e.get('вид') != 'photo' or e.get('статус') != 'задание':
            continue
        for f in QUEUE.glob('*_fbtext_*.json'):
            try: j = json.loads(f.read_text(encoding='utf-8-sig'))
            except Exception: continue
            if j.get('day') == ds and j.get('slot') == 1 and j.get('kind') == 'photo':
                f.unlink(missing_ok=True)
        _, a, b = NEWS4_WINDOWS[1]
        start = datetime.datetime.combine(day, datetime.time(0)) + _td(a)
        end = datetime.datetime.combine(day, datetime.time(0)) + _td(b)
        if end < now + datetime.timedelta(minutes=10):
            days[f'{ds} 1'] = {'вид': 'news_day', 'время': e.get('время', ''), 'статус': 'отменён (фото-пост убран)'}
            continue
        at = _news_at(day, max(start, now + datetime.timedelta(minutes=5)), end, _text_minutes(days, ds, 1))
        job = {'platform': 'fbtext', 'kind': 'news_day', 'day': ds, 'slot': 1, 'at': f'{at:%Y-%m-%d %H:%M}'}
        (QUEUE / f'{at:%Y-%m-%d_%H%M}_fbtext_news_day.json').write_text(json.dumps(job, ensure_ascii=False), encoding='utf-8')
        days[f'{ds} 1'] = {'вид': 'news_day', 'время': f'{at:%H:%M}', 'статус': 'задание'}
        log(f"РАСКЛАДКА текст news_day {at:%Y-%m-%d %H:%M} (вместо фото-поста {e.get('время', '')})")

def _drop_strong3_jobs(days, now):
    """04.12.2026: с STRONG3_OFF_FROM дневного сильного (слот 4) нет — снять уже созданные задания слота 4."""
    for f in list(QUEUE.glob('*_fbtext_*.json')):
        try: j = json.loads(f.read_text(encoding='utf-8-sig'))
        except Exception: continue
        if j.get('slot') != 4:
            continue
        try: day = datetime.date.fromisoformat(j['day'])
        except Exception: continue
        if day < STRONG3_OFF_FROM or day >= STRONG3_ON_FROM:
            continue
        key = f"{j['day']} 4"
        if days.get(key, {}).get('статус') not in (None, 'задание'):
            continue
        f.unlink(missing_ok=True)
        days.pop(key, None)
        log(f"ДНЕВНОЙ СИЛЬНЫЙ УБРАН: снял {j.get('kind')} {j['at']} (слот 4, день {j['day']})")

def _move_strong_jobs(days, now):
    """18.11.2026, вариант Б: уже созданные задания слотов 1 и 2 с 18.11, стоящие вне новых окон, — снять,
    plan() сразу поставит их заново в новое окно."""
    for f in list(QUEUE.glob('*_fbtext_*.json')):
        try: j = json.loads(f.read_text(encoding='utf-8-sig'))
        except Exception: continue
        if j.get('retry') or j.get('slot') not in (1, 2):
            continue
        try: day = datetime.date.fromisoformat(j['day'])
        except Exception: continue
        if day < STRONG_FROM:
            continue
        key = f"{j['day']} {j['slot']}"
        if days.get(key, {}).get('статус') not in (None, 'задание'):
            continue
        kind, a, b = STRONG_WINDOWS[j['slot']]
        start = datetime.datetime.combine(day, datetime.time(0)) + _td(a)
        end = datetime.datetime.combine(day, datetime.time(0)) + _td(b)
        at = datetime.datetime.strptime(j['at'], '%Y-%m-%d %H:%M')
        if start <= at <= end and j.get('kind') == kind:
            continue
        f.unlink(missing_ok=True)
        days.pop(key, None)
        log(f"ВАРИАНТ Б: снял {j.get('kind')} {j['at']} (слот {j['slot']}, день {j['day']}) — поставлю в {a}–{b}")

LATE_MIN = 90                       # опоздали больше чем на 90 минут (компьютер был выключен) — пропускаем
COOLDOWN = {'испания': 4, 'общая': 1}   # через сколько дней группу можно взять снова (07.12.2026: испанские и украинские — 4 дня, строго; было 5 с 01.12)
PROVEN, MEDIUM, TESTS = 5, 1, 3   # решение Евгения 25.10.2026: 5 сильных + 1 средняя + 3 на тест (темы «общая», «юмор»)
# 01.12.2026, Евгений: ускоренный тест групп — посты про Испанию 2 сильные + 2 средние + 5 тестовых,
# украинская версия (6 групп) — 2 + 1 + 3. Временно, пока не пройдём все живые испанские группы.
MIX = {'новости': (2, 2, 4, 1), 'испания': (2, 2, 4, 1)}   # 26.12.2026, Евгений («да»): 2 сильные + 2 средние + 4 малые + 1 тестовая. Малая — бывшая слабая с медианой 50–300. Копия до правки — textposts.py.bak-2612
_MIX_OLD_2112 = {'новости': (3, 3, 3), 'испания': (3, 3, 3)}   # 21.12.2026, Евгений («если нужно включать, то включай»): тест почти пройден — 3 сильные + 3 средние + 3 тестовые. Копия до правки — textposts.py.bak-2112
MIX_UA = (1, 1, 3, 1)                 # 26.12.2026, Евгений: украинская версия — 1 сильная + 1 средняя + 3 малые + 1 тестовая (было 2 + 1 + 3)
SPAIN_MIN_COOLDOWN = 4               # 07.12.2026, Евгений: испанская (и украинская) группа — не чаще раза в 4 дня, без послаблений (было 5)
# фоны-картинки из «Настройки фона» (Евгению нравятся не однотонные, а «небо/море»-подобные):
# по порядку в окне «Выбор фона»: 0–21 «Декоративные», 22–29 «Градиентные», дальше «Сплошные» — их не берём.
# Без сердечек и конфетти (16–19).
BG_PICK = list(range(0, 16)) + [20, 21] + list(range(22, 30))
PHOTO_EXT = ('.jpg', '.jpeg', '.png', '.webp')

def _jload(p, default):
    try: return json.loads(p.read_text(encoding='utf-8'))
    except Exception: return default

def _jsave(p, data):
    SYS.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    tmp.replace(p)

# ---------- раскладка по дням ----------
def plan():
    """Создаёт задания на сегодня и завтра. Окно, которое уже прошло, не создаём."""
    try: move_to_trash()                       # 09.11.2026: фото из «_на удаление.txt» — в «Брокер\\На удаление»
    except Exception as e: log(f"на удаление: ошибка {str(e)[:150]}")
    try: move_any_to_trash()                   # 09.11.2026: любые файлы из «Общее\\Робот\\_на удаление (любые).txt»
    except Exception as e: log(f"на удаление (любые): ошибка {str(e)[:150]}")
    for d in (SHORT, LONG, PHOTO, PHOTOPOST, NEWS_AM, NEWS_DAY, NEWS_EVE, NEWS_UA, DONE, SYS, REPEAT):
        d.mkdir(parents=True, exist_ok=True)
    days = _jload(DAYPLAN, {})
    now = datetime.datetime.now()
    try: _replace_news_jobs(days, now)          # 10.11.2026: с 11.11 коротыш → утренняя новость
    except Exception as e: log(f"ОШИБКА утренняя новость: раскладка ({str(e)[:150]})")
    try: _replace_photo_jobs(days, now)         # 11.11.2026: с 12.11 фото-пост → дневная новость
    except Exception as e: log(f"ОШИБКА дневная новость: раскладка ({str(e)[:150]})")
    try: _move_strong_jobs(days, now)           # 18.11.2026: вариант Б — сильные посты вечером и ночью
    except Exception as e: log(f"ОШИБКА вариант Б: перенос ({str(e)[:150]})")
    try: _drop_strong3_jobs(days, now)          # 04.12.2026: дневной сильный 14:30 убран
    except Exception as e: log(f"ОШИБКА снятие дневного сильного ({str(e)[:150]})")
    for add in (0, 1):
        day = now.date() + datetime.timedelta(days=add)
        ds = day.isoformat()
        for i, (kind, a, b) in enumerate(_windows(day)):
            key = f'{ds} {i}'
            if key in days:
                continue
            start = datetime.datetime.combine(day, datetime.time(0)) + _td(a)
            end = datetime.datetime.combine(day, datetime.time(0)) + _td(b)
            if end < now:
                continue
            lo = max(start, now + datetime.timedelta(minutes=5))
            at = lo + datetime.timedelta(seconds=random.randint(0, max(0, int((end - lo).total_seconds()))))
            if kind in NEWS_KINDS:
                at = _news_at(day, lo, end, _text_minutes(days, ds, i))
            job = {'platform': 'fbtext', 'kind': kind, 'day': ds, 'slot': i, 'at': f'{at:%Y-%m-%d %H:%M}'}
            (QUEUE / f'{at:%Y-%m-%d_%H%M}_fbtext_{kind}.json').write_text(json.dumps(job, ensure_ascii=False), encoding='utf-8')
            days[key] = {'вид': kind, 'время': f'{at:%H:%M}', 'статус': 'задание'}
            log(f'РАСКЛАДКА текст {kind} {at:%Y-%m-%d %H:%M}')
    cutoff = (now.date() - datetime.timedelta(days=30)).isoformat()
    _jsave(DAYPLAN, {k: v for k, v in days.items() if k >= cutoff})

def _td(hhmm):
    h, m = map(int, hhmm.split(':'))
    return datetime.timedelta(hours=h, minutes=m)

def due(j):
    """None — ещё рано; True — пора; False — сильно опоздали, пропускаем."""
    at = datetime.datetime.strptime(j['at'], '%Y-%m-%d %H:%M')
    now = datetime.datetime.now()
    if now < at:
        return None
    if j.get('kind') == 'news_evening' and _otel_rano(at, now):
        return None
    return (now - at).total_seconds() <= LATE_MIN * 60

# 31.12.2026 (решение Евгения): пост «00 Отель…» выходит не раньше чем через час после другого поста или ролика в профиле.
# 29.12 он вышел через 23 минуты после срочной новости и собрал мало. Ждём не дольше 70 минут, иначе due() сочтёт его опоздавшим
OTEL_PAUZA, OTEL_ZHDAT = 60, 70
_VYSHLO = re.compile(r'^(\d{4}-\d\d-\d\d \d\d:\d\d) (?:ГОТОВО (?:fb|лонг) |СРОЧНО: профиль опубликован|ТЕКСТ (?!.*\(срочно\)))')

def _posledniy_post(text):
    t = [m.group(1) for m in map(_VYSHLO.match, text.splitlines()[-300:]) if m]
    return datetime.datetime.strptime(max(t), '%Y-%m-%d %H:%M') if t else None

def _otel_rano(at, now):
    try:
        f = _next_text('news_evening')
        if not f or not f.stem.startswith('00 Отель') or (now - at).total_seconds() >= OTEL_ZHDAT * 60:
            return False
        last = _posledniy_post(LOG.read_text(encoding='utf-8-sig', errors='replace'))
        if last and 0 <= (now - last).total_seconds() < OTEL_PAUZA * 60:
            log(f'отель ждёт: другой пост вышел в {last:%H:%M}, нужен час паузы')
            return True
    except Exception as e:
        log(f'отель: паузу не проверил ({str(e)[:100]}), публикую как обычно')
    return False

def mark(j, status):
    days = _jload(DAYPLAN, {})
    e = days.setdefault(f"{j['day']} {j['slot']}", {'вид': j['kind']})
    e['статус'] = status
    _jsave(DAYPLAN, days)

# ---------- тексты и фото ----------
# 21.12.2026 (Евгений: «публикуй по одному в неделю… запускай»): повторы залетевших постов — папка «Посты\\Повторы»,
# имя файла начинается с даты выхода: «2026-12-30 ХИТ Друзья.txt». В этот день вечерний сильный слот (news_day, 21:30–22:30)
# берёт повтор первым, обычный «С-…» сдвигается на день. Слот сорвался — догоняет ещё REPEAT_LATE дня. Без даты не берём.
# Строки файла: «@повтор: первые слова прошлого поста», «@кроме: группа; группа» — группы первого выхода обходим.
# Копия до правки — textposts.py.bak-2112povtor
REPEAT = POSTS / 'Повторы'
REPEAT_LATE = 3

def _repeat_for(day):
    try: d0 = datetime.date.fromisoformat(str(day))
    except Exception: return None
    for f in (sorted(REPEAT.glob('*.txt')) if REPEAT.exists() else []):
        m = re.match(r'(\d{4}-\d\d-\d\d) ', f.name)
        try: d = datetime.date.fromisoformat(m.group(1)) if m else None
        except ValueError: d = None
        if d and 0 <= (d0 - d).days <= REPEAT_LATE:
            return f
    return None

def _repeat_photos():
    """Фото, отложенные для повторов: другим постам автоматически не отдаём."""
    out = set()
    for f in (REPEAT.glob('*.txt') if REPEAT.exists() else []):
        try: out.add(re.split(r'[\\/]', _parse(f)[0].get('фото', ''))[-1])
        except Exception: pass
    return out - {''}

def _old_groups(meta):
    """Группы, где этот пост уже был: по реестру («@повтор») и по списку «@кроме»."""
    out = {x.strip() for x in (meta.get('кроме') or '').split(';') if x.strip()}
    old = (meta.get('повтор') or '').strip().lower()[:35]
    if len(old) >= 12:
        for n, g in _jload(GROUPS, {}).items():
            if any((p.get('пост') or '').strip().lower().startswith(old) for p in g.get('посты', [])):
                out.add(n)
    return out

def _next_text(kind, day=None):
    if kind == 'news_day' and day:
        f = _repeat_for(day)
        if f:
            return f
    folder = FOLDERS.get(kind, LONG)
    files = sorted(f for f in folder.glob('*.txt') if not f.name.startswith('_')) if folder.exists() else []
    # 11.11.2026: запасной фото-пост для новости убран — пустая папка = ПРОПУСК
    return files[0] if files else None

def _th_len(t):
    """27.12.2026: Threads считает эмодзи по байтам UTF-8 (💶 = 4 знака), поэтому 498 знаков у нас были 501 у них."""
    return sum(4 if ord(c) > 0xFFFF else 1 for c in t)

def _threads_500(text):
    """Threads — предел 500, держим запас: до 450 знаков (27.12.2026). Первые абзацы целиком, сколько влезет."""
    lim = 450
    paras = [p.strip() for p in re.split(r'\n\s*\n', text.strip()) if p.strip()]
    out = ''
    for p in paras:
        cand = (out + '\n\n' + p) if out else p
        if _th_len(cand) > lim:
            break
        out = cand
    if not out:
        out = text.strip()[:lim - 10].rsplit(' ', 1)[0] + '…'
    return out

def _parse(path):
    meta, lines = {}, path.read_text(encoding='utf-8-sig').splitlines()
    while lines and lines[0].startswith('@') and not _TH_PLUS.match(lines[0]):
        k, _, v = lines.pop(0)[1:].partition(':')
        meta[k.strip().lower()] = v.strip()
    # «@threads+:» (31.10.2026): всё после маркера — добавка ТОЛЬКО для Threads, в Facebook не уходит никогда
    for i, ln in enumerate(lines):
        m = _TH_PLUS.match(ln)
        if m:
            extra = '\n'.join([m.group(1)] + lines[i + 1:]).strip().replace('⠀', '')
            meta['threads+'] = re.sub(r'\n{3,}', '\n\n', extra)
            lines = lines[:i]
            break
    text = '\n'.join(lines).strip().replace('⠀', '')
    text = re.sub(r'\n{3,}', '\n\n', text)
    return meta, text

_TH_PLUS = re.compile(r'^\s*@threads\+\s*:?(.*)$', re.I)

def threads_text(text, meta):
    """Текст для Threads: Facebook-текст + добавка «@threads+:» перед последним абзацем-концовкой."""
    extra = (meta or {}).get('threads+', '').strip()
    if not extra:
        return text
    paras = [p for p in re.split(r'\n\s*\n', text.strip()) if p.strip()]
    if len(paras) < 2:
        return text.strip() + '\n\n' + extra
    return '\n\n'.join(paras[:-1] + [extra, paras[-1]])

# ---------- фото под ленту Facebook 4:5 (31.10.2026) ----------
# Очки Ray-Ban снимают вертикаль 3:4, а лента Facebook показывает вертикаль максимум 4:5 — режем по центру по высоте.
# Оригинал не трогаем (после выхода он, как раньше, уезжает в «Фото\использованные»), грузим копию из «_tmp_фото».
TMP_PHOTO = Path(__file__).resolve().parent / '_tmp_фото'

def _pil():
    try:
        from PIL import Image, ImageOps
        return Image, ImageOps
    except ImportError:
        import subprocess, sys
        log('фото 4:5: нет Pillow — ставлю (pip install pillow)')
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', 'pillow'], timeout=300,
                       capture_output=True)
        from PIL import Image, ImageOps
        return Image, ImageOps

def photo_4x5(photo):
    """Вертикальное фото выше 4:5 → копия JPEG 4:5 (центр по высоте). Иначе или при сбое — оригинал."""
    if not photo:
        return photo
    try:
        Image, ImageOps = _pil()
        with Image.open(photo) as im:
            im = ImageOps.exif_transpose(im)
            w, h = im.size
            if h / w <= 1.25:
                return photo
            nh = round(w * 5 / 4)
            top = (h - nh) // 2
            im = im.crop((0, top, w, top + nh))
            if im.mode != 'RGB':
                im = im.convert('RGB')
            TMP_PHOTO.mkdir(exist_ok=True)
            out = TMP_PHOTO / (photo.stem + '_4x5.jpg')
            im.save(out, 'JPEG', quality=92)
        log(f"фото 4:5: {photo.name} {w}×{h} → {w}×{nh}")
        return out
    except Exception as e:
        log(f"фото 4:5: не обрезалось {photo.name} ({str(e)[:120]}) — гружу оригинал")
        return photo

# ---------- фото по смыслу поста (27.10.2026) ----------
# Разметка: «Посты\Фото\_темы фото.json» {имя.jpg: [теги]} — ведёт Claude (новые фото размечает при пополнении).
# Порядок: «@фото: имя.jpg» → «@фото-тема: пляж, еда» → темы по словам текста → нейтральный город/море.
# Палатки/протест/полиция/каннабис — ТОЛЬКО если сам пост про это (слова в тексте или @фото-тема).
PHOTO_TAGS = PHOTO / '_темы фото.json'
SENSITIVE = {'палатки', 'протест', 'полиция', 'каннабис'}
NEUTRAL = ('город', 'улица', 'море', 'закат', 'пальмы', 'архитектура')
KEYWORDS = {
    'пляж':  ['пляж', 'море', 'морск', 'отпуск', 'купа', 'загар', 'волн', 'побереж'],
    'отдых': ['отдых', 'отпуск', 'выходн', 'каникул', 'путешеств', 'поездк'],
    'закат': ['закат', 'рассвет', 'небо', 'звёзд', 'звезд', 'вечер'],
    'еда':   ['кухн', 'блюд', 'приготов', 'готовит', 'обед', 'ужин', 'завтрак', 'вкус', 'гречк', 'варень', 'конфет',
              'пельмен', 'хлеб', 'выпечк', 'паэль', 'тапас', 'продукт', 'борщ', 'еду ', 'еда', 'едим', 'заготовк'],
    'кафе':  ['кафе', 'ресторан', 'бар ', 'кофе', 'официант', 'счёт', 'чаевы'],
    'магазин': ['магазин', 'покупк', 'купить', 'купил', 'скидк', 'распродаж', 'касс', 'супермаркет', 'mercadona', 'мерсадон'],
    'цены':  ['цен', 'дорож', 'дешев', 'дёшев', 'евро', 'деньг', 'зарплат', 'экономи', 'бережлив', 'жадн'],
    'праздник': ['праздник', 'рожден', 'подар', 'фиест', 'фальяс', 'фаяс', 'традиц', 'концерт', 'песн',
                 'музык', 'танц', 'свадьб', 'конверт', 'юбиле', 'отмеча'],
    'рождество': ['рождеств', 'новый год', 'новогод', 'ёлк', 'елк'],
    'транспорт': ['машин', 'автомоб', 'авто ', 'автобус', 'водит', 'парков', 'такси', 'автобус', 'метро', 'транспорт', 'пробк'],
    'история': ['истори', 'старин', 'собор', 'церк', 'башн', 'музей', 'архитектур', 'век назад'],
    'работа': ['работ', 'ремонт', 'стройк', 'строит', 'бригад', 'начальник', 'коллег', 'офис'],
    'дети':  ['ребён', 'ребен', 'детей', 'дети', 'сын', 'дочь', 'дочк', 'школ', 'игрушк'],
    'здоровье': ['аптек', 'лекарств', 'врач', 'болез', 'здоров', 'таблет', 'больниц'],
    'дом':   [' дом ', ' дома ', ' дому ', 'домой', 'домашн', 'квартир', 'кухн', 'мама', 'мамин', 'родител', 'бабушк', 'семь'],
    'документы': ['документ', 'бумаг', 'налог', 'договор', 'аренд', 'банк', 'внж', 'nie', 'гестор'],
    'город': ['город', 'улиц', 'валенси', 'испани', 'испанц', 'прогул', 'сосед', 'район', 'эмиграц', 'переезд'],
    'люди':  ['люд', 'друз', 'друг', 'знаком', 'человек', 'разговор'],
    'цветы': ['цветы', 'цветов', 'цветок', 'букет'],
    'протест': ['протест', 'митинг', 'забастов', 'палатк', 'манифестац', 'демонстрац', 'беспоряд', 'акампад'],
    'полиция': ['полици', 'полицейск'],
    'балиса': ['балис', 'baliza', 'v16', 'аварийн'],          # 09.11.2026
    'хэллоуин': ['хэллоуин', 'хеллоуин', 'halloween', 'хэлоуин'],
    'обменка': ['обменк', 'обмен валют', 'курс валют', 'валют'],
    'порт': [' порт ', ' порту ', ' порта ', ' порте ', 'корабл', 'круиз', 'лайнер', 'яхт', 'лодк', 'паром', 'судн'],
    'горы': [' горы', ' горах', ' гору', 'горный', 'горная', 'скал', 'поход', 'природ', 'заповедник'],   # 27.12.2026
    'набережная': ['набережн', 'малварос', 'мальварос'],
}

# 28.12.2026, Евгений: в Telegram-канал ушло фото его сына. Семья — никогда, даже если имя файла указано в посте.
# Лица крупно и дети — робот сам не берёт. Работает и для сторис: stories.py читает метки отсюда же
SEMYA = {'Максим', 'семья'}
LICA = SEMYA | {'лицо человека', 'дети'}

def _zakryt(tags):
    """К фото с семьёй, лицами и детьми добавляем «не публиковать»"""
    return {k: (list(v) + ['не публиковать'] if set(v) & LICA and 'не публиковать' not in v else v) for k, v in tags.items()}

def _photo_tags():
    try:
        return _zakryt(json.loads(PHOTO_TAGS.read_text(encoding='utf-8')))
    except Exception:
        return {}

# ---------- перенос фото «на удаление» по списку (решение Евгения 09.11.2026) ----------
# Задача Claude, у которой нет командной строки, пишет имена в «Фото\_на удаление.txt» (по строке на файл).
# Робот в начале каждого цикла переносит эти файлы в «Брокер\На удаление\Из Фото ДД.ММ»,
# убирает их записи из «_темы фото.json» и очищает список. ТОЛЬКО перенос, ничего не удаляем.
DEL_LIST = PHOTO / '_на удаление.txt'
TRASH = ROOT / 'Брокер' / 'На удаление'

def move_to_trash():
    if not DEL_LIST.exists():
        return
    try:
        raw = DEL_LIST.read_text(encoding='utf-8-sig')
    except Exception as e:
        log(f"на удаление: не прочитал список: {str(e)[:120]}")
        return
    names = []
    for line in raw.splitlines():
        n = line.strip().strip('"«»').strip()
        if n and not n.startswith('#'):
            names.append(Path(n).name)          # только имя файла, без путей
    if not names:
        return
    dest = TRASH / f"Из Фото {datetime.datetime.now():%d.%m}"
    moved, missing = [], []
    for n in dict.fromkeys(names):
        src = PHOTO / n
        if not src.is_file():
            src = USED_PHOTO / n
        if not src.is_file() or src.name.startswith('_'):
            missing.append(n)
            continue
        try:
            dest.mkdir(parents=True, exist_ok=True)
            t = dest / src.name
            k = 2
            while t.exists():
                t = dest / f"{src.stem} ({k}){src.suffix}"
                k += 1
            shutil.move(str(src), str(t))
            moved.append(n)
        except Exception as e:
            missing.append(f"{n} ({str(e)[:60]})")
    if moved:
        tags = _photo_tags()
        if tags and any(n in tags for n in moved):
            for n in moved:
                tags.pop(n, None)
            try:
                tmp = PHOTO_TAGS.with_suffix('.tmp')
                tmp.write_text(json.dumps(tags, ensure_ascii=False, indent=1), encoding='utf-8')
                tmp.replace(PHOTO_TAGS)
            except Exception as e:
                log(f"на удаление: не обновил «_темы фото.json»: {str(e)[:120]}")
    try:
        DEL_LIST.write_text('', encoding='utf-8')
    except Exception as e:
        log(f"на удаление: не очистил список: {str(e)[:120]}")
    log(f"на удаление: перенёс {len(moved)} фото в «На удаление\\{dest.name}»"
        + (f", не нашёл {len(missing)}: {', '.join(missing)[:300]}" if missing else ''))

# ---------- перенос ЛЮБЫХ ненужных файлов «на удаление» (решение Евгения 09.11.2026 21:34) ----------
# «Всё, что нужно удалить, перекидывай в папку на удаление, а я буду периодически её удалять».
# Claude без командной строки пишет ПОЛНЫЕ пути в «Общее\Робот\_на удаление (любые).txt», по строке на файл.
# Робот переносит их в «Брокер\На удаление\Разное ДД.ММ» и очищает список. ТОЛЬКО перенос, ничего не удаляем.
# Разрешено брать только из папки Монтаж! и из «Загрузок» Евгения — чужие места не трогаем.
ANY_DEL_LIST = ROOT / 'Общее' / 'Робот' / '_на удаление (любые).txt'
ANY_DEL_ALLOWED = [ROOT, Path.home() / 'Downloads', ROOT.parent]  # 22.11.2026: весь «Мой диск» (чистка по разрешению Евгения)

def move_any_to_trash():
    if not ANY_DEL_LIST.exists():
        return
    raw = ANY_DEL_LIST.read_text(encoding='utf-8-sig')
    paths = []
    for line in raw.splitlines():
        p = line.strip().strip('"«»').strip()
        if p and not p.startswith('#'):
            paths.append(p)
    if not paths:
        return
    dest = TRASH / f"Разное {datetime.datetime.now():%d.%m}"
    moved, missing = [], []
    for p in dict.fromkeys(paths):
        src = Path(p)
        try:
            rs = src.resolve()
            ok_place = any(str(rs).lower().startswith(str(a.resolve()).lower()) for a in ANY_DEL_ALLOWED)
        except Exception:
            ok_place = False
        if not ok_place or str(rs).lower().startswith(str(TRASH.resolve()).lower()):
            missing.append(f"{src.name} (не та папка)")
            continue
        if not src.exists():
            missing.append(src.name)
            continue
        try:
            dest.mkdir(parents=True, exist_ok=True)
            t = dest / src.name
            k = 2
            while t.exists():
                t = dest / f"{src.stem} ({k}){src.suffix}"
                k += 1
            shutil.move(str(src), str(t))
            moved.append(src.name)
        except Exception as e:
            missing.append(f"{src.name} ({str(e)[:60]})")
    try:
        ANY_DEL_LIST.write_text('', encoding='utf-8')
    except Exception as e:
        log(f"на удаление (любые): не очистил список: {str(e)[:120]}")
    log(f"на удаление (любые): перенёс {len(moved)} в «На удаление\\{dest.name}»"
        + (f", не перенёс {len(missing)}: {', '.join(missing)[:300]}" if missing else ''))

GENERIC = {'люди': 0.3, 'город': 0.5, 'дом': 0.6, 'работа': 0.5, 'документы': 0.6, 'закат': 0.6}

def _wanted_tags(meta, text):
    if meta.get('фото-тема'):
        # 20.12.2026: первое слово подсказки главное, остальные помогают выбрать. Раньше все весили одинаково,
        # и к посту про собаку («животные, дом») ушла витрина с кроватями: ничья, а она лежала дольше.
        w = {}
        for t in re.split(r'[,;]', meta['фото-тема']):
            t = t.strip().lower()
            if t and t not in w:
                w[t] = (4.0, 2.5)[len(w)] if len(w) < 2 else 2.0
        return w, 'по @фото-тема'
    low = ' ' + re.sub(r'[^\w\s]', ' ', text.lower().replace('ё', 'е')) + ' '
    w = {}
    for tag, stems in KEYWORDS.items():
        n = sum(low.count(st.replace('ё', 'е')) for st in stems)
        if n:
            if tag in SENSITIVE and n < 2:   # палатки только если пост правда про протест (2+ слова)
                continue
            w[tag] = n * GENERIC.get(tag, 1.0) * (3 if tag in SENSITIVE else 1)
    w = {k: v for k, v in w.items() if v >= 1.0}   # одно случайное слово — не тема
    return w, 'по словам текста'

# Фото с «особым» сюжетом (еда, дети, праздник…) берём ТОЛЬКО если пост про это.
# 01.11.2026: к новости про телеканалы ушло фото теста в пакете (теги дом/еда/кухня),
# потому что слово «дом» в тексте дало тему «дом».
SPECIFIC = {'еда': 'еда', 'кухня': 'еда', 'кафе': 'кафе', 'кофе': 'кафе', 'дети': 'дети',
            'праздник': 'праздник', 'фиесты': 'праздник', 'парад': 'праздник', 'концерт': 'праздник',
            'традиции': 'праздник', 'рождество': 'рождество', 'украшения': 'рождество',
            'здоровье': 'здоровье', 'аптека': 'здоровье', 'цветы': 'цветы', 'документы': 'документы',
            'парикмахерская': 'парикмахерская', 'мусор': 'мусор', 'стройка': 'работа',
            'хэллоуин': 'хэллоуин', 'балиса': 'балиса', 'обменка': 'обменка', 'я': 'я'}   # 09.11.2026
# 18.11.2026: фото из старого архива (Египет, Турция, Харьков, Украина и др.) — только если пост про это
# (@фото-тема: египет / харьков / архив …). Разбитые дома — только к постам про войну.
for _t in ('архив', 'египет', 'турция', 'греция', 'чехия', 'франция', 'украина', 'харьков', 'дьяковцы'):
    SPECIFIC[_t] = 'архив'
SPECIFIC['война'] = 'война'
# Фото с этим тегом робот не берёт никогда (дети, чеки, чужие лица крупно, дубли) — 09.11.2026
SKIP_TAG = 'не публиковать'
MIN_SCORE = 2.0   # слабое совпадение — не тема, берём нейтральный город/море
# 23.12.2026 (по «да» Евгения): фото по главному слову подсказки нет — общее слово («дом», «люди», «работа») темой
# не считаем, берём спокойный вид города. Раньше второе слово «дом» давало 2.5 ≥ MIN_SCORE, и к посту про собаку
# ушла витрина с кроватями. Точное второе слово («банк», «кафе») по-прежнему годится. Копия — textposts.py.bak-2312foto
WEAK_HINT = {'дом', 'люди', 'работа', 'отдых', 'реклама', 'витрина'}
# На нейтральном фото не должно быть своего сюжета: витрины, вывески, толпа, стройка и т. п.
NOT_CALM = {'магазин', 'витрина', 'реклама', 'цены', 'покупки', 'салон красоты', 'чёрная пятница', 'мусор', 'толпа',
            'стройка', 'граффити', 'юмор', 'киоск', 'госучреждение', 'администрация', 'флаги', 'табличка', 'рынок',
            'объявления', 'агентство', 'продажа', 'аренда', 'услуги', 'школа', 'работа', 'церковь', 'автобус',
            'такси', 'велосипед', 'авто', 'машина', 'транспорт', 'мотоцикл', 'дубль кадра', 'отель', 'афиша', 'чек'}

def _hint_miss(meta, wanted, tags):
    """Подсказка есть, а у лучшего фото из неё совпали только общие слова, главного нет."""
    first = re.split(r'[,;]', meta.get('фото-тема') or '')[0].strip().lower()
    if not first or first in tags:
        return False
    hit = {k for k in wanted if k in tags}
    return bool(hit) and hit <= WEAK_HINT

def _score(wanted, tags):
    hit = sorted((v for k, v in wanted.items() if k in tags), reverse=True)
    sc = (hit[0] + 0.25 * sum(hit[1:])) if hit else 0.0
    wanted_cats = set(wanted) | {SPECIFIC[k] for k in wanted if k in SPECIFIC}   # 18.11.2026
    foreign = {SPECIFIC[t] for t in tags if t in SPECIFIC and SPECIFIC[t] not in wanted_cats}
    return sc - 3.0 * len(foreign)

# 21.12.2026 (Евгений: «чтоб фотка была та же, что с поста, а не непонятно что»). После выхода русского поста фото
# уезжает в «Фото\\использованные», а робот искал только в «Фото». Теперь ищет везде, а какое фото ушло с каким
# постом — помнит в «_служебное\\фото постов.json». Копия до правки — textposts.py.bak-2112uafoto
POST_PHOTO = SYS / 'фото постов.json'

def _find_photo(name):
    """Фото по имени: «Фото» → «Фото\\использованные» → любая подпапка «Фото». Нет нигде — None."""
    name = (name or '').strip()
    if not name:
        return None
    base = re.split(r'[\\/]', name)[-1]
    if set(_photo_tags().get(base, [])) & SEMYA:   # 28.12.2026
        log(f"фото «{base}» с семьёй, не беру")
        return None
    for p in (PHOTO / name, PHOTO / base, USED_PHOTO / base):
        if p.is_file():
            return p
    return next((p for d in (PHOTO, PRICES) if d.exists() for p in d.rglob('*') if p.name == base and p.is_file()), None)

def _remember_photo(post, photo):
    try:
        d = _jload(POST_PHOTO, {})
        d.pop(post, None)
        d[post] = photo.name
        _jsave(POST_PHOTO, dict(list(d.items())[-400:]))
    except Exception as e:
        log(f"фото постов: не записал ({str(e)[:100]})")

def _ua_photo(meta, name, paired=None):
    """Фото украинской версии: «@фото» из файла → фото русского поста. Случайное вместо указанного не ставим.
    Возвращает (фото или None, решено ли). Перевод новости называется «000 …»; под именем «С-…» может лежать
    перевод другого поста (хит), поэтому без «@фото» память постов берём только для «000 …»."""
    if meta.get('фото'):
        p = _find_photo(meta['фото'])
        log(f"фото UA: {p.name} (указано в посте)" if p else f"фото UA: «{meta['фото']}» нет нигде — ставлю без фото, случайное не беру")
        return p, True
    if paired:
        return paired, True
    if name.startswith('000 '):
        p = _find_photo(_jload(POST_PHOTO, {}).get(name))
        if p:
            log(f"фото UA: {p.name} (то же, что у русского поста)")
            return p, True
    return None, False

def _pick_photo(meta, text=''):
    files = [f for f in PHOTO.iterdir() if f.is_file() and f.suffix.lower() in PHOTO_EXT]
    if meta.get('фото'):
        p = _find_photo(meta['фото'])
        if p:
            log(f"фото: {p.name} (указано в посте)")
            return p
        log(f"фото «{meta['фото']}» не найдено, подбираю по теме")
    first = re.split(r'[,;]', meta.get('фото-тема', ''))[0].strip().lower()
    if first in PRICE_HINTS and PRICES.exists():   # пост про магазин и цены — добавляем фото ценников, ещё не выходившие
        done = {f.name for f in USED_PHOTO.iterdir()} if USED_PHOTO.exists() else set()
        files += [f for f in PRICES.rglob('*') if f.is_file() and f.suffix.lower() in PHOTO_EXT and f.name not in done]
    if not files:
        return None
    tags = _photo_tags()
    untagged = [f.name for f in files if f.name not in tags]
    kept = _repeat_photos()                    # 21.12.2026: фото, отложенные для повторов
    files = [f for f in files if f.name not in kept]
    if untagged:
        log(f"фото без разметки ({len(untagged)} шт.) не беру — пусть Claude разметит в «_темы фото.json»")
    wanted, how = _wanted_tags(meta, text)
    allow_sens = bool(SENSITIVE & set(wanted))
    pool = []
    for f in files:
        t = set(tags.get(f.name, []))
        if SKIP_TAG in t:
            continue
        if not t or (t & SENSITIVE and not allow_sens):
            continue
        score = _score(wanted, t)
        pool.append((score, f, t))
    if not pool:
        log('нет размеченных подходящих фото — беру самое старое неразмеченное')
        rest = sorted((f for f in files if f.name in untagged), key=lambda f: (f.stat().st_mtime, f.name))
        return rest[0] if rest else None
    best = max(p[0] for p in pool)
    cand = [p for p in pool if p[0] == best and not _hint_miss(meta, wanted, p[2])] if best >= MIN_SCORE else []
    if not cand:  # тема не угадана — спокойный город/море, без людей в палатках
        calm = [p for p in pool if p[2] & set(NEUTRAL) and not (p[2] & (set(SPECIFIC) | NOT_CALM))]
        cand = [p for p in calm if 'валенсия' in p[2] and p[2] & {'город', 'улица', 'архитектура'} and 'пляж' not in p[2]] or calm \
            or [p for p in pool if p[2] & set(NEUTRAL) and not (p[2] & set(SPECIFIC))] \
            or [p for p in pool if p[2] & set(NEUTRAL)] or pool
        # 27.12.2026, Евгений: к нейтральным постам ставить и горы, лес, скалы — раз в 3 дня вместо города
        if datetime.date.today().toordinal() % 3 == 0:
            cand = [p for p in pool if p[2] & {'горы', 'природа'} and not (p[2] & (set(SPECIFIC) | NOT_CALM | {'кошки', 'люди', 'архив'}))] or cand
        how = 'тема не найдена, нейтральное'
    cand.sort(key=lambda p: (p[1].stat().st_mtime, p[1].name))
    f = cand[0][1]
    top = ', '.join(k for k, _ in sorted(wanted.items(), key=lambda x: -x[1])[:4]) or '—'
    log(f"фото: {f.name} [{', '.join(sorted(cand[0][2]))}] ← {how} ({top})")
    return f

# ---------- выбор групп ----------
def _likes_ok(g, day, today):
    """16.11.2026: группы с условием модератора («ТОРРЕВЬЕХА.ES»: 10 лайков и 2 комментария перед постом).
    Поле «лайки_нужны»: True — лайки ставит задача «FB: ответы на ВСЕ комментарии» в заходе 13:43
    раз в 3 дня (дни, когда (дата − 16.11.2026) делится на 3: 16.11, 19.11, 22.11…).
    Робот берёт группу только в такой день, только после 14:00 (то есть дневная новость 14:50 и позже)
    и не чаще раза в «лайки_интервал» дней (по умолчанию 3), без послаблений relax.
    Если задача отметила другой день вручную («лайки_дата» == сегодня) — тоже можно."""
    if not g.get('лайки_нужны'):
        return True
    if _days_since(g, today) < g.get('лайки_интервал', 3):
        return False
    if g.get('лайки_дата') == day:
        return True
    likes_day = (today - datetime.date(2026, 11, 16)).days % g.get('лайки_интервал', 3) == 0
    return likes_day and datetime.datetime.now().hour >= 14

def _days_since(g, today):
    if not g.get('посты'):
        return 999
    last = max(p['дата'] for p in g['посты'])
    return (today - datetime.date.fromisoformat(last)).days


def _status(g, today=None):
    """30.11.2026, Евгений: статус «пауза» до даты «пауза_до» (немой режим в группе), потом — «статус_после»."""
    st = g.get('статус')
    if st == 'пауза' and g.get('пауза_до'):
        d = today or datetime.date.today()
        if d.isoformat() >= g['пауза_до']:
            return g.get('статус_после') or 'средняя'
    return st

# Какие жанры групп подходят теме поста (решение Евгения 27.10.2026: новости не в шутки).
# main — сколько групп своего типа, other — сколько другого; жанры — из каких групп «общего» типа можно брать.
TOPIC_RULES = {
    # 18.11.2026, Евгений: посты про Испанию (новости, цены, законы, магазины) — ТОЛЬКО в испанские группы.
    # Чек из Меркадоны ушёл в «NEL NEWS MONTREAL» («нафига нам это») — общие и зарубежные группы такие посты не получают.
    'новости': {'main': 'испания', 'quota': {'испания': 9, 'общая': 0}, 'genres': {'испания'}},
    'испания': {'main': 'испания', 'quota': {'испания': 9, 'общая': 0}, 'genres': {'испания'}},
    'общая':   {'main': 'общая',   'quota': {'общая': 5, 'испания': 4}, 'genres': {'испания', 'мудрость', 'интересное', 'юмор'}},
    'юмор':    {'main': 'общая',   'quota': {'общая': 6, 'испания': 3}, 'genres': {'испания', 'юмор', 'интересное'}},
}
HUMOR_RE = (r'юмор|шут|смех|анекдот|сарказм|ирони|прикол|позитив|улыбн|улыбк|весел|забавн|21\+|18\+|\+18|\+21|24\+|'
            r'пизд|пи✓д|ёп|курим|психуш|лечебниц|палата|абракадабр|пофиг|эгоист|fails|чума|бабки гонят|бабы рулят|'
            r'пересмешник|гусъ|блатн|двіжух|несерь|одесс|ша!|кукушк|пропанд|бісить|абсурд|ржак|угар|мем')
WISDOM_RE = (r'мудр|мысл|цитат|афоризм|слова|душ|жизн|счаст|философ|хайям|синдром успеха|в точку|калейдоскоп|истори|'
             r'судьб|любов|чувств|предава|никогда|след в|крик|волк|тишин|кофе|огон|денёчк|женщин|детств|чердак|старост|'
             r'нам ведь|написано|бандит|эмоци|психолог|статус')
ABROAD_RE = (r'герман|deutsch|литв|вільнюс|vilnius|бельги|австрали|мюнхен|ирланд|латинск|польш|чехи|израил|канад|сша|usa|'
             r'montreal|монреал|atlanta|атлант|miami|майами|флорид|нью-йорк|new york|кипр|пафос|гамбург|берлин|европ|латви|эстони|'
             r'харьков|киев|москв|парагва|нидерланд|london|лондон|итали|франци|португал|турци|грузи|дубай')

def genre_of(name, typ):
    """Жанр группы по названию; руками поставленный «жанр» в реестре не трогаем."""
    if typ == 'испания':
        return 'испания'
    if re.search(HUMOR_RE, name, re.I):
        return 'юмор'
    if re.search(ABROAD_RE, name, re.I):
        return 'эмиграция'
    if re.search(WISDOM_RE, name, re.I):
        return 'мудрость'
    return 'интересное'

def topic_of(meta, path):
    t = meta.get('тема', '').lower()
    if path is not None and path.name.startswith('000'):
        return 'новости'
    for k in ('новост', 'испан', 'юмор'):
        if t.startswith(k):
            return {'новост': 'новости', 'испан': 'испания', 'юмор': 'юмор'}[k]
    return 'общая'

# 21.12.2026 (Евгений: «сильный пост, который залетел, кидать только в сильные группы… на все остальные разы также»).
# Украинская версия хита — файл в «Новости UA» НЕ с «000 » (обычные новости всегда «000 …») или «сильные»: true в задании.
# Хит идёт ТОЛЬКО в «проверенные» группы, до 6. Свободных меньше HIT_MIN — переносится на завтра, до HIT_DEFER раз.
# Копия до правки — textposts.py.bak-2112hit
HIT_MIN, HIT_DEFER = 3, 5
_HIT = False
# То же для русского поста, который выпускаем повторно (Евгений 21.12.2026, «да»): до 9 групп, только «проверенные».
# Узнаём по строке «@хит: да» в начале файла, по слову ХИТ в имени или по тому, что файл с таким именем уже выходил
# («Опубликовано»). Сильных мало — пост выходит в профиль и в те, что есть. Копия — textposts.py.bak-2112hitru
_HIT_RU = False
_OLD_GROUPS = set()                       # группы первого выхода повторяемого поста

def _is_hit_ru(name, meta):
    if (meta.get('хит') or '').strip().lower() in ('да', 'yes', '1') or re.search(r'\bХИТ\b', name):
        return True
    return any(re.sub(r'^\d{4}-\d\d-\d\d [\d-]{4,5} ', '', f.name) == name for f in DONE.glob('*.txt'))

def _is_hit(name, j=None):
    return bool((j or {}).get('сильные')) or not name.startswith('000 ')

def choose_groups(available, topic, day, region=None, lang='ru', ua_skip=False):
    """Набор групп на пост.
    Темы «новости», «испания» (01.12.2026, ускоренный тест): 2 сильные + 2 средние + 5 тестовых;
    украинская версия — 2 + 1 + 3 (6 групп, UA_LIMIT). Темы «общая», «юмор» — как было, 5 + 1 + 3.
    Типы и квоты — по теме, см. TOPIC_RULES; жанр группы должен подходить теме (27.10.2026).
    Наборы за день не пересекаются. Испанская и украинская группа — не чаще раза в 4 дня (07.12.2026, было 5), БЕЗ послаблений
    (01.12.2026, жалоба «вас много во всех группах»); общая — раз в день, послабление как раньше.
    Не хватает групп с перерывом — пост уходит в меньшее число групп.
    Статусы «слабая», «вышла», «мёртвая», «не для постов», «удалена» робот не берёт.
    12.11.2026: region — группы, в названии которых есть слово региона, идут первыми внутри уровня."""
    reg = _jload(GROUPS, {})
    reg_words = [w.strip().lower() for w in re.split(r'[,;]', region or '') if w.strip()]
    available = list(dict.fromkeys(available))   # одинаковые названия — один раз
    for n in available:                      # новые группы, в которые вступил Евгений, — сразу в тест
        if n not in reg:
            typ = 'испания' if re.search(SPAIN_RE, n, re.I) else 'общая'
            reg[n] = {'тип': typ, 'жанр': genre_of(n, typ),
                      'статус': 'не для постов' if (re.search(ADS_RE, n, re.I) or (typ != 'испания' and re.search(ABROAD_RE, n, re.I))) else 'тест',   # 18.11.2026: зарубежные группы — не для постов
                      'посты': [], 'добавлена': day}
            if typ == 'испания' and re.search(UA_NAME_RE, n) and not re.search(UA_NOT_RE, n, re.I):
                reg[n]['язык'] = 'ua'            # 14.11.2026: украинская группа — для украинских версий новостей
                reg[n]['перерыв'] = SPAIN_MIN_COOLDOWN
            if not re.search(r'[А-Яа-яЁёІіЇїЄєҐґ]', n):   # 11.12.2026 (решение Евгения): испано- и англоязычные группы — НЕ для русских постов
                es = bool(re.search(r'[ñáéíóúü¿¡]|\b(en|de|los|las|para|latinos?|españ)\b', n, re.I))
                reg[n]['статус'] = 'не для постов'
                reg[n]['язык'] = 'es' if es else 'en'
                reg[n]['заметка'] = ('11.12.2026: группа без кириллицы в названии — ' + ('ИСПАНОЯЗЫЧНАЯ' if es else 'АНГЛОЯЗЫЧНАЯ') +
                                     '. Ведёт только своя задача («FB: испаноязычные группы» / «FB: англоязычные группы»). '
                                     'Русские и украинские посты НЕ слать, из группы НЕ выходить, статус НЕ менять')
                log(f"новая группа {reg[n]['язык'].upper()} — не для постов: {n}")
                continue
            log(f"новая группа в тест: {n} ({reg[n]['жанр']})")
    for n, g in reg.items():
        if 'жанр' not in g:
            g['жанр'] = genre_of(n, g.get('тип', 'общая'))
    _jsave(GROUPS, reg)
    today = datetime.date.fromisoformat(day)
    used_today = {n for n, g in reg.items() for p in g.get('посты', []) if p.get('день') == day}
    rule = TOPIC_RULES.get(topic, TOPIC_RULES['общая'])
    genres = rule['genres']
    main = rule['main']
    other = 'общая' if main == 'испания' else 'испания'
    quota = dict(rule['quota'])
    if lang == 'ua':
        n_proven, n_medium, n_small, n_tests = (UA_LIMIT, 0, 0, 0) if _HIT else MIX_UA
    else:
        n_proven, n_medium, n_small, n_tests = (9, 0, 0, 0) if _HIT_RU else MIX.get(topic, (PROVEN, MEDIUM, 0, TESTS))
    size = n_proven + n_medium + n_small + n_tests
    if sum(quota.values()) > size:           # квоты типов под размер набора (у новостей всё в «испания»)
        quota[main] = max(0, size - quota[other])

    def _cooldown(g, typ, relax):
        own = g.get('перерыв') if (lang == 'ua' or g.get('язык') != 'ua') else None
        if typ == 'испания' or g.get('язык') == 'ua':   # 07.12.2026: испанские и украинские — не чаще раза в 4 дня, строго
            return max(own or 0, SPAIN_MIN_COOLDOWN, COOLDOWN.get(typ, 1))
        if own and lang != 'ua':             # 30.11.2026, Евгений: свой перерыв у русской группы (после немого режима) не ослабляем
            return own
        return (own or COOLDOWN.get(typ, 1)) - relax

    def pool(typ, status, relax, taken):
        if lang == 'ua':                     # 18.11.2026, Евгений: украинские группы строго по ротации, без послаблений
            relax = 0
        out = [n for n in available if n in reg and n not in used_today and n not in taken and n not in skip_old
               and reg[n]['тип'] == typ and _status(reg[n], today) == status
               and reg[n].get('жанр', 'интересное') in genres
               and ((reg[n].get('язык') == 'ua') if lang == 'ua' else reg[n].get('язык') != 'ua')   # 18.12.2026, Евгений: русский пост в украинские группы не идёт никогда, нет украинской версии — пост туда не попадает
               and _days_since(reg[n], today) >= _cooldown(reg[n], typ, relax)
               and _likes_ok(reg[n], day, today)]
        def key(n):
            g = reg[n]
            top = g.get('топ', 99) if typ == 'испания' else 99
            pref = 0 if (topic == 'юмор' and g.get('жанр') == 'юмор') else 1
            if reg_words:                    # 12.11.2026: группы региона новости — первыми
                pref = 0 if any(w in n.lower() for w in reg_words) else 1
            if status == 'тест':             # 06.11.2026: сначала повтор (1–2 поста, прошлый SPAIN_MIN_COOLDOWN+ дней назад), потом новые
                np_ = len(g.get('посты', []))
                due = 0 if 1 <= np_ <= 2 and _days_since(g, today) >= SPAIN_MIN_COOLDOWN else (1 if np_ == 0 else 2)
                return (pref, due, np_, random.random())
            return (pref, top if main == 'испания' else 99, -_days_since(g, today), random.random())
        return sorted(out, key=key)

    if reg_words:
        log(f"регион новости: {', '.join(reg_words)}")

    def room(typ):
        return quota.get(typ, 0) - sum(1 for n in picked if reg[n]['тип'] == typ)

    def take(status, need):
        """Взять need групп статуса status: сначала основной тип, потом другой; перерыв ослабляется только у общих."""
        got = 0
        if status == 'проверенная' and reserve:   # 31.12.2026: в день повтора хита сильные группы держим для него
            return 0
        for typ in (main, other):
            for relax in (0, 1, 2):
                k = min(need - got, room(typ))
                if k <= 0:
                    break
                add = pool(typ, status, relax, picked)[:k]
                picked.extend(add)
                got += len(add)
                if relax == 1 and typ == 'общая':
                    log(f'«{typ}»: групп с перерывом не хватает, ослабляю перерыв')
        return got

    skip_old = set(_OLD_GROUPS) if (_HIT_RU and lang != 'ua') else set()
    # 31.12.2026: 30.12 повтор «Друзья» ушёл в 0 групп — сильные русские группы до вечера разобрали новости дня.
    # Пока в «Повторы» лежит файл на сегодня, обычные русские посты сильные группы не берут. Копия — textposts.py.bak-3112reserve
    try:
        _rf = _repeat_for(day) if (lang != 'ua' and not _HIT_RU) else None
        reserve = bool(_rf) and bool(re.search(r'\bХИТ\b', _rf.name))   # только повтор хита, обычные посты с датой не держат группы
    except Exception: reserve = False
    if reserve:
        log('сильные группы оставляю для повтора хита сегодня')
    picked = []
    # 1) тестовые, 2) средние, 3) сильные (проверенные)
    take('тест', n_tests)
    take('средняя', n_medium)
    take('малая', n_small)                   # 26.12.2026: малые группы (50–300 просмотров)
    take('проверенная', n_proven)
    if skip_old and len(picked) < HIT_MIN:     # новых сильных почти нет — берём и прошлые (Евгений: «даже если в те пройдёт, ничего страшного»)
        skip_old = set()
        take('проверенная', n_proven - len(picked))
    if len(picked) < size and not (_HIT if lang == 'ua' else _HIT_RU):   # какого-то уровня не хватило — добираем другими (перерыв испанских не ослабляется)
        for status in ('проверенная', 'средняя', 'малая', 'тест'):
            take(status, size - len(picked))
    if len(picked) < size:
        log(f'групп с перерывом {SPAIN_MIN_COOLDOWN} дней хватило на {len(picked)} из {size}')
    return picked[:size]

ADS_RE = r'недвиж|нерухом|inmob|property|apartament|alquil|аренд|оренд|квартир|комнат|работ|робот|ваканс|trabajo|объявлен|обьявлен|оголош|anunci|реклам|из рук в руки|купи|куплю|барахол|площадка|грузопер|перевез|перевоз|transporte|ремонт|reforma|строит|construc|услуги|послуги|страхов|бизнес|бізнес|доска'
SPAIN_RE = (r'испан|españ|spain|валенс|valenc|торрев|torrev|аликан|alican|барсел|barcel|мадрид|малаг|марбел|мурси|мурсі|тенериф|іспан|валенсі|sagunt|сагунт|кальпе|'
            r'costa|коста|жирон|girona|салоу|salou|таррагон|tarragon|астури|asturi|бенидорм|benidorm|гвардамар|guardamar|кастейон|castell|канар|canar|камбрілс|cambrils|реус|андалус|севиль|гранад|кадис|бильбао|сарагос|ибиц|майорк|mallorc')

def _record(groups, day, kind, title):
    reg = _jload(GROUPS, {})
    stamp = f'{datetime.datetime.now():%Y-%m-%d %H:%M}'
    for n in groups:
        reg.setdefault(n, {'тип': 'общая', 'жанр': 'интересное', 'статус': 'тест', 'посты': []})
        reg[n].setdefault('посты', []).append({'дата': stamp[:10], 'день': day, 'время': stamp[11:], 'вид': kind, 'пост': title[:40]})
    _jsave(GROUPS, reg)

# ---------- публикация ----------
JS_LOAD = """async () => {
  const dlg = [...document.querySelectorAll('[role=dialog]')].find(d => d.innerText.includes('Публикация в группах'));
  if (!dlg) return -1;
  let hist = [];
  for (let i = 0; i < 30; i++) {
    const all = dlg.querySelectorAll('input[type=checkbox]');
    if (all.length) all[all.length - 1].scrollIntoView({block: 'end'});
    await new Promise(r => setTimeout(r, 900 + Math.random() * 600));
    hist.push(dlg.querySelectorAll('input[type=checkbox]').length);
    if (i > 3 && hist[i] === hist[i - 3]) break;
  }
  const first = dlg.querySelector('input[type=checkbox]');
  if (first) first.scrollIntoView({block: 'center'});
  return hist[hist.length - 1];
}"""
JS_SCROLLER = """() => {
  const d = [...document.querySelectorAll('[role=dialog]')].find(d => d.innerText.includes('Публикация в группах'));
  const first = d.querySelector('input[type=checkbox]');
  let e = first, box = null;
  while (e && e !== d) {
    const st = getComputedStyle(e);
    if (e.scrollHeight > e.clientHeight + 20 && /(auto|scroll)/.test(st.overflowY)) { box = e; break; }
    e = e.parentElement;
  }
  const r = (box || d).getBoundingClientRect();
  return {x: r.x + r.width / 2, y: r.y + r.height / 2, found: !!box};
}"""
JS_ROWS = """(want) => {
  const dlg = [...document.querySelectorAll('[role=dialog]')].find(d => d.innerText.includes('Публикация в группах'));
  const rows = [...dlg.querySelectorAll('input[type=checkbox]')].map(b => {
    const row = b.closest('[role=button]') || b.parentElement.parentElement;
    const name = (row.innerText || '').split('\\n')[0].replace(/\\ufeff/g, '').trim();
    return {b, row, name};
  });
  if (want === null) return rows.map(r => r.name);
  const r = rows.find(r => r.name === want);
  if (!r) return null;
  r.row.scrollIntoView({block: 'center'});
  const box = r.row.getBoundingClientRect();
  return {x: box.x, y: box.y, w: box.width, h: box.height,
          checked: r.b.checked || r.b.getAttribute('aria-checked') === 'true'};
}"""

def _set_background(page, dlg):
    """Фон из полоски под текстом. Решение Евгения 02.11.2026: тёмно-синюю «иллюстрацию» с конфетти
    и тёмные/чёрные фоны не ставить. Сначала небо, море, пляж, природа; потом однотонные светлые
    и спокойные цвета; потом светлые градиенты. Все варианты из полоски пишем в журнал."""
    human_click(page, dlg.get_by_role('button', name='Показать параметры фона').first)
    pause(1, 2)
    labels = [x for x in dlg.locator('[role="button"][aria-label*="фон "]').evaluate_all(
        "els => els.map(e => e.getAttribute('aria-label'))") if x]
    log('фоны в полоске: ' + ' | '.join(labels))
    low = lambda x: x.lower()
    BAD = ('темно-син', 'тёмно-син', 'черн', 'чёрн', 'темно-сер', 'тёмно-сер', 'конфетти',
           'сердц', 'сердеч', 'шар', 'праздн', 'фиолет')
    NICE = ('неб', 'облак', 'мор', 'пляж', 'океан', 'закат', 'рассвет', 'горы', 'гор ', 'природ',
            'лес', 'цвет', 'лист', 'пальм', 'солнц', 'песок', 'вода', 'волн')
    ok = [x for x in labels if not any(b in low(x) for b in BAD)]
    nice = [x for x in ok if any(n in low(x) for n in NICE)]
    solid = [x for x in ok if low(x).startswith('сплошн') and x not in nice]
    grads = [x for x in ok if low(x).startswith('градиент') and x not in nice]
    pool = nice or solid or grads or ok
    if not pool:
        log('фон: подходящего нет, оставляю без фона')
        return 'без фона'
    label = random.choice(pool)
    human_click(page, dlg.locator(f'[role="button"][aria-label="{label}"]').first)
    pause(1, 2)
    return label

def _load_picker(page):
    """Окно «Публикация в группах» догружает группы только при настоящей прокрутке колесом."""
    pdlg = page.locator('[role="dialog"]').filter(has_text='Публикация в группах').last
    pdlg.wait_for(timeout=20000)
    count, same = 0, 0
    for _ in range(120):
        # колесо крутим, держа мышь над последней видимой строкой списка
        # мышь — в середину прокручиваемой области списка (не на строку за краем)
        r = page.evaluate(JS_SCROLLER)
        page.mouse.move(r['x'] + random.uniform(-40, 40), r['y'] + random.uniform(-10, 10), steps=random.randint(4, 9))
        page.mouse.wheel(0, random.randint(700, 1100))
        time.sleep(random.uniform(0.9, 1.6))
        n = page.evaluate("() => { const d=[...document.querySelectorAll('[role=dialog]')].find(d=>d.innerText.includes('Публикация в группах')); return d ? d.querySelectorAll('input[type=checkbox]').length : 0 }")
        same = same + 1 if n == count else 0
        count = n
        if same >= 4:
            break
    names = page.evaluate(JS_ROWS, None)
    log(f"в окне выбора групп: {len(names)} (область прокрутки найдена: {r.get('found')})")
    if len(names) <= 25:
        try:
            from common import QUEUE
            (QUEUE / 'шаги').mkdir(exist_ok=True)
            page.screenshot(path=str(QUEUE / 'шаги' / f'{datetime.datetime.now():%m%d_%H%M} группы.png'))
        except Exception:
            pass
    return names

def _window(page, state):
    """Окно робота запускается свёрнутым; свёрнутое окно Facebook не догружает список групп.
    На время публикации разворачиваем, потом сворачиваем обратно."""
    try:
        cdp = page.context.new_cdp_session(page)
        wid = cdp.send('Browser.getWindowForTarget')['windowId']
        cdp.send('Browser.setWindowBounds', {'windowId': wid, 'bounds': {'windowState': state}})
        if state == 'normal':
            page.bring_to_front()
        pause(1, 2)
    except Exception as e:
        log(f'окно: не смог сделать {state} ({str(e)[:80]})')

class DryRun(Exception):
    pass

def _discard(page):
    """Закрыть окно публикации и стереть черновик."""
    page.keyboard.press('Escape'); pause(1, 2)
    back = page.get_by_role('button', name='Назад')
    if back.count():
        human_click(page, back.last)
    box = page.locator('[role="dialog"] [role="textbox"]').last
    if box.count():
        human_click(page, box)
        page.keyboard.press('Control+A'); pause(0.3, 0.6)
        page.keyboard.press('Delete'); pause(1, 2)
    close = page.get_by_role('button', name='Закрыть диалог создания публикаций')
    if close.count():
        human_click(page, close.last)
    for name in ('Удалить', 'Выйти', 'Не сохранять'):
        b = page.get_by_role('button', name=name, exact=True)
        if b.count():
            human_click(page, b.last); break

def _ua_only(page, j):
    """28.11.2026 (решение Евгения): дослать ТОЛЬКО украинскую версию новости, которая не ушла в украинские группы.
    Задание: {"platform":"fbtext","kind":"ua_only","file":"<имя файла в «Новости UA»>","ua_kind":"news_evening","day":..,"slot":"UA","at":..}.
    Лента и русские группы не трогаются. Отметка в шапка_группы.json с тем же ключом «<имя> UA» — дубля не будет."""
    ua_path = NEWS_UA / j['file']
    if not ua_path.exists():
        raise RuntimeError(f"нет текста в «Посты\\Новости UA»: {j['file']}")
    meta, text = _parse(ua_path)
    text, _cut = fb_clean(text)
    photo, known = _ua_photo(meta, ua_path.name)
    if not known:
        photo = _pick_photo(meta, text)
    j['_meta'] = meta
    kind = j.get('ua_kind', 'news_evening')
    global _UA_FEW, _HIT
    _UA_FEW = False
    _HIT = _is_hit(j['file'], j)              # 21.12.2026: хит — только сильные группы
    _window(page, 'normal')
    try:
        warm_up(page)
        ok = _headline_groups(page, j, kind, ua_path, text, 'новости', photo, lang='ua')
    finally:
        hit, _HIT = _HIT, False
        _window(page, 'minimized')
    if not ok and _UA_FEW and not j.get('dry') and j.get('defer', 0) < (HIT_DEFER if hit else 2):
        _ua_defer(j['file'], kind, j.get('defer', 0), hit)   # 30.11.2026: групп мало — на завтра, сегодняшние повторы не нужны
        raise DryRun()                                  # задание закрывается без «ГОТОВО» и без «ОШИБКА»
    if not ok:
        raise RuntimeError('украинская версия не ушла — см. строку «ШАПКА UA» выше')
    (DONE / 'UA').mkdir(exist_ok=True)
    shutil.move(str(ua_path), str(DONE / 'UA' / f'{datetime.datetime.now():%Y-%m-%d %H%M} {ua_path.name}'))
    log(f"ШАПКА UA: дослал отдельно «{ua_path.name[:50]}»")
    try:
        _window(page, 'normal')
        _group_comments(page, text.split('\n')[0], '', _groups_of_post(ua_path.name, [], ua=True), 'ua', ua_path.name)
    finally:
        _window(page, 'minimized')

def _ru_only(page, j):
    """23.12.2026 (Евгений): дослать вышедшую новость ТОЛЬКО в русские группы. Профиль и украинские группы не трогаем.
    Задание: {"platform":"fbtext","kind":"ru_only","file":"<имя файла в «Опубликовано»>","ru_kind":"news","only_day":"ГГГГ-ММ-ДД","day":..,"slot":"RU","at":..}.
    Отметка в шапка_группы.json — под именем без даты выхода, дубля не будет. only_day — в другой день не публиковать."""
    if j.get('only_day') and j['only_day'] != f'{datetime.date.today():%Y-%m-%d}':
        log(f"ДОСЛАТЬ RU: «{j['file'][:50]}» — день прошёл, не публикую")
        raise DryRun()
    src = DONE / j['file']
    if not src.exists():
        raise RuntimeError(f"нет текста в «Посты\\Опубликовано»: {j['file']}")
    meta, text = _parse(src)
    text, _cut = fb_clean(text)
    name = re.sub(r'^\d{4}-\d\d-\d\d \d{4} ', '', src.name)     # как файл назывался до выхода
    path = src.with_name(name)                                     # только имя для отметок, файла с ним нет
    photo = _find_photo(_jload(POST_PHOTO, {}).get(name)) or _pick_photo(meta, text)
    j['_meta'] = meta
    _window(page, 'normal')
    try:
        warm_up(page)
        if j.get('plain'):                     # проверка запасного пути
            ok = _headline_groups(page, j, j.get('ru_kind', 'news'), path, text, 'новости', photo, ua_skip=True, _plain=True)
        else:
            ok = _groups_with_backup(page, j, j.get('ru_kind', 'news'), path, text, 'новости', photo, ua_skip=True)
        if not ok:
            log('ДОСЛАТЬ RU: не ушло — см. строки «ШАПКА» выше, сам не повторяю')
            raise DryRun()
        log(f"ДОСЛАТЬ RU: «{name[:50]}» ушла в русские группы, профиль не трогал")
        try: _group_comments(page, text.split('\n')[0], text, _groups_of_post(name, []), 'ru', name)
        except Exception as e: log(f"ДОСЛАТЬ RU: комментарии — сбой {str(e)[:120]}")
    finally:
        _window(page, 'minimized')

def publish(page, j):
    kind = j['kind']
    if kind == 'ru_only':                      # 23.12.2026: дослать только в русские группы
        return _ru_only(page, j)
    if kind == 'ua_only':                      # 28.11.2026: дослать только украинскую версию
        return _ua_only(page, j)
    # 28.12.2026: повтор хита — только в вечерний слот 1, дневной слот 4 (14:30) повтор не трогает
    path = _next_text(kind, j.get('day') if j.get('slot') != 4 else None)
    if not path:
        raise RuntimeError(f"нет текста в «Посты!\\{FOLDER_NAMES.get(kind, 'Длинные')}» — слот пропущен")
    meta, text = _parse(path)
    text, cut = fb_clean(text)                 # 14.11.2026: ссылок в тексте FB нет — первым комментарием
    # 07.12.2026, Евгений: пост уходит и в группы, а там первого комментария нет — фраза висела впустую.
    # Убираем «ссылку оставлю/ссылка в первом комментарии», ставим нейтральную, понятную и в ленте, и в группах.
    # 09.12.2026 (Евгений «да», разбор притока в каналы): в ПРОФИЛЕ фраза остаётся — там первый комментарий есть,
    # и она ведёт людей к ссылке на канал. Убираем её только в текстах для групп — в _headline_groups (_strip_fc).
    # Копия до правки — textposts.py.bak-0912tg
    if cut and not j.get('dry'):
        fb_note_comment(text.split('\n')[0], cut, f"текст {kind}")
    topic = topic_of(meta, path)
    if kind == 'short' and len(text) > 130:
        raise RuntimeError(f'коротыш «{path.name}» длиннее 130 знаков ({len(text)}) — фон не включится')
    if kind in NEWS_KINDS:
        topic = 'новости'                      # 11.11.2026: любая новость — группы с темой «новости»
    photo = _pick_photo(meta, text) if kind in ('long', 'photo') + NEWS_KINDS else None
    j['_meta'] = meta
    bg = ''
    global _HIT_RU, _OLD_GROUPS
    _HIT_RU = _is_hit_ru(path.name, meta)      # 21.12.2026: повтор залетевшего — только сильные группы
    if _HIT_RU:
        try: _OLD_GROUPS = _old_groups(meta)
        except Exception as e: log(f"повтор: группы первого выхода не прочитал ({str(e)[:100]})")
        log(f"ХИТ повторно: «{path.name[:50]}» — только сильные группы, обхожу прошлые ({len(_OLD_GROUPS)})")

    _window(page, 'normal')
    try:
        # до 3 попыток: Facebook иногда не грузит окно «Создать публикацию» (16.10.2026 — серая заглушка).
        # Повторяем, только пока текст ещё в очереди, т.е. «Опубликовать» точно не нажимали.
        for attempt in range(1, 4):
            try:
                _publish(page, j, kind, path, text, topic, photo, bg)
                return
            except Exception as e:
                if not path.exists() or attempt == 3 or j.get('dry') or isinstance(e, DryRun):
                    raise
                log(f"сбой {kind} (попытка {attempt}): {str(e).splitlines()[0][:120]} — закрываю окно, обновляю страницу, пробую ещё раз")
                try: _discard(page)
                except Exception: pass
                try: page.reload(wait_until='domcontentloaded')
                except Exception: pass
                time.sleep(random.uniform(90, 180))
    finally:
        _HIT_RU = False
        _OLD_GROUPS = set()
        _window(page, 'minimized')

# ---------- ШАПКА В ГРУППАХ (решение Евгения 12.11.2026 10:39–10:44, файл «FB — новости с шапкой-заголовком в группах») ----------
# Только новости (news, news_day, news_evening). Сначала пост в группах из окна первой группы:
# шапка (первая строка текста) — «Заголовок 1», «Добавить группы» — ещё до 8 групп, «Отправить».
# Потом профиль — как раньше, но без «Поделиться в группах». Не вышло (до «Отправить») — профиль старым способом
# с «Поделиться в группах», в журнале «ШАПКА: не вышло — …». Отметка «группы ушли» — _служебное\шапка_группы.json,
# чтобы при повторе группы не получили пост второй раз. Копия до правки — textposts.py.bak-1211.
HEAD_FROM = '2026-11-12'
HEAD_MARK = SYS / 'шапка_группы.json'
G_TITLE = 'Выберите группы'
G_ROWS = JS_ROWS.replace("'Публикация в группах'", "'Выберите группы'")
G_SCROLLER = JS_SCROLLER.replace("'Публикация в группах'", "'Выберите группы'")
JS_JOINS = """() => {
  const main = document.querySelector('[role=main]') || document.body;
  const out = {};
  for (const a of main.querySelectorAll('a[href*="/groups/"]')) {
    const n = (a.innerText || '').replace(/\\ufeff/g, '').trim().split('\\n')[0].trim();
    const h = a.href.split('?')[0];
    if (!n || n === 'Посмотреть группу') continue;
    if (!/\\/groups\\/[^\\/]+\\/$/.test(h) || /\\/groups\\/(joins|feed|discover|create)\\//.test(h)) continue;
    out[n] = h;
  }
  return out;
}"""

def _group_links(page, need):
    """Ссылки групп: из реестра (поле «ссылка»), а нет — со страницы «Ваши группы» (крутим колесом), найденное — в реестр."""
    reg = _jload(GROUPS, {})
    links = {n: g['ссылка'] for n, g in reg.items() if g.get('ссылка')}
    if sum(1 for n in need if n in links) >= 3:
        return links
    page.goto('https://www.facebook.com/groups/joins/?nav_source=tab', wait_until='domcontentloaded')
    pause(5, 8)
    found, cnt, same = {}, 0, 0
    for _ in range(70):
        try:
            found.update(page.evaluate(JS_JOINS))
        except Exception:
            pass
        page.mouse.move(random.randint(500, 900), random.randint(350, 650), steps=random.randint(4, 9))
        page.mouse.wheel(0, random.randint(800, 1300))
        time.sleep(random.uniform(1.0, 1.8))
        same = same + 1 if len(found) == cnt else 0
        cnt = len(found)
        if same >= 5:
            break
    reg = _jload(GROUPS, {})
    new = 0
    for n, u in found.items():
        if n in reg and reg[n].get('ссылка') != u:
            reg[n]['ссылка'] = u; new += 1
    _jsave(GROUPS, reg)
    links.update({n: u for n, u in found.items() if n in reg})
    log(f"ШАПКА: страница «Ваши группы» — ссылок {len(found)}, новых в реестр {new}")
    return links

def _load_gpicker(page, wait_ms=20000):
    """Окно «Добавить группы» → «Выберите группы»: догружаем список колесом, как в профиле."""
    page.locator('[role="dialog"]').filter(has_text=G_TITLE).last.wait_for(timeout=wait_ms)
    count, same = 0, 0
    for _ in range(120):
        r = page.evaluate(G_SCROLLER)
        page.mouse.move(r['x'] + random.uniform(-40, 40), r['y'] + random.uniform(-10, 10), steps=random.randint(4, 9))
        page.mouse.wheel(0, random.randint(700, 1100))
        time.sleep(random.uniform(0.9, 1.6))
        n = page.evaluate("() => { const d=[...document.querySelectorAll('[role=dialog]')].find(d=>d.innerText.includes('Выберите группы')); return d ? d.querySelectorAll('input[type=checkbox]').length : 0 }")
        same = same + 1 if n == count else 0
        count = n
        if same >= 4:
            break
    names = page.evaluate(G_ROWS, None)
    log(f"ШАПКА: в окне «Добавить группы»: {len(names)}")
    return names

def _tick(page, rows_js, names):
    picked = []
    for n in names:
        r = page.evaluate(rows_js, n)
        if not r:
            log(f'группа не нашлась в окне: {n}'); continue
        pause(0.5, 1.5)
        r = page.evaluate(rows_js, n)
        if not r['checked']:
            x = r['x'] + r['w'] * random.uniform(0.3, 0.7)
            y = r['y'] + r['h'] * random.uniform(0.35, 0.65)
            page.mouse.move(x, y, steps=random.randint(10, 18))
            pause(0.2, 0.6)
            page.mouse.click(x, y, delay=random.randint(60, 150))
            pause(0.8, 2.0)
        if page.evaluate(rows_js, n)['checked']:
            picked.append(n)
        else:
            log(f'не отметилась группа: {n}')
    return picked

class _ComposerGone(RuntimeError):
    pass

# 09.12.2026: фраза «ссылка в первом комментарии» (рус. и укр.) — только для профиля. В группах её убираем.
_FC_CORE = (r'(?:а\s+)?(?:[Сс]сылк[уаи]|[Пп]осилання)(?:\s+на\s+(?:него|неё|канал|нього|неї))?'
            r'(?:\s+(?:оставлю|залишу|будет|буде|есть|є))?\s+(?:в|у)\s+(?:первом|першому)\s+ком+ентар(?:ии|ия|і|ю)')
_FC_SENT = re.compile(r'(?<=[.!?»])\s*' + _FC_CORE + r'\.?')     # отдельным предложением — убираем целиком
_FC_PART = re.compile(r'\s*[,;]\s*' + _FC_CORE)                  # хвостом «…, ссылка в первом комментарии»
def _strip_fc(t):
    t2 = _FC_SENT.sub('', t or '')
    t2 = _FC_PART.sub('', t2)
    if t2 != t:
        log('ГРУППЫ: убрал фразу про первый комментарий из текста для групп (там комментария нет)')
    return t2

# 23.12.2026 (Евгений, срочные новости 23.12 не дошли до русских групп): 3 группы Тенерифе в немом режиме каждый раз
# вставали первыми, после третьей неудачи раскидка обрывалась. Теперь группа без поля для поста 7 дней не ставится
# первой («нет_поля» в группы.json), пробуем до 8 групп. Копия до правки — textposts.py.bak-2312pole
FIRST_TRIES = 8
NO_FIELD_DAYS = 7

def _no_field(g):
    try:
        return (datetime.date.today() - datetime.date.fromisoformat(g['нет_поля'])).days < NO_FIELD_DAYS
    except Exception:
        return False

def _mark_no_field(name):
    try:
        rg = _jload(GROUPS, {})
        if name in rg:
            rg[name]['нет_поля'] = f'{datetime.date.today():%Y-%m-%d}'
            _jsave(GROUPS, rg)
    except Exception as e:
        log(f'нет_поля: не записал ({str(e)[:100]})')

# 23.12.2026 (Евгений «да»): немой режим робот узнаёт сам. Копия до правки — textposts.py.bak-2312nemoy
_MONTHS = ('янв', 'фев', 'мар', 'апр', 'ма', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек')

def _mute_until(text, today=None):
    """Плашка «Ваш профиль переведен в немой режим в этой группе… ограничены до 14 янв 2027 г., 12:43» →
    день возвращения (следующий после конца). Плашки нет — None. Срок не прочитался или прошёл — через 7 дней."""
    today = today or datetime.date.today()
    text = re.sub(r'\s+', ' ', text or '')
    m = re.search(r'профиль перевед[её]н в немой режим в этой группе(.{0,300})', text, re.I)
    if not m:
        return None
    d = re.search(r'ограничены до (\d{1,2}) ([а-я]+)\.? (\d{4})', m.group(1), re.I)
    try:
        mon = next(i for i, x in enumerate(_MONTHS, 1) if d.group(2).lower().startswith(x))
        end = datetime.date(int(d.group(3)), mon, int(d.group(1)))
        if end >= today:
            return end + datetime.timedelta(days=1)
    except Exception:
        pass
    return today + datetime.timedelta(days=NO_FIELD_DAYS)

def _mark_muted(name, back):
    """Пауза в группы.json до back, потом группа сама вернётся в прежний статус, не чаще раза в 7 дней."""
    try:
        rg = _jload(GROUPS, {})
        g = rg.get(name)
        if not g:
            return
        g['статус_после'] = _status(g) or 'средняя'
        g['статус'], g['пауза_до'] = 'пауза', back.isoformat()
        g['перерыв'] = max(g.get('перерыв') or 0, 7)
        old = g.get('заметка')
        g['заметка'] = (f"{datetime.date.today():%d.%m.%Y}: немой режим, робот убрал на паузу до {back:%d.%m.%Y}, потом не чаще раза в 7 дней"
                        + (f' | {old}' if old else ''))
        _jsave(GROUPS, rg)
    except Exception as e:
        log(f'немой режим: не записал ({str(e)[:100]})')

def _groups_with_backup(page, j, kind, path, text, topic, photo, ua_skip=False):
    """23.12.2026: срочная новость в русские группы — с шапкой, не вышло — запасным путём без шапки.
    «Поделиться в группах» из профиля тут нельзя: профиль уже опубликован, вышел бы второй раз.
    Повтор не даст дубля: ушедшее отмечено в шапка_группы.json."""
    ok = _headline_groups(page, j, kind, path, text, topic, photo, ua_skip=ua_skip)
    if not ok:
        log('СРОЧНО: с шапкой не вышло — отправляю в группы запасным путём, без шапки')
        ok = _headline_groups(page, j, kind, path, text, topic, photo, ua_skip=ua_skip, _plain=True)
        if not ok:
            log(f'НЕ ПОПАЛО: «{path.name[:50]}» — русские группы (оба способа)')
    return ok

def _headline_groups(page, j, kind, path, text, topic, photo, lang='ru', ua_skip=False, _again=False, _skip_first=(), _plain=False):
    """True — группы получили пост (сейчас или раньше), профиль публикуем без раскидки. False — старый способ.
    14.11.2026: lang='ua' — украинская версия в украинские группы (до UA_LIMIT), ua_skip — русская без украинских групп."""
    text = _strip_fc(text)    # 09.12.2026: в группах нашего первого комментария нет — фразу про него убираем
    done = _jload(HEAD_MARK, {})
    key = path.name + (' UA' if lang == 'ua' else '')
    tag = 'ШАПКА UA' if lang == 'ua' else 'ШАПКА'
    limit = UA_LIMIT if lang == 'ua' else 9
    # 23.12.2026: _plain — запасной путь срочного выпуска: окно группы, обычный текст без «Заголовка 1»;
    # окно «Добавить группы» не открылось — уходит хотя бы в одну открытую группу
    if _plain:
        tag += ' (запасной путь)'
    old_way = lang != 'ua' and not _plain and str(j.get('slot')) != 'СРОЧНО' and j.get('kind') != 'ru_only'
    if key in done:
        log(f"{tag}: группы для «{path.name[:40]}» уже получили пост")
        return True
    lines = text.split('\n')
    head = lines[0].strip()
    body = '\n'.join(lines[1:]).strip('\n')
    if lang == 'ua' and len(head) > 150:
        # 21.12.2026 (сбой UA «Лосось»): первый абзац длиннее 150 знаков — шапкой берём первое предложение,
        # остаток абзаца уходит в текст. Только украинская версия. Копия до правки — textposts.py.bak-2112uahead
        m = re.match(r'(.{20,149}?[.!?…])\s+(?=[«"A-ZА-ЯЁІЇЄҐ0-9])(.+)$', head)
        if m:
            head = m.group(1).rstrip('.')
            body = (m.group(2) + '\n\n' + body).strip('\n')
            log(f'{tag}: первый абзац длинный, шапкой взял первое предложение ({len(head)} зн.)')
    if not head or not body or (len(head) > 150 and not _plain):
        log(f'{tag}: не вышло — нет шапки первой строкой' + (', ушло старым способом' if old_way else ''))
        return False
    step, sent = 'выбор групп', False
    try:
        reg = _jload(GROUPS, {})
        avail = [n for n, g in reg.items() if _status(g) in ('проверенная', 'средняя', 'малая', 'тест')]
        plan9 = choose_groups(avail, topic, j['day'], (j.get('_meta') or {}).get('регион'), lang, ua_skip)[:limit]
        if len(plan9) < (HIT_MIN if _HIT and lang == 'ua' else 2):
            if lang == 'ua':
                global _UA_FEW
                _UA_FEW = True               # 30.11.2026: украинских групп с перерывом 3 дня к вечеру не хватает — перенос на завтра
            raise RuntimeError(f'групп для новости мало ({len(plan9)})')
        step = 'ссылка первой группы'
        links = _group_links(page, plan9)
        reg = _jload(GROUPS, {})
        order = {'проверенная': 0, 'средняя': 1, 'малая': 2, 'тест': 3}
        # 13.12.2026 (Евгений, сбой UA «Санчес и Фейхоо»): в группе «Українці в Іспанії (Робота / Оголошення)»
        # после «Добавить группы» окно поста закрывается — 4 раза подряд, повтор брал ту же первую группу.
        # Теперь при повторе первой ставим другую группу, та может попасть только в добавленные.
        # Копия до правки — textposts.py.bak-1312first
        cands = sorted([n for n in plan9 if n in links and n not in _skip_first and not _no_field(reg.get(n, {}))], key=lambda n: (order.get(reg.get(n, {}).get('статус'), 9), plan9.index(n)))
        if not cands:
            raise RuntimeError('первой поставить некого: нет ссылки или недавно не было поля для поста')
        step = 'окно поста в группе'
        first, dlg, bad = None, None, []
        for cand in cands[:FIRST_TRIES]:          # 27.11.2026: окно не открылось в первой группе — пробуем следующую (23.12.2026: до 8, было 3)
            try:
                page.goto(links[cand], wait_until='domcontentloaded')
                pause(6, 10)
                opener = None
                for sel in (page.get_by_text('Напишите что-нибудь', exact=False),
                            page.get_by_role('button', name=re.compile(r'Напишите|Создать публикацию|Напишіть', re.I)),
                            page.get_by_text('Напишіть щось', exact=False)):
                    if sel.count():
                        opener = sel.first; break
                if opener is None:
                    # 01.12.2026, Евгений: заглушка «Этот контент сейчас недоступен» — нас удалили из группы
                    # или её нет. Сразу статус «удалена» в реестре, больше не выбираем.
                    if page.get_by_text('Этот контент сейчас недоступен', exact=False).count() or \
                       page.get_by_text('This content isn', exact=False).count():
                        try:
                            rg = _jload(GROUPS, {})
                            if cand in rg:
                                rg[cand]['статус'] = 'удалена'
                                rg[cand]['заметка'] = f"{datetime.date.today():%d.%m.%Y}: «Этот контент сейчас недоступен» — убрана роботом из ротации"
                                _jsave(GROUPS, rg)
                        except Exception:
                            pass
                        log(f"{tag}: группа «{cand}» недоступна (нас удалили или её нет) — убрал из ротации, статус «удалена»")
                        raise RuntimeError('группа недоступна — статус «удалена»')
                    back = _mute_until(page.locator('body').inner_text())
                    if back:                       # 23.12.2026: немой режим — пауза до его конца
                        _mark_muted(cand, back)
                        log(f"{tag}: группа «{cand}» — немой режим, убрал на паузу, вернётся {back:%d.%m.%Y}")
                        raise RuntimeError('немой режим — группа на паузе')
                    _mark_no_field(cand)           # 23.12.2026: 7 дней не ставить первой
                    raise RuntimeError('нет поля «Напишите что-нибудь»')
                human_click(page, opener)
                d = page.locator('[role="dialog"]').filter(has=page.locator('[role="textbox"]')).last
                d.wait_for(timeout=40000)
                first, dlg = cand, d
                break
            except Exception as e:
                m = str(e).splitlines()[0][:100] if str(e) else type(e).__name__
                bad.append(cand)
                log(f"{tag}: окно поста не открылось в группе «{cand}» ({m}) — пробую следующую")
                try: page.screenshot(path=str(QUEUE / f'_скрин {tag} {datetime.datetime.now():%Y-%m-%d %H%M}.png'))
                except Exception: pass
                try: page.keyboard.press('Escape')
                except Exception: pass
        if dlg is None:
            raise RuntimeError(f"окно поста не открылось ни в одной из {len(bad)} групп: {'; '.join(bad)}")
        plan9 = [n for n in plan9 if n not in bad]
        pause(2, 4)
        att = dlg.get_by_role('button', name='Удалить вложение из публикации')
        if att.count():
            human_click(page, att.first)
        human_click(page, dlg.get_by_role('textbox').first)
        page.keyboard.press('Control+A'); pause(0.3, 0.6)          # старый черновик группы — стереть
        page.keyboard.press('Delete'); pause(1, 2)
        step = 'шапка «Заголовок 1»'
        human_type(page, head)
        pause(1, 2)
        if _plain:
            page.keyboard.press('Shift+Enter'); pause(0.3, 0.7)
            page.keyboard.press('Shift+Enter'); pause(0.6, 1.2)
        else:
            page.keyboard.press('Control+A')                      # выделяем шапку — появляется меню
            pause(1, 2)
            h1 = page.locator('[aria-label="Заголовок 1"]').last
            h1.wait_for(state='visible', timeout=10000)
            human_click(page, h1)
            if not dlg.locator('[role="textbox"] h1, [role="textbox"] h2').count():
                raise RuntimeError('после «Заголовок 1» в редакторе нет заголовка')
            page.keyboard.press('Control+End'); pause(0.3, 0.7)
            page.keyboard.press('Enter'); pause(0.6, 1.2)        # новый обычный абзац под шапкой
        human_type(page, body)
        pause(2, 4)
        step = 'фото'
        if photo:
            inp = dlg.locator('input[type=file]')
            if not inp.count():
                human_click(page, dlg.get_by_role('button', name='Фото/видео').first)
                inp = dlg.locator('input[type=file]')
            inp.first.set_input_files(str(photo_4x5(photo)))
            pause(6, 10)
        step = '«Добавить группы»'
        # 04.12.2026 (Евгений: «чини»): 03.12–04.12 окно «Выберите группы» то открывалось, то нет (Timeout 20000ms),
        # чаще сразу после фото. Теперь до 3 попыток: ждём, прокручиваем кнопку в вид, жмём снова, ждём дольше;
        # на каждую неудачу — строка в журнал и скрин. Копия до правки — textposts.py.bak-0412add
        names = None
        # 04.12.2026 вечер (Евгений: «чини», UA «Мост»): скрин 14:13 показал — после первого нажатия окно поста
        # закрылось целиком, вторая попытка 60 с искала кнопку в пустоте и роняла всё. Теперь перед каждой попыткой
        # проверяем, что окно поста на месте; закрылось — открываем пост в группе заново (один раз).
        # Копия до правки — textposts.py.bak-0412gone
        for tryn in range(3):
            dlg = page.locator('[role="dialog"]').filter(has=page.locator('[role="textbox"]')).last
            if not dlg.count() or not dlg.is_visible():
                raise _ComposerGone('окно поста закрылось после «Добавить группы»')
            add = dlg.locator('[aria-label="Добавить группы"]')
            tgt = add.first if add.count() else dlg.get_by_text('Добавить группы', exact=True).first
            try: tgt.scroll_into_view_if_needed(timeout=5000)
            except Exception: pass
            pause(1, 2)
            if not tgt.count():
                raise _ComposerGone('в окне поста нет кнопки «Добавить группы»')
            human_click(page, tgt)
            pause(3, 5)
            try:
                names = _load_gpicker(page, 20000 if tryn == 0 else 35000)
                if tryn:
                    log(f"{tag}: окно «Выберите группы» открылось с попытки {tryn + 1}")
                break
            except Exception as e:
                m = str(e).splitlines()[0][:100] if str(e) else type(e).__name__
                log(f"{tag}: окно «Выберите группы» не открылось, попытка {tryn + 1} из 3 ({m})")
                try: page.screenshot(path=str(QUEUE / f'_скрин {tag} группы {datetime.datetime.now():%Y-%m-%d %H%M}.png'))
                except Exception: pass
                if tryn == 2:
                    if _plain and dlg.count() and dlg.is_visible():
                        names = []                   # запасной путь: список групп не открылся — хотя бы в одну
                        break
                    raise
                pause(6, 10)
        ticked = []
        if names or not _plain:
            others = [n for n in plan9 if n != first and n in names]
            if len(others) < limit - 1:                                # кого-то из выбранных нет в окне — добираем по тем же правилам
                more = [n for n in choose_groups(names, topic, j['day'], (j.get('_meta') or {}).get('регион'), lang, ua_skip) if n != first and n not in others]
                others += more[:limit - 1 - len(others)]
            ticked = _tick(page, G_ROWS, others[:limit - 1])
            human_click(page, page.locator('[role="dialog"]').filter(has_text=G_TITLE).last.get_by_role('button', name='Готово', exact=True).last)
            pause(2, 4)
        step = 'проверка перед «Отправить»'
        dlg = page.locator('[role="dialog"]').filter(has=page.locator('[role="textbox"]')).last
        if not _plain and not dlg.locator('[role="textbox"] h1, [role="textbox"] h2').count():
            raise RuntimeError('шапка-заголовок пропала из редактора')
        if _plain and head[-20:] not in dlg.get_by_role('textbox').first.inner_text():
            raise RuntimeError('в редакторе нет текста новости')
        if j.get('dry'):
            log(f"ПРОВЕРКА {tag} без публикации: первая группа {first}, отмечено {len(ticked)}: {'; '.join(ticked)}; " + ('текст на месте' if _plain else 'заголовок h1 на месте'))
            _discard(page)
            raise DryRun()
        step = '«Отправить»'
        human_click(page, dlg.get_by_role('button', name='Отправить', exact=True).last)
        sent = True
        done[key] = {'время': f'{datetime.datetime.now():%Y-%m-%d %H:%M}', 'первая': first, 'группы': ticked}
        _jsave(HEAD_MARK, done)
        pause(10, 16)
        _record([first] + ticked, j['day'], kind, head)
        log(f"{tag}: группа {first} + добавлено {len(ticked)} групп: {'; '.join(ticked)}")
        return True
    except DryRun:
        raise
    except Exception as e:
        msg = str(e).splitlines()[0][:150] if str(e) else type(e).__name__
        if sent:
            log(f"{tag}: пост в группы отправлен, потом сбой ({msg})")
            return True
        if isinstance(e, _ComposerGone) and not _again and not j.get('dry'):
            log(f"{tag}: {msg} — открываю пост в группе заново (повтор 1 из 1)")
            try: _discard(page)
            except Exception: pass
            pause(5, 9)
            if first:
                log(f"{tag}: повтор начну с другой группы, не с «{first}»")
            return _headline_groups(page, j, kind, path, text, topic, photo, lang, ua_skip, _again=True,
                                    _skip_first=tuple(_skip_first) + ((first,) if first else ()), _plain=_plain)
        log(f"{tag}: не вышло — {step}: {msg}" + (', ушло старым способом' if old_way else ''))
        try: _discard(page)
        except Exception: pass
        if j.get('dry'):
            raise DryRun()
        return False

_UA_FEW = False
UA_DEFER_TIMES = ('12:40', '13:50', '16:30', '20:10', '21:50')

def _ua_defer(name, ua_kind, defer=0, strong=False):   # копия до правки 22.12 — textposts.py.bak-2212uaearly
    """30.11.2026 (Евгений: «чини»): украинская версия не ушла, потому что свободных украинских групп мало
    (перерыв 3 дня, к вечеру все заняты). Сегодня повторять бесполезно — ставлю задание ua_only на завтра,
    на свободное время (не ближе 40 минут к другим заданиям дня). Уже стоит ua_only на этот файл — второй не ставлю.
    Копия до правки — textposts.py.bak-3011few"""
    for f in QUEUE.glob('*_fbtext_ua_only*.json'):
        try:
            q = json.loads(f.read_text(encoding='utf-8-sig'))
            # 21.12.2026: задание, которое идёт прямо сейчас (время уже наступило), — это мы сами, иначе перенос терялся
            if q.get('file') == name and q.get('at', '') > f'{datetime.datetime.now():%Y-%m-%d %H:%M}':
                log(f"ШАПКА UA: досылка «{name[:40]}» уже стоит ({f.name[:16]})")
                return f.name[:16]
        except Exception:
            pass
    day = datetime.date.today() + datetime.timedelta(days=1)
    busy = []
    for f in QUEUE.glob(f'{day:%Y-%m-%d}_*.json'):
        m = re.match(r'\d{4}-\d{2}-\d{2}_(\d{2})(\d{2})_', f.name)
        if m:
            busy.append(int(m.group(1)) * 60 + int(m.group(2)))
    pick = None
    # 22.12.2026: хит раньше утренней новости, иначе её украинская версия забирает сильные группы и хит снова переносится
    for t in (('09:40', '09:10', '10:00') if strong else ()) + tuple(UA_DEFER_TIMES):
        mins = int(t[:2]) * 60 + int(t[3:])
        if all(abs(mins - b) >= 40 for b in busy):
            pick = t; break
    if not pick:
        pick = UA_DEFER_TIMES[-1]
    job = {'platform': 'fbtext', 'kind': 'ua_only', 'file': name, 'ua_kind': ua_kind,
           'day': f'{day:%Y-%m-%d}', 'slot': 'UA', 'at': f'{day:%Y-%m-%d} {pick}', 'defer': defer + 1}
    if strong:
        job['сильные'] = True
    words = '_'.join(re.sub(r'^000 \d\d\.\d\d ', '', Path(name).stem).split()[:3])
    (QUEUE / f"{day:%Y-%m-%d}_{pick.replace(':', '')}_fbtext_ua_only_{words}.json").write_text(
        json.dumps(job, ensure_ascii=False), encoding='utf-8')
    log(f"ШАПКА UA: групп мало — досылка «{name[:40]}» поставлена на {day:%d.%m} {pick}")
    return pick

def _ua_groups(page, j, kind, path, topic, photo, ua_path):
    """30.11.2026: вынесено из _publish без изменений — украинская версия в украинские группы."""
    try:
        ua_meta, ua_text = _parse(ua_path)
        ua_text, _cut = fb_clean(ua_text)
        photo, _ = _ua_photo(ua_meta, ua_path.name, photo)   # 21.12.2026: у хита под именем «С-…» своё «@фото»
        global _UA_FEW, _HIT
        _HIT = _is_hit(ua_path.name)
        _UA_FEW = False
        ok = _headline_groups(page, j, kind, path, ua_text, topic, photo, lang='ua')
        if ok:
            (DONE / 'UA').mkdir(exist_ok=True)
            shutil.move(str(ua_path), str(DONE / 'UA' / f'{datetime.datetime.now():%Y-%m-%d %H%M} {ua_path.name}'))
        elif _UA_FEW and not j.get('dry'):
            _ua_defer(ua_path.name, kind, strong=_HIT)
    except DryRun:
        raise
    except Exception as e:
        log(f"ШАПКА UA: сбой — {str(e).splitlines()[0][:150] if str(e) else type(e).__name__}")
    finally:
        _HIT = False

def _publish(page, j, kind, path, text, topic, photo, bg):
    warm_up(page)
    groups_done = False
    head_on = kind in NEWS_KINDS and j.get('day', '') >= HEAD_FROM
    if j.get('day') == '2026-11-12' and kind == 'news_day' and not j.get('dry'):
        head_on = False                      # решение Евгения 12.11 14:10: дневная 12.11 — по-старому, шапка с вечерней
    ua_path = NEWS_UA / path.name
    ua_on = head_on and ua_path.exists()       # 14.11.2026: есть украинская версия — украинские группы получат её
    # 30.11.2026 (решение Евгения «да»): срочный выпуск (slot «СРОЧНО») — СНАЧАЛА профиль, потом группы и UA.
    # Обычные новости — как было (группы, потом профиль). Копия до правки — textposts.py.bak-3011urgent
    urgent = head_on and str(j.get('slot')) == 'СРОЧНО' and not j.get('dry')
    if head_on and not urgent:               # 12.11.2026: новости — в группы с шапкой «Заголовок 1»
        groups_done = _headline_groups(page, j, kind, path, text, topic, photo, ua_skip=ua_on)
    if ua_on and not urgent and not j.get('dry'):
        _ua_groups(page, j, kind, path, topic, photo, ua_path)
    page.goto('https://www.facebook.com/me', wait_until='domcontentloaded')
    pause(5, 9)
    human_click(page, page.get_by_text('Что у вас нового?').first)
    # у Facebook два слоя с именем «Создание публикации», нужен тот, где есть поле текста
    dlg = page.locator('[role="dialog"]').filter(has=page.locator('[role="textbox"]')).last
    dlg.wait_for(timeout=60000)
    pause(2, 4)
    att = dlg.get_by_role('button', name='Удалить вложение из публикации')
    if att.count():
        human_click(page, att.first)
    human_click(page, dlg.get_by_role('textbox').first)
    human_type(page, text)
    pause(2, 4)
    up = photo
    if kind == 'short':
        bg = _set_background(page, dlg)
    elif photo:
        inp = dlg.locator('input[type=file]')
        if not inp.count():
            human_click(page, dlg.get_by_role('button', name='Фото/видео').first)
            inp = dlg.locator('input[type=file]')
        up = photo_4x5(photo)
        inp.first.set_input_files(str(up))
        pause(6, 10)
    else:
        log('длинный пост без фото: в «Посты!\\Фото» пусто')
    pause(2, 4)
    human_click(page, dlg.get_by_role('button', name='Далее', exact=True).first)
    pause(3, 5)

    if urgent:                               # 30.11.2026: срочно — профиль первым, потом группы с шапкой и UA
        human_click(page, page.get_by_role('button', name='Опубликовать', exact=True).last)
        log('СРОЧНО: профиль опубликован первым, дальше группы')
        pause(10, 15)
        try:
            _groups_with_backup(page, j, kind, path, text, topic, photo, ua_skip=ua_on)
        except Exception as e:
            log(f"СРОЧНО: группы — сбой {str(e).splitlines()[0][:150] if str(e) else type(e).__name__}")
        if ua_on:
            _ua_groups(page, j, kind, path, topic, photo, ua_path)
        _after_post(j, kind, path, text, photo, up, [], bg, page, note='лента ПЕРВОЙ (срочно), группы — шапкой, см. строку ШАПКА')
        return
    if groups_done:                          # 12.11.2026: группы уже получили пост с шапкой — профиль без раскидки
        human_click(page, page.get_by_role('button', name='Опубликовать', exact=True).last)
        _after_post(j, kind, path, text, photo, up, [], bg, page, note='лента (группы — шапкой, см. строку ШАПКА)')
        return
    human_click(page, page.get_by_text('Поделиться в группах', exact=True).last)
    pause(3, 5)
    available = _load_picker(page)
    if j.get('dry'):                         # проверка без публикации: только посмотреть, что видно
        reg = _jload(GROUPS, {})
        log(f"ПРОВЕРКА без публикации: групп в окне {len(available)}, из них в реестре {sum(1 for n in set(available) if n in reg)}, фон: {bg}")
        _discard(page)
        raise DryRun()
    groups = choose_groups(available, topic, j['day'], (j.get('_meta') or {}).get('регион'), ua_skip=ua_on)
    if kind == 'photo':                      # 07.11.2026: дневной фото-пост — 5 групп вместо 9 (место под рилс в группах)
        reg_ = _jload(GROUPS, {})
        order = {'проверенная': 0, 'средняя': 1, 'малая': 2, 'тест': 3}
        groups = sorted(groups, key=lambda n: order.get(reg_.get(n, {}).get('статус'), 9))[:5]
    picked = []
    for n in groups:
        r = page.evaluate(JS_ROWS, n)
        if not r:
            log(f'группа не нашлась в окне: {n}'); continue
        pause(0.5, 1.5)
        r = page.evaluate(JS_ROWS, n)
        if not r['checked']:
            x = r['x'] + r['w'] * random.uniform(0.3, 0.7)
            y = r['y'] + r['h'] * random.uniform(0.35, 0.65)
            page.mouse.move(x, y, steps=random.randint(10, 18))
            pause(0.2, 0.6)
            page.mouse.click(x, y, delay=random.randint(60, 150))
            pause(0.8, 2.0)
        if page.evaluate(JS_ROWS, n)['checked']:
            picked.append(n)
        else:
            log(f'не отметилась группа: {n}')
    human_click(page, page.get_by_role('button', name='Готово', exact=True).last)
    pause(2, 4)
    human_click(page, page.get_by_role('button', name='Опубликовать', exact=True).last)
    _after_post(j, kind, path, text, photo, up, picked, bg, page, topic=topic)

def _after_post(j, kind, path, text, photo, up, picked, bg, page, note=None, topic='новости'):
    # сразу убираем текст из очереди, чтобы при любом сбое дальше он не ушёл второй раз
    title = text.split('\n')[0]
    stamp = f'{datetime.datetime.now():%Y-%m-%d %H%M}'
    shutil.move(str(path), str(DONE / f'{stamp} {path.name}'))
    if photo:
        _remember_photo(path.name, photo)
        USED_PHOTO.mkdir(exist_ok=True)
        if PRICES in photo.parents:                # архив цен не разбираем: в «использованные» идёт копия
            shutil.copy2(str(photo), str(USED_PHOTO / photo.name))
        else:
            shutil.move(str(photo), str(USED_PHOTO / photo.name))
        if up != photo:
            try: up.unlink()                   # временная копия 4:5 больше не нужна
            except Exception: pass
    _record(picked, j['day'], kind, title)
    _crosspost(kind, text, path, j.get('_meta', {}))
    pause(15, 25)
    extra = f' | фон: {bg}' if kind == 'short' else (f' | фото: {photo.name}' if photo else '')
    if note:
        log(f"ТЕКСТ {kind} новости «{title[:50]}»{extra} → {note}")
    else:
        log(f"ТЕКСТ {kind} {topic} «{title[:50]}»{extra} → лента + {len(picked)} групп: {'; '.join(picked)}")
    _verify(page, title)
    _channel_comment(page, title, kind, path, text, j.get('_meta', {}))
    # 09.12.2026: и в группах — комментарий с каналом под нашей копией поста (русские, потом украинские)
    if kind in NEWS_KINDS + ('long',) and not j.get('dry'):
        _gc_check(page)                            # 22.12.2026: сначала посмотреть, вышли ли прошлые комментарии
        _group_comments(page, title, text, _groups_of_post(path.name, picked), 'ru', path.name)
        ua_groups = _groups_of_post(path.name, [], ua=True)
        if ua_groups:
            ua_title = title                       # шапка украинской версии — из файла в «Опубликовано\UA»
            try:
                ua_files = sorted((DONE / 'UA').glob(f'* {path.name}'))
                if ua_files:
                    ua_title = fb_clean(_parse(ua_files[-1])[1])[0].split('\n')[0]
            except Exception:
                ua_title = title
            _group_comments(page, ua_title, '', ua_groups, 'ua', path.name)

# ---------- ПЕРВЫЙ КОММЕНТАРИЙ С TELEGRAM-КАНАЛОМ (решение Евгения 19.11.2026 00:28–00:41) ----------
# Сразу после выхода поста в профиле — наш комментарий. Новость (файл «000 …») — только канал новостей,
# ссылку на статью сайта потом дописывает в этот же комментарий задача «FB: ответы на ВСЕ комментарии» (п. 3а).
# Сильный пост и ночной длинный — сайт + канал (вариант 2). Только профиль, в группах не ставим.
# Ошибка здесь пост не трогает: пишем в журнал, задача комментариев догонит. Копия до правки — textposts.py.bak-1911ch
CH_NEWS = ('Хотите видеть все новости и изменения в законах Испании в одном месте, без ленты Facebook? '
           'Они каждый день в моём Telegram-канале: https://t.me/+jQXI5hT-S0I3M2Y0')
CH_STRONG = ('Всё про жизнь и переезд в Испанию — на моём сайте: https://kalmykovgroup.com/fb',
             'Новости Испании каждый день — в Telegram-канале: https://t.me/+_Xe4Lyrwmr5jOGY0')
CH_MARKS = ('t.me/+jQXI5hT', 't.me/+_Xe4Lyrwmr5jOGY0', 'kalmykovgroup.com',
            't.me/+96RzqD_ylsVlM2I8', 't.me/+XwgVaSFMcjQ2Y2Q0')

# 02.12.2026 (решение Евгения): денежная тема — канал экономики ПЕРВОЙ строкой, вторая — канал новостей
# (новость) или сайт (сильный пост). Не больше двух ссылок. Копия до правки — textposts.py.bak-0212econ
CH_ECON_NEWS = 'Цены, свет, бензин, налоги и пенсии в Испании коротко каждый день в канале про экономику: https://t.me/+96RzqD_ylsVlM2I8'
CH_ECON_STRONG = 'Цены, налоги и пенсии в Испании коротко и с цифрами в моём канале про экономику: https://t.me/+XwgVaSFMcjQ2Y2Q0'
CH_NEWS_2 = 'А все новости и законы Испании в другом моём канале: https://t.me/+jQXI5hT-S0I3M2Y0'
MONEY_RE = re.compile(r'подорож|дешев|\bцен[аыуе]\b|\bцены\b|\bсвет[ауе]?\b|электр|бензин|дизел|топлив|зарплат|налог|пенси|ипотек|euribor|еврибор|инфляц|меркадон|ндс|\biva\b|irpf|кредит|пособи|счёт за|счет за|евро в месяц', re.I)

# 02.12.2026 20:08 (решение Евгения «канал экономики на равных с новостным»): под НЕденежной новостью и сильным
# постом каналы чередуются через раз — новости, экономика, новости… Счётчик — файл _каналы_чередование.txt рядом.
# Копия до правки — textposts.py.bak-0212ravno
CH_ECON_ALT_NEWS = ('Цены, налоги, зарплаты и всё, что касается кошелька в Испании, коротко каждый день '
                    'в моём Telegram-канале про экономику: https://t.me/+96RzqD_ylsVlM2I8')
CH_ECON_ALT_STRONG = 'Цены и деньги в Испании каждый день — в Telegram-канале про экономику: https://t.me/+XwgVaSFMcjQ2Y2Q0'
_ALT_FILE = Path(__file__).with_name('_каналы_чередование.txt')

def _next_channel():
    try:
        last = _ALT_FILE.read_text(encoding='utf-8').strip() if _ALT_FILE.exists() else 'econ'
    except Exception:
        last = 'econ'
    nxt = 'news' if last == 'econ' else 'econ'
    try:
        _ALT_FILE.write_text(nxt, encoding='utf-8')
    except Exception:
        pass
    return nxt

def _is_money(title, text):
    head = (title or '') + ' ' + (text or '')[:600]
    return bool(MONEY_RE.search(title or '')) or len(MONEY_RE.findall(head)) >= 3

# 10.12.2026: одна ссылка под постом — сервис, если тема поста понятна. Смотрим только заголовок и начало текста
# (до 300 знаков), чтобы не ловить случайные слова. Порядок важен: сверху самые точные темы.
GO = 'https://kalmykovgroup.com/go/{k}?src=fbpost'
TOPIC_SVC = [
# СНЯТО:expondo     ('(откры(ть|ва\\S*|л\\S*)|оборудован\\S*) (\\S+ ){0,2}(кафе|ресторан|бар([^а-яё]|$)|кофейн|пекарн|салон красоты|мастерск)|оборудован\\S* для (кухн|бизнес|мастерск)', 'expondo',
# СНЯТО:expondo      'Если вы открываете в Испании кафе, мастерскую или салон, оборудование с доставкой можно посмотреть здесь: {u}'),
    ('омологац|гомологац|(подтвер\\S*|признан\\S*) (\\S+ )?диплом|диплом\\S* (врач|медсест|инженер)|(врач|медсестр|инженер)\\S* (\\S+ )?(диплом|не хватает)', 'diplom',
     'Если вы хотите работать в Испании по своей профессии, а диплом ещё не подтверждён, вот помощь с омологацией: {u}'),
    ('переводчик|(при[её]м\\S*|запис\\S*|сходить|пойти) (к|у) врач|языков\\S* барьер', 'perevodchik',
     'Если вам нужно к врачу, в банк или на прописку, а испанского пока не хватает, вот переводчик: {u}'),
    ('автотур|подержанн|пригон|пригна|машин\\S* из (европ|герман|нидерланд|голланд|бельг)|(цены на|рынок) (\\S+ )?(авто|машин)', 'avtotur',
     'Если хотите купить машину в Европе и не хотите ехать за ней в одиночку, посмотрите автотур в Нидерланды и Бельгию: {u}'),
    (r'(отмен|задерж)\S*.{0,20}(рейс|вылет)|забаст\S*.{0,40}(аэропорт|авиа|пилот|ryanair|vueling|iberia)', 'kompensaciya',
     'Если у вас задержали или отменили рейс, проверьте, положена ли вам компенсация, это занимает пару минут: {u}'),
    (r'паром|балеар|майорк|ибиц|менорк|марокк|танжер', 'paromy',
     'Если собираетесь на паром, цены и рейсы всех компаний удобно сравнить в одном месте: {u}'),
    (r'фальяс|фалья|fallas|falles', 'falyas',   # 18.12.2026, после 19.03.2027 вернуть fallasgaid
     'Если собираетесь на Фальяс, отели в Валенсии на 15–20 марта с настоящими ценами можно посмотреть здесь: {u}'),
    (r'ипотек|euribor|еврибор', 'ipoteka',
     'Если думаете об ипотеке в Испании, брокер подберёт банк и поможет даже после отказа: {u}'),
    (r'растамож|украинск\S* номер|перерегистрац', 'rastamozhka',
     'Если нужна растаможка или перерегистрация машины в Испании, вот где помогают: {u}'),
    (r'(?s)^(?=.*(валенси|ганди))(?=.*((снять|сдать|купить|продать|аренд\S*|покупк\S*|продаж\S*) (квартир|жиль|дом)|арендатор|хозяин\S* квартир))', 'zhile',   # 21.12.2026 Сергей
     'Если вы хотите снять, сдать, купить или продать квартиру в Валенсии, оставьте заявку, агент свяжется с вами: {u}'),
    (r'аренд\S* (квартир|жиль|дом)|съ[её]м\S* (квартир|жиль)|арендатор|хозяин\S* квартир|залог за квартир', 'oteli',   # 20.12.2026 (Евгений): продаём отель на первое время, было arendagaid
     'Если вы ещё ищете квартиру, на первые пару недель можно снять отель, цены по всему миру здесь: {u}'),
    (r'внж|временн\S* защит|арраиго|arraigo|гражданств|\bnie\b|\btie\b|extranjer', 'yuristy',
     'Если у вас вопрос по ВНЖ или документам, юрист проконсультирует бесплатно: {u}'),
    (r'страхов\S* (собак|кошк|питом)|ветеринар', 'petplan',
     'Если у вас собака или кошка, вот страховка на лечение и ответственность: {u}'),
    (r'страхов', 'strahovka',
     'Если нужна страховка квартиры, здоровья или жизни, специалист подберёт вариант: {u}'),
    (r'испанск\S* (язык|курс)|курс\S* испанск|языков\S* школ|\bdele\b', 'espanole',
     'Если хотите учить испанский в Валенсии, вот школа, где есть курсы и жильё: {u}'),
    (r'роуминг|\besim\b|сим-карт|мобильн\S* интернет', 'simbye',
     'Если едете за границу, eSIM с интернетом на 15% дешевле по промокоду KALMYKOV: {u}'),
    # ПАУЗА 18.12.2026, Iberdrola в соцсетях ждём ответа Tradedoubler: (r'сч[её]т\S* за (свет|газ|электр)|тариф\S* (на )?(свет|газ|электр)|цен\S* (на )?(свет|газ|электр)|электроэнерг|поставщик\S* (света|газа|электр)|iberdrola|ибердрол', 'iberdrola',
    # 'Если хотите сменить поставщика света или газа, договор с Iberdrola можно оформить онлайн: {u}'),  # 16.12.2026
    (r'отключени\S* (свет|электр)|блэкаут|апагон|apag[oó]n', 'alitech',
     'Если хотите быть готовыми к отключению света, пауэрбанки и зарядки недорого здесь: {u}'),
# СНЯТО:honor     (r'смартфон|нов\S* телефон|купить телефон|honor|хонор|умн\S* час|ноутбук', 'honor',   # 21.12.2026 Awin
# СНЯТО:honor      'Если собираетесь менять телефон, смартфоны, ноутбуки и часы HONOR есть в официальном магазине в Испании: {u}'),
    (r'(^|[^а-яё])поезд|электричк|renfe|ouigo|iryo', 'trainline',   # 20.12.2026
     'Если едете поездом, билеты по Испании и Европе удобно искать в одном месте: {u}'),
    (r'\bvpn\b|\bвпн\b|блокир\S* (сайт|доступ|приложен)|кибератак|хакер|утечк\S* данных', 'vpn',
     'Если у вас не открывается нужный сайт или банк, с этим поможет VPN: {u}'),
    (r'багаж|чемодан|ручн\S* клад', 'bagazh',
     'Если между выселением и рейсом есть время, чемодан можно сдать на хранение: {u}'),
    (r'рейс|авиабилет|самол[её]т|аэропорт|лоукост|ryanair|vueling|iberia|wizz', 'bilety',
     'Если планируете перелёт, дешёвые билеты из Испании удобно искать здесь: {u}'),
    (r'аренд\S* (авто|машин)|прокат\S* (авто|машин)|машин|автомоб|бензин|дизел|заправк', 'avto',
     'Если нужна машина в поездку, аренду авто по Испании и Европе удобно сравнить здесь: {u}'),
    (r'отел|гостиниц|отпуск|туризм|туристы|путешеств', 'oteli',
     'Если планируете поездку, отели по всему миру удобно сравнить здесь: {u}'),
]
# 18.12.2026 («да» Евгения 01:36): своя реклама под любой пост — строка в начале файла поста
#   @реклама: ключ | текст комментария
# ключ — из словаря SERVICES на сайте (kalmykovgroup.com/go/<ключ>), ссылку с меткой робот допишет сам, текст можно не писать.
#   @реклама: нет — только канал. Нет строки — как раньше, по теме текста. Копия до правки — textposts.py.bak-1812rekl
# Под новостями о смерти и трагедиях услуг не ставим, только канал (правило 14.12.2026).
TRAGEDY_RE = re.compile(r'\b(умер(ла|ли)?|скончал\S*|погиб\S*|жертв\S*|траур\S*|теракт\S*|убит\S*|убийств\S*|похорон\S*)\b', re.I)
OWN_AD_TEXT = 'Может пригодиться по этой теме, вот ссылка: {u}'

def _own_ad(meta):
    """None — строки нет, '' — реклама запрещена, иначе готовый текст комментария."""
    raw = (meta or {}).get('реклама', '').strip()
    if not raw:
        return None
    if raw.lower() in ('нет', 'без', '-'):
        return ''
    k, _, t = raw.partition('|')
    k, t = k.strip().lower(), t.strip()
    if not re.fullmatch(r'[a-z0-9-]{2,30}', k):
        log(f"ОШИБКА @реклама: ключ «{k[:30]}» не похож на ключ сайта — беру рекламу по теме")
        return None
    t = t or OWN_AD_TEXT
    if '{u}' not in t:
        t = t.rstrip(' :.') + ': {u}'
    return t.replace('{u}', GO.format(k=k))

TOPIC_SVC = [(re.compile(r, re.I), k, t) for r, k, t in TOPIC_SVC]
CH_MARKS = CH_MARKS + ('kalmykovgroup.com/go/',)

# 18.12.2026 («своя метка у каждого поста, согласен» — Евгений): вместо общей fbpost каждый пост получает свою метку
# fbp<ММДД><буква>: n — новость, s — сильный пост вечером, l — длинный ночной; второй пост того же вида за день — с цифрой (fbp1218n2).
# Клики видны в боте командой /posty, какой метке какой пост — в «Посты\\_служебное\\метки постов.txt»
POST_TAGS = SYS / 'метки постов.txt'

def _post_tag(kind, path, title, svc=''):
    try:
        letter = 'n' if path.name.startswith('000') else ('l' if kind == 'long' else 's')
        base = time.strftime('fbp%m%d') + letter
        old = POST_TAGS.read_text(encoding='utf-8').splitlines() if POST_TAGS.exists() else []
        for ln in old:
            c = [x.strip() for x in ln.split('|')]
            if len(c) > 2 and c[2] == path.name and c[0].startswith(base):
                return c[0]                      # повторный заход с тем же постом — та же метка
        used = {ln.split('|')[0].strip() for ln in old}
        tag, n = base, 2
        while tag in used:
            tag, n = f'{base}{n}', n + 1
        with POST_TAGS.open('a', encoding='utf-8') as f:
            f.write(f"{tag} | {time.strftime('%d.%m.%Y %H:%M')} | {path.name} | {svc} | {(title or '').strip()[:90]}\n")
        return tag
    except Exception as e:
        log(f'метка поста: не вышло ({type(e).__name__}), ставлю общую fbpost')
        return 'fbpost'

def _topic_service(title, text=''):
    head = ((title or '') + ' ' + (text or '')[:300]).lower()
    for rx, k, t in TOPIC_SVC:
        if rx.search(head):
            return t.format(u=GO.format(k=k))
    return None

# 28.12.2026 («да» Евгения 22:46): Facebook иногда показывает комментарий позже 6–9 секунд, и робот слал ложную ошибку
# (пост про креветки, 22:42: комментарий стоял). Смотрим до 40 секунд, потом обновляем страницу и смотрим ещё раз.
# Второй раз комментарий НЕ отправляем, дублей не будет. Поле ввода не считаем: текст в нём ещё не отправлен.
# Копия до правки — textposts.py.bak-2812vidno
SEEN_JS = """(mark) => {
  const dec = t => { try { return decodeURIComponent(t); } catch (e) { return t; } };
  const inBox = n => !!(n && n.closest && n.closest('[role="textbox"], [contenteditable="true"]'));
  for (const a of document.querySelectorAll('a[href]'))
    if (!inBox(a) && (dec(a.href).includes(mark) || (a.innerText || '').includes(mark))) return true;
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const p = w.currentNode.parentElement;
    if (p && !['SCRIPT', 'STYLE'].includes(p.tagName) && !inBox(p) && w.currentNode.data.includes(mark)) return true;
  }
  return false;
}"""

def _comment_seen(page, line, href):
    m = re.search(r'(/go/[a-z0-9-]+|t\.me/\+[\w-]+)', line)
    mark = m.group(1) if m else line[:40]
    def look(sec):
        end = time.time() + sec
        while True:
            try:
                if page.evaluate(SEEN_JS, mark):
                    return True
            except Exception:
                pass                             # страница ещё перерисовывается
            if time.time() >= end:
                return False
            time.sleep(2.5)
    pause(4, 6)
    if look(40):
        return True
    try:
        page.goto(href, wait_until='domcontentloaded')
    except Exception as e:
        log(f'комментарий канал: страница не обновилась ({type(e).__name__}), смотрю, что есть')
    pause(6, 9)
    return look(30)

# 01.01.2027 (решение Евгения: «20 % каналам, не только Threads, а во все комментарии»): раньше без темы всегда шёл канал,
# и каналы стояли под 3 постами из 4. Теперь без темы берём следующую услугу из общего круга (_TH_MONEY в blotato.py),
# каналов не больше 2 из каждых 10. Трагедия, строка «@реклама: нет» и обещанная в тексте ссылка на канал — канал, как раньше.
# Учёт — _реклама_фб.json рядом. Любая ошибка здесь — старое поведение. Копия до правки — *.bak0101dolya
_FB_KRUG = Path(__file__).with_name('_реклама_фб.json')
_OBESHAN_KANAL = re.compile(r'канал[^.\n]{0,60}коммент|коммент[^.\n]{0,60}канал', re.I)

def _krug_20(title, text, svc):
    """(готовый комментарий с услугой или None, 'novosti'/'ekonomika' или None)"""
    try:
        import blotato as B
        head = (title or '') + '. ' + (text or '')[:300]
        if TRAGEDY_RE.search(head) or B._BEZ_REKLAMY.search(head) or _OBESHAN_KANAL.search(text or ''):
            return None, None
        try: u = json.loads(_FB_KRUG.read_text(encoding='utf-8'))
        except Exception: u = {}
        if svc:                                   # тема понятна — услуга по теме, в учёт её всё равно пишем
            u['posl'] = (u.get('posl', []) + [svc.split('/go/')[1].split('?')[0]])[-9:]
            out = svc, None
        else:
            k = B._rekl_klyuch(head, B._TH_MONEY, u)
            out = (None, k) if k in B._KANALY or not k else (B._rekl_tekst(k, 'fbpost', u), None)
        _FB_KRUG.write_text(json.dumps(u, ensure_ascii=False), encoding='utf-8')
        return out
    except Exception as e:
        log(f'круг рекламы под постом: {type(e).__name__}, ставлю как раньше')
        return svc, None

def _channel_comment(page, title, kind, path, text='', meta=None):
    try:
        if kind not in NEWS_KINDS + ('long',):
            return
        is_news = path.name.startswith('000')
        money = _is_money(title, text)
        # 10.12.2026 (Евгений: «Если у поста есть понятная тема, машина, перелёт, аренда, ставим одну ссылку на сервис.
        # Если нет, то просто телеграм-канал новостей»): ОДНА ссылка. Тема ясна по заголовку — сервис по теме
        # (наша короткая /go/ с меткой fbpost). Нет — канал: новости → канал новостей, сильный пост → его ссылка,
        # деньги → канал экономики. Сайт и вторая строка больше не ставятся. Копия до правки — textposts.py.bak-1012one
        svc = _own_ad(meta)                     # 18.12.2026: строка «@реклама: …» в файле поста главнее темы
        if svc is None:
            svc = None if TRAGEDY_RE.search((title or '') + ' ' + (text or '')[:300]) else _topic_service(title, text)
            svc, kan = _krug_20(title, text, svc)      # 01.01.2027: каналы не больше 2 из 10, остальное по кругу услуг
            if kan:
                money = kan == 'ekonomika'
        if svc:
            svc = svc.replace('?src=fbpost', '?src=' + _post_tag(kind, path, title, svc.split('/go/')[1].split('?')[0]))
            lines = [svc]
        elif money:
            lines = [CH_ECON_NEWS if is_news else CH_ECON_STRONG]
        elif is_news:
            lines = [CH_NEWS]
        else:
            lines = [CH_STRONG[1]]
        norm = lambda t: re.sub(r'\s+', ' ', t or '').strip()
        key = re.sub(r'^[^0-9A-Za-zА-Яа-яЁёІіЇїЄєҐґ]+', '', norm(title))[:28]
        page.goto('https://www.facebook.com/me', wait_until='domcontentloaded')
        pause(8, 12)
        href = None
        for _ in range(6):
            href = page.evaluate("""(key) => {
              const norm = t => (t || '').replace(/\\s+/g, ' ');
              for (const a of document.querySelectorAll('[aria-posinset]')) {
                if (!norm(a.innerText).includes(key)) continue;
                const l = [...a.querySelectorAll('a[href]')].map(x => x.href)
                  .find(h => /\\/posts\\/pfbid|story_fbid|\\/permalink\\//.test(h));
                if (l) return l.split('?')[0];
              }
              return null;
            }""", key)
            if href:
                break
            page.mouse.wheel(0, random.randint(700, 1100))
            pause(2, 4)
        if not href:
            log(f"ОШИБКА комментарий канал: пост «{key}» не нашёл в ленте — поставит задача комментариев")
            return
        page.goto(href, wait_until='domcontentloaded')
        pause(8, 12)
        body = page.inner_text('body')
        if any(m in body for m in CH_MARKS):
            log(f"комментарий канал: под «{key}» уже есть наша ссылка — пропускаю")
            return
        tb = page.get_by_role('textbox', name=re.compile('Комментировать как')).last
        tb.wait_for(timeout=30000)
        human_click(page, tb)
        for i, line in enumerate(lines):
            if i:
                page.keyboard.press('Shift+Enter'); time.sleep(0.4)
                page.keyboard.press('Shift+Enter'); time.sleep(0.4)
            page.keyboard.insert_text(line)
            pause(0.8, 1.6)
        got = norm(tb.inner_text())
        if 't.me/+' not in got and '/go/' not in got:
            log(f"ОШИБКА комментарий канал: текст не встал в поле под «{key}» — не отправляю")
            return
        page.keyboard.press('Enter')
        if _comment_seen(page, lines[0], href):
            log(f"ГОТОВО комментарий канал: «{key}» ({'новость' if is_news else 'сильный пост'}, одна ссылка: {'сервис ' + svc.split('/go/')[1].split('?')[0] if svc else ('экономика' if money else 'канал')}) {href}")
        else:
            what = 'ссылкой на товар или услугу (' + svc.split('/go/')[1].split('?')[0] + ')' if svc else 'ссылкой на Telegram-канал'
            log(f"ОШИБКА комментарий канал: пост в профиле Facebook «{norm(title)[:80]}» вышел, а наш комментарий с {what} "
                f"под ним не появился, проверил дважды с обновлением страницы. От вас ничего не нужно, поставит задача комментариев. Пост: {href}")
    except Exception as e:
        log(f"ОШИБКА комментарий канал: {str(e).splitlines()[0][:150] if str(e) else type(e).__name__}")

# ---------- КОММЕНТАРИЙ С TELEGRAM-КАНАЛОМ В ГРУППАХ (решение Евгения 09.12.2026 17:37: «если можно — делай, докручивай робота») ----------
# После выхода поста в группах — наш комментарий с каналом под копией поста в нескольких группах.
# Одна ссылка (только канал), своя пригласительная «FB группы — комментарии», чтобы видеть приток отдельно.
# Осторожно со спамом (19.11.2026 Facebook просил проверку после ~20 ссылок подряд): не больше GC_PER_POST групп
# на пост, не больше GC_DAY за сутки, пауза 40–90 с, сначала проверенные группы. Блок, капча, «checkpoint» —
# стоп до конца дня (файл _группы_комменты.json). Группа с полем «без ссылок» в реестре — пропуск.
# Пост на модерации (не виден на странице «мои публикации в группе») — пропуск. Копия до правки — textposts.py.bak-0912grp
MY_FB_ID = '61576419612412'
# 22.12.2026 (решение Евгения, «делай все 4 пункта»): проверка 244 комментариев — со ссылкой на канал новостей вышли
# 35 из 201 (152 висят у админов), со ссылкой на экономику 42 из 43. Поэтому: новости — БЕЗ ссылки, «ссылка в профиле»
# (слово Евгения 22.12.2026 19:44; запрет на такие слова касается только описаний постов и роликов, не комментариев); ссылка на экономику реже (GC_ECON_*); через 2 часа робот сам смотрит, вышел ли комментарий (_gc_check),
# повис, отклонён или пропал 2 раза подряд — группе «без ссылок»: true. Новые ссылки вместо помеченной не заводить.
# Копия до правки — textposts.py.bak-2212grlinks
GC_ECON = 'https://t.me/+F_5PWfE-6XtlM2Fk'      # канал экономики, ссылка «FB группы — комментарии»
GC_PER_POST, GC_PER_POST_UA, GC_DAY = 4, 3, 20
GC_ECON_POST, GC_ECON_DAY = 2, 4                 # ссылка на экономику: не больше 2 групп на пост и 4 в день, дальше текст без ссылки
GC_CHECK_FILE = Path(__file__).with_name('_группы_проверка.json')   # что ждёт проверки и история по группам
GC_CHECK_AFTER, GC_CHECK_MAX = 2, 25             # часов до проверки; сколько комментариев проверяем за раз
GC_FILE = Path(__file__).with_name('_группы_комменты.json')
GC_RU_NEWS = ('Новости и изменения в законах Испании каждый день собираю в своём Telegram-канале, ссылка в моём профиле',
              'Если хотите получать такие новости про Испанию каждый день, они есть в моём Telegram-канале, ссылка в профиле',
              'Такие новости про Испанию коротко выходят каждый день в моём Telegram-канале «Испания: новости и законы», '
              'ссылка в шапке профиля')
GC_RU_ECON = ('Цены, налоги, зарплаты и пенсии в Испании коротко каждый день в моём канале про экономику: {u}',
              'Если следите за ценами и деньгами в Испании, всё это каждый день в моём Telegram-канале: {u}')
GC_UA_NEWS = ('Новини та зміни в законах Іспанії щодня збираю у своєму Telegram-каналі, посилання в моєму профілі',
              'Якщо хочете отримувати такі новини про Іспанію щодня, вони є в моєму Telegram-каналі, посилання у профілі')
# 28.12.2026 («да» Евгения 22:27): под постом-рассказом (файл не «000 …») слов «такие новости» нет. Человек под «Первой зимой»
# спросил «какие такие новости?», новостей в посте не было. Копия до правки — textposts.py.bak2812rasskaz
GC_RU_STORY = ('О жизни в Испании пишу и в своём Telegram-канале, ссылка в моём профиле',)
GC_UA_STORY = ('Про життя в Іспанії пишу і у своєму Telegram-каналі, посилання в моєму профілі',)
GC_MARKS = tuple(x[:45] for x in GC_RU_NEWS + GC_UA_NEWS + GC_RU_STORY + GC_UA_STORY) + ('t.me/+F_5P',)      # по началу фразы узнаём свой комментарий
GC_STOP_WORDS = ('Действие заблокировано', 'Вы временно заблокированы', 'Подтвердите, что это вы',
                 'подтвердите, что вы', 'Ваш комментарий не опубликован', 'Мы ограничиваем', 'Дія заблокована')

def _gc_state():
    st = _jload(GC_FILE, {})
    today = f'{datetime.date.today():%Y-%m-%d}'
    if st.get('день') != today:
        st = {'день': today, 'сделано': 0, 'стоп': False}
    return st

# Статус комментария по его адресу: висит у админа / отклонён / вышел / пропал. Проверено 22.12.2026 на 244 комментариях
GC_STATUS_JS = """async (u) => {
  const c = new URL(u).searchParams.get('comment_id');
  const r = await fetch(u, {credentials: 'include', headers: {Accept: 'text/html'}});
  const h = await r.text();
  if (!r.ok || !c || h.length < 200000) return 'ошибка';
  if (h.includes('"comment_privacy_value":"PENDING_APPROVAL"')) return 'висит';
  if (/"declined_feedback_text":\\s*\\{/.test(h)) return 'отклонён';
  return h.split('comment_id=' + c + '"').length - 1 >= 4 ? 'вышел' : 'пропал';
}"""
# Адреса своих свежих комментариев в группах — из «Журнала действий» (сверху самые новые)
GC_LINKS_JS = """(marks) => {
  const out = [];
  document.querySelectorAll('a[href*="/groups/"][href*="comment_id="]').forEach(a => {
    let p = a;
    for (let i = 0; i < 14 && p.parentElement; i++) { p = p.parentElement; if (marks.some(m => (p.innerText || '').includes(m))) break; }
    const t = p.innerText || '';
    if (t.length > 900 || !marks.some(m => t.includes(m))) return;
    const u = new URL(a.href), q = u.pathname.split('/').filter(Boolean);
    const c = u.searchParams.get('comment_id');
    if (q[0] === 'groups' && q[2] === 'posts' && c)
      out.push({g: q[1].toLowerCase(), url: 'https://www.facebook.com/groups/' + q[1] + '/posts/' + q[3] + '/?comment_id=' + c});
  });
  return out;
}"""

def _gc_slug(url):
    m = re.search(r'/groups/([^/?]+)', url or '')
    return m.group(1).lower() if m else ''

def _gc_remember(page, posted):
    """Записать адреса только что поставленных комментариев — через 2 часа робот посмотрит, вышли ли они."""
    if not posted:
        return
    try:
        page.goto('https://www.facebook.com/me/allactivity/?category_key=COMMENTSCLUSTER', wait_until='domcontentloaded')
        pause(7, 10)
        found = {}
        for _ in range(4):
            for x in page.evaluate(GC_LINKS_JS, list(GC_MARKS)):
                found.setdefault(x['g'], x['url'])       # первый сверху — самый новый
            if all(set(p['имена']) & set(found) for p in posted):
                break
            page.mouse.wheel(0, random.randint(700, 1000)); pause(2, 3)
        d = _jload(GC_CHECK_FILE, {})
        known = {x['url'] for x in d.get('ждут', [])} | {x.get('url') for h in d.get('история', {}).values() for x in h}
        n = 0
        for p in posted:
            u = next((found[n] for n in p['имена'] if n in found), None)
            if not u or u in known:
                log(f"ГРУППЫ проверка: адрес комментария в «{p['группа']}» не нашёл — этот раз не считаю")
                continue
            d.setdefault('ждут', []).append({'группа': p['группа'], 'url': u, 'вид': p['вид'],
                                             'когда': f'{datetime.datetime.now():%Y-%m-%d %H:%M}'})
            n += 1
        _jsave(GC_CHECK_FILE, d)
        log(f'ГРУППЫ проверка: записал {n} из {len(posted)}, посмотрю через {GC_CHECK_AFTER} ч')
    except Exception as e:
        log(f"ГРУППЫ проверка: адреса не записал — {str(e).splitlines()[0][:120] if str(e) else type(e).__name__}")

def _gc_check(page):
    """Комментарии старше 2 часов: вышли или нет. 2 раза подряд не вышло — группе «без ссылок». Ошибка ничего не ломает."""
    try:
        d = _jload(GC_CHECK_FILE, {})
        now = datetime.datetime.now()
        ripe = [x for x in d.get('ждут', [])
                if now - datetime.datetime.strptime(x['когда'], '%Y-%m-%d %H:%M') >= datetime.timedelta(hours=GC_CHECK_AFTER)]
        if not ripe or _gc_state().get('стоп'):
            return
        if not re.match(r'https://www\.facebook\.com/', page.url or ''):
            page.goto('https://www.facebook.com/', wait_until='domcontentloaded'); pause(5, 8)
        hist, cnt = d.setdefault('история', {}), {}
        for x in ripe[:GC_CHECK_MAX]:
            try: s = page.evaluate(GC_STATUS_JS, x['url'])
            except Exception: s = 'ошибка'
            pause(2, 4)
            if s == 'ошибка':
                x['попыток'] = x.get('попыток', 0) + 1
                if x['попыток'] < 3:
                    cnt[s] = cnt.get(s, 0) + 1
                    continue                              # в следующий раз ещё раз
            d['ждут'].remove(x)
            cnt[s] = cnt.get(s, 0) + 1
            if s == 'ошибка':
                _jsave(GC_CHECK_FILE, d)
                continue                                  # не узнали — группу за это не наказываем
            h = hist.setdefault(x['группа'], [])
            h.append({'когда': x['когда'], 'вид': x['вид'], 'url': x['url'], 'итог': s})
            del h[:-6]
            if s != 'вышел' and len(h) >= 2 and h[-2]['итог'] != 'вышел':
                try: again = page.evaluate(GC_STATUS_JS, h[-2]['url'])      # прошлый админ мог одобрить позже
                except Exception: again = 'ошибка'
                pause(2, 4)
                if again == 'вышел':
                    h[-2]['итог'] = 'вышел'
                elif again != 'ошибка':
                    reg = _jload(GROUPS, {})
                    if x['группа'] in reg and not reg[x['группа']].get('без ссылок'):
                        reg[x['группа']]['без ссылок'] = True
                        reg[x['группа']]['без ссылок почему'] = f"{now:%d.%m.%Y} робот: 2 раза подряд не вышло ({h[-2]['итог']}, {s})"
                        _jsave(GROUPS, reg)
                        log(f"ГРУППЫ проверка: в «{x['группа']}» 2 раза подряд не вышло ({h[-2]['итог']}, {s}) — больше комментарий туда не ставлю")
            _jsave(GC_CHECK_FILE, d)
        _jsave(GC_CHECK_FILE, d)
        log('ГРУППЫ проверка: ' + ', '.join(f'{k} {v}' for k, v in cnt.items()))
    except Exception as e:
        log(f"ГРУППЫ проверка: сбой {str(e).splitlines()[0][:120] if str(e) else type(e).__name__}")

def _gc_lines(name, lang='ru'):
    if (name or '').startswith('000'):
        return GC_UA_NEWS if lang == 'ua' else GC_RU_NEWS
    return GC_UA_STORY if lang == 'ua' else GC_RU_STORY

def _group_comments(page, title, text, groups, lang='ru', name='000'):
    """Комментарий с каналом под нашей копией поста в группах. Ошибка здесь ничего не ломает — только журнал."""
    try:
        groups = [g for g in (groups or []) if g]
        if not groups:
            return
        st = _gc_state()
        if st.get('стоп'):
            log('ГРУППЫ коммент: сегодня стоп (был блок или проверка) — пропускаю')
            return
        money = lang == 'ru' and _is_money(title, text)
        reg = _jload(GROUPS, {})
        order = {'проверенная': 0, 'средняя': 1, 'малая': 2, 'тест': 3}
        cands = [g for g in groups if reg.get(g, {}).get('ссылка') and not reg.get(g, {}).get('без ссылок')]
        cands.sort(key=lambda g: (order.get(reg[g].get('статус'), 9), groups.index(g)))
        limit = GC_PER_POST_UA if lang == 'ua' else GC_PER_POST
        norm = lambda t: re.sub(r'\s+', ' ', t or '').strip()
        key = re.sub(r'^[^0-9A-Za-zА-Яа-яЁёІіЇїЄєҐґ]+', '', norm(title))[:28]
        done_here, econ_here, posted = 0, 0, []
        for g in cands:
            if done_here >= limit or st['сделано'] >= GC_DAY:
                break
            econ = money and econ_here < GC_ECON_POST and st.get('эко', 0) < GC_ECON_DAY
            if econ:
                line = random.choice(GC_RU_ECON).format(u=GC_ECON)
            else:
                line = random.choice(_gc_lines(name, lang))
            mark = 't.me/+F_5P' if econ else line[:45]
            url = reg[g]['ссылка'].split('?')[0].rstrip('/') + f'/user/{MY_FB_ID}/'
            try:
                page.goto(url, wait_until='domcontentloaded')
                pause(7, 11)
                body = page.inner_text('body')
                if 'checkpoint' in page.url or any(w in body for w in GC_STOP_WORDS):
                    st['стоп'] = True; _jsave(GC_FILE, st)
                    log(f'ГРУППЫ коммент: Facebook показал блок или проверку в «{g}» — стоп на сегодня')
                    return
                art = None
                for _ in range(3):
                    loc = page.locator('[role="article"]').filter(has_text=key)
                    if loc.count():
                        art = loc.first; break
                    page.mouse.wheel(0, random.randint(600, 900)); pause(2, 3)
                if art is None:
                    log(f'ГРУППЫ коммент: в «{g}» поста «{key}» не видно (модерация или не вышел) — пропуск')
                    continue
                if any(m in art.inner_text() for m in CH_MARKS + ('t.me/+guWg',) + GC_MARKS):
                    log(f'ГРУППЫ коммент: в «{g}» наш комментарий уже есть — пропуск')
                    continue
                tb = art.get_by_role('textbox', name=re.compile('Комментировать как|Коментувати як|Comment as'))
                if not tb.count():
                    log(f'ГРУППЫ коммент: в «{g}» нет поля комментария (закрыты) — пропуск')
                    continue
                tb = tb.first
                tb.scroll_into_view_if_needed(timeout=8000)
                human_click(page, tb)
                pause(0.8, 1.6)
                page.keyboard.insert_text(line)
                pause(1, 2)
                if mark not in norm(tb.inner_text()):
                    log(f'ГРУППЫ коммент: текст не встал в поле в «{g}» — не отправляю')
                    page.keyboard.press('Control+A'); page.keyboard.press('Delete')
                    continue
                page.keyboard.press('Enter')
                pause(6, 9)
                body = page.inner_text('body')
                if any(w in body for w in GC_STOP_WORDS):
                    st['стоп'] = True; _jsave(GC_FILE, st)
                    log(f'ГРУППЫ коммент: после отправки в «{g}» Facebook показал блок — стоп на сегодня')
                    return
                if mark in body:
                    done_here += 1; st['сделано'] += 1
                    if econ:
                        econ_here += 1; st['эко'] = st.get('эко', 0) + 1
                    _jsave(GC_FILE, st)
                    # 23.12.2026: в реестре адрес группы бывает номером, а Facebook пишет именем (canaryua) — берём оба
                    names = [_gc_slug(url)]
                    try: names += [_gc_slug(h) for h in art.evaluate("a => [...a.querySelectorAll('a[href*=\"/groups/\"][href*=\"/posts/\"]')].map(x => x.href)")]
                    except Exception: pass
                    posted.append({'группа': g, 'имена': [n for n in dict.fromkeys(names) if n], 'вид': 'экономика' if econ else 'новости'})
                    log(f"ГОТОВО ГРУППЫ коммент: «{key}» в «{g}» ({'экономика, ссылка' if econ else 'новости, без ссылки'}{', UA' if lang == 'ua' else ''}), за день {st['сделано']}")
                else:
                    log(f'ГРУППЫ коммент: после Enter комментария не видно в «{g}» — не повторяю')
            except Exception as e:
                log(f"ГРУППЫ коммент: «{g}» — сбой {str(e).splitlines()[0][:120] if str(e) else type(e).__name__}")
            pause(40, 90)
        _gc_remember(page, posted)
    except Exception as e:
        log(f"ОШИБКА ГРУППЫ коммент: {str(e).splitlines()[0][:150] if str(e) else type(e).__name__}")

def _groups_of_post(path_name, picked, ua=False):
    """Куда ушёл пост: «Поделиться в группах» (picked) или шапкой (шапка_группы.json: первая + группы)."""
    if picked and not ua:
        return list(picked)
    rec = _jload(HEAD_MARK, {}).get(path_name + (' UA' if ua else ''))
    if not rec:
        return []
    return [rec.get('первая')] + list(rec.get('группы') or [])

def _crosspost(kind, text, path, meta):
    """После выхода в Facebook — задание в «Соцсети» (Threads; коротыш ещё X и Bluesky). «@соцсети: нет» — не копировать."""
    try:
        nets = CROSS.get(kind)
        if not nets or meta.get('соцсети', '').lower().startswith('нет'):
            return
        # 30.12.2026 (Евгений: «чтобы больше такого не было»): пост «один отель, две цены» в Threads ставит otel.yml
        # с картинкой и ссылкой. Копия отсюда давала второй такой же пост
        if path.stem.startswith('00 Отель'):
            log(f"СОЦСЕТИ: «{path.stem[:40]}» не копирую, соцсети у отеля ставит otel.yml")
            return
        zhdet = SOCIAL / '_ждёт'              # 01.01.2027: выжимку пишет tools/vyzhimka.py на GitHub, через 3 ч без неё blotato.py шлёт запасной
        zhdet.mkdir(parents=True, exist_ok=True)
        stamp = f'{datetime.datetime.now():%Y-%m-%d_%H%M}'
        polnyy = threads_text(text, meta)
        korotko = _threads_500(polnyy)
        zapas = {'threads': korotko}
        if len(text) <= 260:                  # короткий пост целиком влезает и в X, и в Bluesky
            zapas.update(twitter=text, bluesky=text)
        task = {'name': f'{kind} {path.stem}', 'sozdan': f'{datetime.datetime.now():%Y-%m-%d %H:%M}', 'polnyy': polnyy, 'zapas': zapas}
        (zhdet / f'{stamp} {kind} {path.stem[:40]}.json').write_text(
            json.dumps(task, ensure_ascii=False, indent=1), encoding='utf-8')
        log(f"СОЦСЕТИ: {kind} «{path.stem[:40]}» → {', '.join(nets)}")
    except Exception as e:
        log(f"соцсети: задание не создано ({str(e)[:120]})")

def _verify(page, title):
    # 12.11.2026: лента профиля грузит посты не сразу (ложные «не видно»).
    # Сначала журнал действий «Ваши публикации, фото и видео» — там пост виден сразу,
    # потом лента профиля с прокруткой. Текст сравниваем без лишних пробелов.
    import re as _re
    norm = lambda t: _re.sub(r'\s+', ' ', t or '').strip()
    key = norm(title)[:25]
    urls = ['https://www.facebook.com/me/allactivity?category_key=MANAGEPOSTSPHOTOSANDVIDEOS',
            'https://www.facebook.com/me']
    for _ in range(3):
        for url in urls:
            try:
                page.goto(url, wait_until='domcontentloaded')
                pause(8, 12)
                for _s in range(4):
                    if key in norm(page.inner_text('body')):
                        return
                    page.mouse.wheel(0, random.randint(900, 1400))
                    pause(2, 4)
            except Exception as e:
                log(f'проверка поста: {url[:45]} — {str(e)[:80]}')
        pause(20, 40)
    raise RuntimeError('пост опубликован, но в ленте профиля его не видно — проверить вручную (повторно НЕ публикую)')
