# Facebook, личный профиль: отложенный Reels (видео + обложка + текст + время)
import datetime, re
import random, time
from common import pause, read_pack, human_click, human_type, warm_up, log, fb_clean, fb_note_comment, fb_short, caption_problems

MONTHS = ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря']

def publish(page, j, folder):
    # 10.11.2026: окно робота на время публикации РАЗВЁРНУТО (как у текстовых постов). Свёрнутое окно
    # страница видит как скрытую (document.hidden) — загрузка и клики в скрытой вкладке выдают робота.
    import textposts
    textposts._window(page, 'normal')
    try:
        _publish(page, j, folder)
    finally:
        textposts._window(page, 'minimized')

def _publish(page, j, folder):
    # 10.11.2026: задание может указать своё видео и обложку (рилс-объявление аренды из папки карусели):
    # "video": "shorts.mp4", "cover_file": "01.jpg", "groups": [названия групп], "dry": true — проверка без публикации
    video = folder / j['video'] if j.get('video') else _find_video(folder)
    cover = folder / j.get('cover_file', 'обложка.jpg')
    # 22.12.2026 (Евгений): Facebook тоже срезает верх обложки — берём сдвинутую «обложка инста.jpg», если она лежит в папке
    if not j.get('cover_file') and (folder / 'обложка инста.jpg').exists():
        cover = folder / 'обложка инста.jpg'
    text = j.get('text') or read_pack(folder)
    # 14.11.2026 (Евгений): ссылок в тексте FB нет — Telegram-канал строкой «…ссылка в первом комментарии»
    text, cut = fb_clean(text)
    # 18.11.2026: без служебного блока и таймкодов, коротко (FB советует 100–200, максимум 400, до 3 хэштегов).
    # Текст из задания (лонги) раньше шёл как есть — теперь тоже через эту чистку.
    text = fb_short(text)
    # 26.11.2026 (Евгений): в группах из PHONE_GROUPS по правилам группы в объявлении обязателен телефон
    text = _add_phone(text, j)
    bad = caption_problems(text)
    if bad:
        raise RuntimeError('в подписи служебные строки, не публикую: ' + ' | '.join(bad))
    if cut and not j.get('dry'):
        fb_note_comment(text.split('\n')[0], cut, f"рилс {folder.name}")
    # 07.11.2026 (решение Евгения): каждый раз по-разному, как человек — то быстро за пару минут,
    # то полистал ленту, то «отвлёкся» на звонок посреди публикации
    style = random.choices(['быстро', 'обычно', 'с отвлечением'], weights=[30, 45, 25])[0]
    stop_at = random.choice(['после загрузки', 'перед текстом', 'перед кнопкой']) if style == 'с отвлечением' else None
    log(f"FB манера: {style}{' (' + stop_at + ')' if stop_at else ''} — {folder.name}")
    if style == 'быстро':
        if random.random() < 0.5:
            warm_up(page, short=True)
    else:
        warm_up(page, short=False, profile=random.random() < 0.3)
    _open_create(page)
    pause(3, 6) if style == 'быстро' else pause(5, 12)
    _upload_video(page, video)
    _wait_uploaded(page)
    _distract(page, stop_at, 'после загрузки')
    for step in (1, 2):                            # два экрана «Далее» до описания
        _press_next(page, folder, step)
    if cover.exists() and j.get('cover', True):
        try:
            _set_cover(page, cover)
        except Exception as e:
            log(f"обложка не поставилась ({folder.name}): {str(e).splitlines()[0][:150]}")
            try: page.screenshot(path=str(folder.parent / '_задания' / f'обложка {folder.name}.png'))
            except Exception: pass
            if not _close_cover_dialog(page):
                for _ in range(2):
                    c = page.get_by_text('Отмена', exact=True)
                    if c.count(): human_click(page, c.last); pause(2, 3)
                    if not _cover_open(page): break
    _distract(page, stop_at, 'перед текстом')
    _type_text(page, text)
    if style == 'обычно' and random.random() < 0.3:
        pause(20, 90)                              # перечитал текст
    _distract(page, stop_at, 'перед кнопкой')
    # 25.11.2026 (Евгений): рилсы в группы НЕ публикуем, кроме объявлений аренды (папка «Аренда <код>»)
    if j.get('groups') and not _groups_allowed(j, folder):
        log(f"группы убраны: рилс не объявление аренды (решение 25.11.2026) — {getattr(folder, 'name', folder)}")
        j['groups'] = []
    if j.get('groups') or j.get('dry'):
        _pick_groups(page, j, folder)
    if j.get('mode') == 'live':                    # с 08.11.2026 все рилсы — сразу
        _publish_now(page, j, folder, text)
        return
    human_click(page, page.get_by_text('Настройки планирования', exact=True).first)
    _set_date(page, j['date'])
    j['time_set'] = _set_time(page, j['time'])
    _debug(page, f"перед планированием {folder.name[:30]}")
    human_click(page, page.get_by_role('button', name='Запланировать на будущее').last)
    pause(2, 4)
    human_click(page, page.get_by_role('button', name='Запланировать', exact=True).last)
    pause(15, 25)
    _debug(page, f"после планирования {folder.name[:30]}")
    _verify(page, text.split('\n')[0][:40], j['time_set'])

def _open_create(page):
    """28.12.2026: Facebook отдал «Sorry, something went wrong» и рилс 335 не вышел. Пробуем до 4 раз с паузой 1–2 мин.
    До загрузки видео ещё ничего не сделано, поэтому повтор дубля не даёт."""
    why = ''
    for n in range(4):
        try:
            page.goto('https://www.facebook.com/reels/create', wait_until='domcontentloaded')
            t = page.inner_text('body')[:600]
            if 'something went wrong' not in t.lower():
                return
            why = 'страница «Sorry, something went wrong»'
        except Exception as e:
            why = str(e).splitlines()[0][:100] if str(e) else type(e).__name__
        if n < 3:
            log(f"FB не открылся ({why}) — попробую ещё раз ({n + 2} из 4)")
            time.sleep(random.uniform(60, 120))
    raise RuntimeError(f'Facebook не открылся: {why}')

def _distract(page, stop_at, here):
    """«Отвлёкся» на 2–6 минут, иногда при этом мышь чуть уходит в сторону."""
    if stop_at != here:
        return
    sec = random.uniform(120, 360)
    log(f"FB: пауза {int(sec // 60)} мин {int(sec % 60)} с ({here})")
    t0 = time.time()
    while time.time() - t0 < sec:
        time.sleep(random.uniform(20, 60))
        try:
            page.mouse.move(random.randint(200, 1200), random.randint(150, 800), steps=random.randint(10, 25))
        except Exception:
            pass

def delete_scheduled(page, key):
    """Удалить отложенный рилс из «Запланированных» (переход 07.11.2026). True — удалён или его там уже нет."""
    url = 'https://www.facebook.com/professional_dashboard/content/content_library/?filter=SCHEDULED'
    page.goto(url, wait_until='domcontentloaded'); pause(8, 12)
    k = key.strip()[:25]
    if k not in page.inner_text('body'):
        pause(5, 8); page.reload(wait_until='domcontentloaded'); pause(8, 12)
        if k not in page.inner_text('body'):
            log(f"FB удаление: в «Запланированных» не вижу «{k}» — считаю, что её там нет")
            return True
    # кнопка «…» в строке этого ролика: поднимаемся от текста к строке, ищем кнопку меню
    box = page.evaluate(r"""(k) => {
        const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let n; while ((n = w.nextNode())) { if (n.textContent.includes(k)) break; }
        if (!n) return null;
        let el = n.parentElement;
        const re = /ещё|еще|действ|параметр|more|опци/i;
        for (let i = 0; i < 14 && el; i++, el = el.parentElement) {
            const bs = [...el.querySelectorAll('[role="button"],button')].filter(b => {
                const l = (b.getAttribute('aria-label') || '') + ' ' + (b.innerText || '');
                return re.test(l) || /^\s*(…|\.\.\.)\s*$/.test(b.innerText || '');
            });
            // строка ролика — первый контейнер ровно с одной кнопкой меню; больше одной — это уже весь список,
            // жать нельзя (можно удалить чужой ролик) — лучше ошибка и ручное удаление
            if (bs.length === 1) { const r = bs[0].getBoundingClientRect(); return {x: r.x + r.width / 2, y: r.y + r.height / 2}; }
            if (bs.length > 1) return null;
        }
        return null;
    }""", k)
    if not box:
        _debug(page, f"удаление нет меню {k[:20]}")
        return False
    page.mouse.move(box['x'] + random.uniform(-60, 60), box['y'] + random.uniform(-40, 40), steps=random.randint(8, 15))
    pause(0.3, 0.8)
    page.mouse.click(box['x'], box['y'], delay=random.randint(60, 160)); pause(2, 4)
    item = page.get_by_text('Удалить публикацию', exact=True)
    if not item.count():
        item = page.get_by_role('menuitem').filter(has_text='Удалить')
    if not item.count():
        _debug(page, f"удаление нет пункта {k[:20]}")
        page.keyboard.press('Escape')
        return False
    human_click(page, item.first)
    pause(2, 4)
    dlg = page.locator('[role="dialog"]').last
    btn = dlg.get_by_role('button', name='Удалить', exact=True) if dlg.count() else page.get_by_role('button', name='Удалить', exact=True)
    if not btn.count():
        btn = page.get_by_text('Удалить', exact=True)
    if not btn.count():
        _debug(page, f"удаление нет кнопки {k[:20]}")
        page.keyboard.press('Escape')
        return False
    human_click(page, btn.last)
    pause(8, 12)
    for _ in range(3):
        page.reload(wait_until='domcontentloaded'); pause(8, 12)
        if k not in page.inner_text('body'):
            return True
        pause(15, 25)
    _debug(page, f"удаление не ушла {k[:20]}")
    return False

NEXT_WAIT = 5 * 60      # 06.11.2026: сколько ждать, пока «Далее» станет активной (идёт проверка авторских прав)
NEXT_TRIES = 3          # сколько раз жать «Далее», если следующий экран не появился
NEXT_SCREEN = 60        # сколько секунд ждать следующий экран после клика

class NextStuck(RuntimeError):
    pass

def _wait_uploaded(page):
    """Ждём, пока видео загрузится. 06.11.2026: окно стояло с «Проверка на наличие контента, защищенного
    авторским правом» и без надписи «можно публиковать» — робот висел на ней до 20 минут и «Далее» не жал.
    Теперь: надпись появилась — дальше; нет — после 8 минут идём к «Далее» (её активность ждём отдельно)."""
    import time
    t0 = time.time()
    while time.time() - t0 < 20 * 60:
        if page.is_closed():                          # 31.12.2026: окно закрыли — не ждём 20 минут впустую
            raise RuntimeError('окно робота закрыто во время загрузки')
        try:
            if page.get_by_text('можно публиковать').count():
                pause(3, 6); return
        except Exception:
            pass
        if time.time() - t0 > 8 * 60 and _next_btn(page) is not None and _next_enabled(_next_btn(page)):
            log("FB: «можно публиковать» не появилось за 8 мин, «Далее» активна — иду дальше")
            return
        time.sleep(5)
    log("FB: видео грузится больше 20 мин — пробую «Далее»")

def _next_btn(page):
    for loc in (page.locator('[role="dialog"]').get_by_role('button', name='Далее', exact=True),
                page.get_by_role('button', name='Далее', exact=True),
                page.get_by_role('button', name='Далее')):
        try:
            if loc.count():
                return loc.last
        except Exception:
            pass
    return None

def _next_enabled(btn):
    try:
        if btn.get_attribute('aria-disabled') == 'true' or btn.get_attribute('disabled') is not None:
            return False
        return btn.is_visible() and btn.is_enabled()
    except Exception:
        return False

def _screen_sig(page):
    """Чем отличается текущий экран окна Reels: заголовки + есть ли поле описания."""
    try:
        dlg = page.locator('[role="dialog"]').last
        if not dlg.count():
            return ('нет окна',)
        heads = tuple(h.strip() for h in dlg.get_by_role('heading').all_inner_texts() if h.strip())[:4]
        btns = tuple(sorted({b.strip() for b in dlg.get_by_role('button').all_inner_texts()
                             if b.strip() in ('Назад', 'Далее', 'Запланировать', 'Опубликовать', 'Поделиться',
                                              'Редактировать', 'Настройки планирования')}))
        return heads + btns + (('поле описания',) if _on_text_screen(page) else ())
    except Exception:
        return ('?',)

def _on_text_screen(page):
    try:
        return page.locator('[role="dialog"] [contenteditable="true"][role="textbox"]').count() > 0
    except Exception:
        return False

def _press_next(page, folder, step):
    """Жмём «Далее» только когда она активная (не aria-disabled), ждём до 5 минут.
    Следующий экран не появился за 60 с — жмём ещё раз, до 3 попыток, каждую пишем в журнал.
    После 3 неудач — закрываем окно и даём ошибку: слот остаётся свободным, planner поставит повтор."""
    import time
    for attempt in range(1, NEXT_TRIES + 1):
        if page.is_closed():                          # 31.12.2026: окно закрыли — не ждём «Далее» 15 минут
            raise RuntimeError('окно робота закрыто, ролик не поставлен')
        if _on_text_screen(page):                  # уже экран описания — «Далее» больше не нужна
            return
        t0 = time.time()
        btn = _next_btn(page)
        while (btn is None or not _next_enabled(btn)) and time.time() - t0 < NEXT_WAIT:
            time.sleep(5)
            btn = _next_btn(page)
        if btn is None or not _next_enabled(btn):
            _debug(page, f"далее неактивна {step} {folder.name[:25]}")
            log(f"FB: «Далее» (экран {step}) {NEXT_WAIT // 60} мин неактивна — {folder.name}")
            if attempt == NEXT_TRIES:
                break
            continue
        before = _screen_sig(page)
        human_click(page, btn)
        t1 = time.time()
        while time.time() - t1 < NEXT_SCREEN:
            time.sleep(3)
            if _screen_sig(page) != before:
                pause(2, 4)
                return
        _debug(page, f"далее не сработало {step}-{attempt} {folder.name[:25]}")
        if attempt < NEXT_TRIES:
            log(f"FB: «Далее» не сработало, жму ещё раз ({attempt}) — экран {step}, {folder.name}")
    try:
        page.keyboard.press('Escape'); pause(1, 2)
        page.goto('about:blank')
    except Exception:
        pass
    raise NextStuck(f'FB: «Далее» не сработало {NEXT_TRIES} раза (экран {step}) — окно закрыл, ролик не поставлен, '
                    f'повтор на следующем запуске')

def _publish_now(page, j, folder, text):
    """Рилс выходит сразу кнопкой «Опубликовать» (тест «сразу против отложки», 04.11.2026).
    После клика повторов нет — чтобы не задвоить ролик. Проверка мягкая: не нашли — только запись в журнал."""
    _debug(page, f"перед публикацией сразу {folder.name[:30]}")
    # 18.11.2026: 17.11 Facebook показал красное «Длина статуса не должна превышать 2 500 символов», кнопка
    # «Отправить» была серой, а робот всё равно записал «ГОТОВО». Теперь красная ошибка в окне = ОШИБКА в журнал.
    err = _dialog_error(page)
    if err:
        raise RuntimeError(f'Facebook не даёт опубликовать: «{err}» — ролик НЕ вышел')
    btn = None
    # 07.11.2026: в окне Reels кнопка выхода имеет aria-label «Отправить» (над ней «Настройки планирования —
    # Опубликовать сейчас»). Первая такая кнопка скрытая и неактивная (aria-hidden, aria-disabled) — её не берём.
    live_btn = ':not([aria-hidden="true"]):not([aria-disabled="true"])'
    for sel in (f'[role="dialog"] [aria-label="Отправить"]{live_btn}', f'[aria-label="Отправить"][role="button"]{live_btn}'):
        b = page.locator(sel)
        if b.count():
            btn = b.last; break
    for name in ('Опубликовать', 'Поделиться', 'Отправить'):
        if btn is not None:
            break
        b = page.locator('[role="dialog"]').get_by_role('button', name=name, exact=True)
        if not b.count():
            b = page.get_by_role('button', name=name, exact=True)
        if b.count():
            btn = b.last; break
    if btn is None:
        raise RuntimeError('не вижу кнопку «Опубликовать» — ролик НЕ вышел, поставить вручную')
    human_click(page, btn)
    j['time_set'] = f"{datetime.datetime.now():%H:%M}"
    log(f"FB СРАЗУ: нажал «Опубликовать» в {j['time_set']} (по плану {j['time']}) — {folder.name}")
    pause(20, 30)
    _debug(page, f"после публикации сразу {folder.name[:30]}")
    err = _dialog_error(page)
    if err:
        raise RuntimeError(f'после нажатия Facebook пишет: «{err}» — ролик НЕ вышел, окно не закрылось')
    key = text.split('\n')[0][:25].strip()
    url = ('https://www.facebook.com/professional_dashboard/content/content_library/'
           '?filter=PUBLISHED&post_types[0]=REELS&sort_by=DATE')
    for _ in range(4):
        try:
            page.goto(url, wait_until='domcontentloaded'); pause(10, 15)
            if key in page.inner_text('body'):
                log(f"FB СРАЗУ: ролик виден в опубликованных — {key}")
                return
        except Exception:
            pass
        pause(40, 70)
    log(f"FB СРАЗУ: в опубликованных пока не вижу (обработка?) — проверить — {key}")

ERR_MARKS = ('Длина статуса', 'Сократите его', 'Произошла ошибка', 'Что-то пошло не так')

def _dialog_error(page):
    """Красная ошибка в открытом окне Reels («Длина статуса…», «Не удалось…»). Пустая строка — ошибок нет."""
    try:
        d = page.locator('[role="dialog"]')
        if not d.count():
            return ''
        t = d.last.inner_text(timeout=3000)
        own = d.last.locator('[contenteditable="true"][role="textbox"]')
        own = own.last.inner_text(timeout=3000) if own.count() else ''
    except Exception:
        return ''
    for ln in t.split('\n'):
        if ln.strip() and ln.strip() in own:      # строки нашей же подписи не считаем
            continue
        if any(m in ln for m in ERR_MARKS):
            return ln.strip()[:150]
    return ''

def _upload_video(page, video):
    """Видео в окно «Создание видео Reels». Сначала прямо в поле файла (надёжно),
    если его нет — через клик по «Добавить видео»."""
    inp = page.locator('[role="dialog"] input[type="file"]')
    if not inp.count():
        inp = page.locator('input[type="file"][accept*="video"]')
    if not inp.count():
        inp = page.locator('input[type="file"]')
    if inp.count():
        inp.first.set_input_files(str(video))
        pause(1, 3)
        return
    for target in (page.get_by_text('Добавить видео', exact=True).first,
                   page.get_by_text('или перетащить сюда').first):
        try:
            with page.expect_file_chooser(timeout=20000) as fc:
                human_click(page, target)
            fc.value.set_files(str(video)); pause(1, 3); return
        except Exception:
            pause(2, 4)
    raise RuntimeError('не получилось загрузить видео в окно Reels')

def _text_box(page):
    """Поле описания именно в окне создания ролика (не комментарий фонового рилса)."""
    box = page.locator('[role="dialog"] [contenteditable="true"][role="textbox"]')
    if not box.count():
        raise RuntimeError('не вижу поле описания в окне Reels')
    return box.last

def _type_text(page, text):
    key = text.strip().split('\n')[0][:20]
    for attempt in range(2):
        if _cover_open(page):                      # окно миниатюры перекрывает поле — сначала закрыть
            _close_cover_dialog(page)
        box = _text_box(page)
        human_click(page, box)
        pause(0.5, 1)
        if attempt and box.inner_text().strip():   # стираем только внутри поля описания
            box.press('Control+A'); box.press('Delete'); pause(1, 2)
        _enter_text(page, text)
        pause(3, 6)
        if key in _text_box(page).inner_text():
            return
        log(f"текст не встал в поле описания, попытка {attempt + 1}")
    _debug(page, 'текст')
    raise RuntimeError('текст не встал в поле описания — ролик не ставлю')

def _enter_text(page, text):
    """07.11.2026: как Евгений — чаще вставляет готовый текст из Telegram целиком, иногда первую строку печатает.
    Вставка — построчно (insert_text), перенос — Shift+Enter, чтобы строки не слиплись."""
    lines = text.split('\n')
    if random.random() < 0.4:
        human_type(page, lines[0])
        rest = lines[1:]
        if rest:
            page.keyboard.press('Shift+Enter')
    else:
        rest = lines
    pause(0.5, 2)
    for i, ln in enumerate(rest):
        if ln:
            page.keyboard.insert_text(ln)
        if i < len(rest) - 1:
            page.keyboard.press('Shift+Enter')
        time.sleep(random.uniform(0.02, 0.08))

def _find_video(folder):
    # готовый ролик — .mp4 с «!!!» в начале имени; .mp4 без «!!!» — сырой, его не трогаем
    ready = sorted(f for f in folder.glob('*.mp4') if f.name.startswith('!!!'))
    if ready:
        return ready[0]
    if (folder / 'видео.mp4').exists():
        return folder / 'видео.mp4'
    raise RuntimeError(f'в папке {folder.name} нет готового ролика (.mp4 с «!!!» в начале)')

def _set_cover(page, cover):
    human_click(page, page.get_by_text('Редактировать', exact=True).first)
    pause(2, 4)
    # кнопка «Загрузить» (а не надпись «Загрузить свою миниатюру»)
    # 20.11.2026: окно выбора файла не открылось (Timeout filechooser) — сначала кладём файл прямо в поле
    # миниатюры (input[type=file] с картинками в окне), окно выбора — только запасной путь, 2 попытки
    done = False
    for sel in ('[role="dialog"] input[type="file"][accept*="jpg"]', '[role="dialog"] input[type="file"][accept*="image"]',
                'input[type="file"][accept*="jpg"]', 'input[type="file"][accept*="image"]'):
        try:
            inp = page.locator(sel)
            if inp.count():
                inp.last.set_input_files(str(cover)); done = True; break
        except Exception:
            pass
    if not done:
        btn = page.get_by_role('button', name='Загрузить', exact=True)
        if not btn.count():
            btn = page.get_by_text('Загрузить', exact=True)
        for attempt in range(2):
            try:
                with page.expect_file_chooser(timeout=20000) as fc:
                    human_click(page, btn.last)
                fc.value.set_files(str(cover)); done = True; break
            except Exception:
                if attempt: raise
                pause(3, 5)
    pause(6, 10)
    if not _close_cover_dialog(page):
        raise RuntimeError('окно миниатюры не закрылось после «Сохранить»')

def _cover_open(page):
    t = page.get_by_text('Редактирование миниатюры', exact=True)
    try:
        return t.count() > 0 and t.first.is_visible()
    except Exception:
        return False

def _close_cover_dialog(page):
    """Жмёт «Сохранить» именно в окне «Редактирование миниатюры» и ждёт, пока оно закроется."""
    for _ in range(4):
        if not _cover_open(page):
            return True
        dlg = page.locator('[role="dialog"]').filter(has_text='Редактирование миниатюры').last
        b = dlg.get_by_text('Сохранить', exact=True) if dlg.count() else page.get_by_text('Сохранить', exact=True)
        if not b.count():
            b = page.get_by_role('button', name='Сохранить')
        try:
            human_click(page, b.last)
        except Exception:
            pass
        pause(3, 6)
    return not _cover_open(page)

def _set_date(page, date):
    """Выбор даты в «Настройки планирования» (29.10.2026).
    У клеток календаря FB нет aria-label: дата — скрытый текст «Пятница, 30 октябрь 2026 г.» (месяц в именительном).
    Заголовок месяца — «октябрь 2026 г.». Листаем к нужному месяцу в нужную сторону, жмём только активную клетку
    (не aria-disabled) и проверяем, что поле «Дата» поменялось. Даты дальше лимита FB серые — тогда ошибка, а не чужой день."""
    d = datetime.date.fromisoformat(date)
    if d == datetime.date.today():
        return
    nom = ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август',
           'сентябрь', 'октябрь', 'ноябрь', 'декабрь']
    human_click(page, page.get_by_text('Дата', exact=True).first)
    pause(1, 2)
    grid = page.locator('[role="grid"][aria-label="Выбор даты"]')
    if not grid.count():
        grid = page.locator('[role="grid"]')
    cell_re = re.compile(rf',\s*{d.day}\s+{nom[d.month-1]}\s+{d.year}\b')
    head_re = re.compile(r'(' + '|'.join(nom) + r')\s+(\d{4})\s*г')
    for _ in range(14):
        cell = grid.locator('[role="gridcell"]:not([aria-disabled="true"])').filter(has_text=cell_re)
        if cell.count():
            human_click(page, cell.first); pause(1, 2)
            try:
                shown_val = ' '.join(page.locator('input').evaluate_all('els => els.map(e => e.value)'))
            except Exception:
                shown_val = ''
            log(f"FB дата выбрана: {d.isoformat()} (в полях: {shown_val[:80]})")
            if str(d.day) not in shown_val:
                _debug(page, 'дата')
                raise RuntimeError(f'после клика поле «Дата» не показывает {d.day} (видно «{shown_val[:60]}»)')
            return
        if grid.locator('[role="gridcell"][aria-disabled="true"]').filter(has_text=cell_re).count():
            _debug(page, 'дата')
            raise RuntimeError(f'дата {d:%d.%m.%Y} в календаре Facebook серая (дальше лимита) — не ставлю')
        # какой месяц показан: по заголовку, иначе по первой «живой» клетке
        shown = None
        try:
            txt = page.locator('[role="dialog"], body').last.inner_text()
            m = head_re.search(txt)
            if m: shown = (int(m.group(2)), nom.index(m.group(1)) + 1)
        except Exception:
            pass
        want = (d.year, d.month)
        back = shown is not None and shown > want
        btn = page.locator('[aria-label*="редыдущий месяц"]' if back else '[aria-label*="ледующий месяц"]')
        if not btn.count():
            break
        human_click(page, btn.first); pause(1, 2)
    _debug(page, 'дата')
    raise RuntimeError(f'не смог выбрать дату {d:%d.%m.%Y} в календаре Facebook (скрин «дата» в «шаги»)')

def _set_time(page, hhmm):
    """Ставит нужное время; если Facebook его уже не даёт — ближайшее доступное после него.
    Сначала пробует выпадающий список, если его нет — вводит время в поле вручную."""
    def options():
        o = page.get_by_role('option')
        if not o.count():
            o = page.get_by_text(re.compile(r'^\d{1,2}:\d{2}$'))
        t = [x.strip() for x in o.all_inner_texts()]
        return o, [x for x in t if re.fullmatch(r'\d{1,2}:\d{2}', x)]
    # 1) клик по полю «Время» (по самому полю, не только по надписи)
    field = page.locator('[role="combobox"], input').filter(has_text=re.compile(r'\d{1,2}:\d{2}'))
    targets = [page.get_by_text('Время', exact=True).first]
    inp = page.locator('input[value*=":"]')
    if inp.count():
        targets.append(inp.last)
    opts, times = None, []
    for t in targets:
        try:
            human_click(page, t)
        except Exception:
            continue
        pause(1, 2)
        opts, times = options()
        if times:
            break
    if times:
        key = lambda t: tuple(map(int, t.split(':')))
        later = [t for t in times if key(t) >= key(hhmm)]
        pick = min(later, key=key) if later else min(times, key=key)
        if pick != hhmm:
            log(f"время {hhmm} уже недоступно, ставлю ближайшее: {pick}")
        human_click(page, opts.nth(times.index(pick)) if len(times) == opts.count() else page.get_by_text(pick, exact=True).last)
        return pick
    # 2) списка нет — вводим время в поле
    _debug(page, 'время')
    if not inp.count():
        raise RuntimeError('не вижу ни списка, ни поля времени в «Настройках планирования»')
    human_click(page, inp.last)
    page.keyboard.press('Control+A'); pause(0.3, 0.8)
    human_type(page, hhmm)
    pause(1, 2)
    page.keyboard.press('Enter'); pause(1, 2)
    got = inp.last.input_value().strip()
    if got != hhmm:
        log(f"время: ввёл {hhmm}, в поле {got}")
        if not re.fullmatch(r'\d{1,2}:\d{2}', got):
            raise RuntimeError(f'время не встало (в поле «{got}»)')
    return got

def _debug(page, name):
    """Скрин и разметка окна для разбора, в «_задания\\шаги»."""
    try:
        from common import QUEUE
        d = QUEUE / 'шаги'; d.mkdir(exist_ok=True)
        stamp = datetime.datetime.now().strftime('%m%d_%H%M')
        page.screenshot(path=str(d / f'{stamp} {name}.png'))
        dlg = page.locator('[role="dialog"]').last
        html = dlg.inner_html() if dlg.count() else page.content()
        (d / f'{stamp} {name}.html').write_text(html[:300000], encoding='utf-8')
    except Exception:
        pass

def _verify(page, first_line, hhmm=None):
    url = 'https://www.facebook.com/professional_dashboard/content/content_library/?filter=SCHEDULED'
    for _ in range(3):                            # после «Запланировать» Facebook сам перебрасывает страницу
        try:
            page.goto(url, wait_until='domcontentloaded'); break
        except Exception:
            pause(10, 15)
    key = first_line.strip()[:25]
    for attempt in range(4):                      # Facebook показывает новый ролик не сразу
        pause(8, 12)
        body = page.inner_text('body')
        if key in body:
            if hhmm:
                # время стоит в строке «Запланировано • Сегодня в 08:20» ПОСЛЕ всего текста поста,
                # а текст бывает длиннее 400 знаков (23.10.2026 из-за этого была ложная ошибка) — ищем первую такую строку
                rest = body[body.find(key):]
                ln = re.search(r'Запланировано\s*•?\s*[^\n]{0,40}\n?[^\n]{0,40}', rest)
                log(f"FB отложка: {(ln.group(0) if ln else '?').replace(chr(10), ' ')} — {key}")
                m = re.search(r'Запланировано[^\n]{0,60}?в\s(\d{1,2}:\d{2})', rest) or re.search(r'в\s(\d{1,2}:\d{2})', rest)  # \s — у FB бывает неразрывный пробел
                got = m.group(1) if m else None
                if not got or got.zfill(5) != hhmm.zfill(5):
                    raise RuntimeError(f'ролик запланирован, но не на {hhmm}, а на {got or "?"} — поправить время вручную')
            return
        pause(30, 60)
        page.reload(wait_until='domcontentloaded')
    raise RuntimeError('не нашёл ролик в «Запланированных» — проверить вручную')


class DryRun(Exception):
    pass

# 26.11.2026 (решение Евгения): группы, где по правилам в каждом объявлении нужен номер телефона.
# Админ «Валенсия. Комнаты…» (Надежда Ткачева) 26.11 попросила указать телефон. Список групп — в проекте
# «FB — группы, где в объявлении обязателен телефон (с 26.11.2026)»
PHONE_LINE = 'Телефон и WhatsApp: +34 624 916 605'
PHONE_GROUPS = [
    'Валенсия. Комнаты. Квартиры. Аренда. Продажа.',   # админ просит телефон (26.11.2026)
    'Доска объявлений. Валенсийское сообщество.',       # правило 4: в объявлении контактная информация
]
# Группы, где номера телефонов в публикациях ЗАПРЕЩЕНЫ (только в личку): если телефон дописан — их убираем
NO_PHONE_GROUPS = [
    'ВАЛЕНСИЯ ПО-РУССКИ',
]

def _norm_g(s):
    return re.sub(r'\s+', ' ', str(s)).strip().lower().rstrip('.')

def _add_phone(text, j):
    groups = [_norm_g(g) for g in (j.get('groups') or [])]
    need = [g for g in PHONE_GROUPS if _norm_g(g) in groups]
    has = '624 916 605' in text or '624916605' in text
    if not need and not has:
        return text
    bad = [_norm_g(g) for g in NO_PHONE_GROUPS]
    if j.get('groups') and any(_norm_g(g) in bad for g in j['groups']):
        j['groups'] = [g for g in j['groups'] if _norm_g(g) not in bad]
        log("группа «ВАЛЕНСИЯ ПО-РУССКИ» убрана: там номера телефонов в публикациях запрещены")
    if has:
        return text
    log(f"телефон дописан в конец текста — группа требует номер: {need[0]}")
    return text.rstrip() + '\n\n' + PHONE_LINE

def _groups_allowed(j, folder):
    """25.11.2026: группы у рилса — только у объявления аренды: kind «arenda» и папка «Аренда <код>».
    Рилсы тематических каруселей тоже идут с kind «arenda», но папка у них другая — им групп нет."""
    name = getattr(folder, 'name', str(folder)).strip().lower()
    return j.get('kind') == 'arenda' and name.startswith('аренда')

JS_PICKER_CHECKED = r"""() => {
  const dlg = [...document.querySelectorAll('[role=dialog]')].find(d => d.innerText.includes('Публикация в группах'));
  if (!dlg) return -1;
  return dlg.querySelectorAll('[aria-checked="true"], input[type=checkbox]:checked').length;
}"""

def _pick_groups(page, j, folder):
    """10.11.2026: группы отмечаются прямо в окне Reels при публикации («Поделиться в группах»),
    как текстовые посты. Список групп — в задании ("groups"). Не вышло отметить — рилс всё равно
    публикуется, в журнал пишется «ГРУППЫ НЕ ВЫБРАНЫ» (Claude потом раскидает репостом).
    "dry": true — дойти до списка групп, записать, что видно, закрыть окно без публикации."""
    import textposts
    want = list(j.get('groups') or [])
    name = getattr(folder, 'name', str(folder))
    dlg = page.locator('[role="dialog"]').last
    btn = dlg.get_by_text('Поделиться в группах', exact=True)
    if not btn.count():
        btn = page.get_by_text('Поделиться в группах', exact=True)
    if not btn.count():
        _debug(page, f"нет поделиться в группах {name[:25]}")
        log(f"ГРУППЫ НЕ ВЫБРАНЫ: в окне Reels нет пункта «Поделиться в группах» — {name}")
        if j.get('dry'):
            _discard_reel(page); raise DryRun()
        return
    human_click(page, btn.last); pause(3, 5)
    try:
        available = textposts._load_picker(page)
    except Exception as e:
        _debug(page, f"окно групп не то {name[:25]}")
        log(f"ГРУППЫ НЕ ВЫБРАНЫ: окно выбора групп не распознано ({str(e).splitlines()[0][:80]}) — {name}")
        if j.get('dry'):
            _discard_reel(page); raise DryRun()
        _close_picker(page)
        return
    if j.get('dry'):
        log(f"окно групп рилса, все {len(available)}: {'; '.join(available)}")
        try: log(f"окно групп рилса: отмечено до наших кликов — {page.evaluate(JS_PICKER_CHECKED)}")
        except Exception: pass
    picked, miss = [], []
    for g in want:
        r = _find_row(page, g)
        if not r:
            miss.append(g); log(f'группа не нашлась в окне Reels (и поиском): {g}'); continue
        if j.get('dry'):
            picked.append(r['name']); continue
        if not r['checked']:
            x = r['x'] + r['w'] * random.uniform(0.3, 0.7)
            y = r['y'] + r['h'] * random.uniform(0.35, 0.65)
            page.mouse.move(x, y, steps=random.randint(10, 18)); pause(0.2, 0.6)
            page.mouse.click(x, y, delay=random.randint(60, 150)); pause(0.8, 2.0)
        r2 = page.evaluate(JS_ROW_FUZZY, g)
        if r2 and r2['checked']:
            picked.append(r['name'])
        else:
            log(f'не отметилась группа: {g}')
    _clear_search(page)
    if j.get('dry'):
        try: log(f"ПРОВЕРКА: отмечено групп перед закрытием — {page.evaluate(JS_PICKER_CHECKED)}")
        except Exception: pass
        log(f"ПРОВЕРКА рилс+группы без публикации: сразу в окне {len(available)} групп; из задания найдено "
            f"{len(picked)} из {len(want)}{'; нет: ' + '; '.join(miss) if miss else ''} — {name}")
        _debug(page, f"проверка групп рилса {name[:25]}")
        _discard_reel(page); raise DryRun()
    _close_picker(page)
    j['groups_done'] = picked
    log(f"РИЛС + группы в окне: отмечено {len(picked)} из {len(want)}: {'; '.join(picked)}"
        f"{' | нет: ' + '; '.join(miss) if miss else ''} — {name}")

# окно «Публикация в группах» сразу показывает ~20 групп; остальные — через поиск «Поиск групп» (10.11.2026)
JS_ROW_FUZZY = r"""(want) => {
  const norm = s => (s || '').toLowerCase().replace(/[\ufeff]/g, '').replace(/[^0-9a-zа-яёіїєґ]+/gi, '');
  const dlg = [...document.querySelectorAll('[role=dialog]')].find(d => d.innerText.includes('Публикация в группах'));
  if (!dlg) return null;
  const w = norm(want);
  // 14.11.2026: в результатах поиска строка устроена иначе — поднимаемся вверх, пока не найдём текст,
  // имя — первая НЕпустая строка; сравниваем со всеми строками текста (раньше имя было пустым — «Привет, Испания !» не находилась)
  const rows = [...dlg.querySelectorAll('input[type=checkbox]')].map(b => {
    let row = b.closest('[role=button]') || b.parentElement.parentElement;
    for (let i = 0; i < 6 && row && !(row.innerText || '').trim(); i++) row = row.parentElement;
    const lines = (row && row.innerText || '').replace(/\ufeff/g, '').split('\n').map(x => x.trim()).filter(Boolean);
    const nm = lines[0] || '';
    return {b, row, nm, n: norm(nm), ns: lines.map(norm)};
  }).filter(r => r.row);
  const r = rows.find(r => r.n === w || r.ns.includes(w))
         || rows.find(r => w.length > 8 && r.ns.some(x => x.length > 8 && (x.startsWith(w) || w.startsWith(x))));
  if (!r) return null;
  r.row.scrollIntoView({block: 'center'});
  const box = r.row.getBoundingClientRect();
  return {name: r.nm, x: box.x, y: box.y, w: box.width, h: box.height,
          checked: r.b.checked || r.b.getAttribute('aria-checked') === 'true'};
}"""

def _search_box(page):
    for sel in ('input[placeholder="Поиск групп"]', 'input[aria-label="Поиск групп"]',
                '[role="dialog"] input[placeholder*="оиск"]', '[role="dialog"] input[aria-label*="оиск"]',
                '[role="dialog"] input[type="search"]'):
        box = page.locator(sel)
        if box.count():
            try: box.first.scroll_into_view_if_needed(timeout=5000)
            except Exception: pass
            return box.first
    try:
        info = page.evaluate("""() => [...document.querySelectorAll('input, [contenteditable=true], [role=searchbox], [role=combobox]')]
          .filter(e => e.getBoundingClientRect().width > 0)
          .map(e => [e.tagName, e.type || '', e.getAttribute('placeholder') || '', e.getAttribute('aria-label') || '', e.getAttribute('role') || ''].join('/')).slice(0, 15)""")
        log('окно групп: не вижу поле «Поиск групп»; поля на странице: ' + ' | '.join(info))
    except Exception:
        log('окно групп: не вижу поле «Поиск групп»')
    return None

def _clear_search(page):
    box = _search_box(page)
    if box is not None:
        try:
            human_click(page, box); box.press('Control+A'); box.press('Delete'); pause(1.5, 3)
        except Exception:
            pass

def _find_row(page, g):
    r = page.evaluate(JS_ROW_FUZZY, g)
    if r:
        pause(0.5, 1.5); return page.evaluate(JS_ROW_FUZZY, g)
    box = _search_box(page)
    if box is None:
        return None
    human_click(page, box)
    box.press('Control+A'); box.press('Delete'); pause(0.5, 1)
    words = re.sub(r'[^\w\s]', ' ', g).split()
    # 14.11.2026: пробуем по очереди 3 слова, 2 слова, одно самое длинное слово (без знаков препинания)
    tries = []
    for q in (' '.join(words[:3])[:28], ' '.join(words[:2])[:28], max(words, key=len) if words else ''):
        if q and len(q) >= 3 and q not in tries:
            tries.append(q)
    r = None
    for i, q in enumerate(tries):
        if i:
            human_click(page, box); box.press('Control+A'); box.press('Delete'); pause(0.5, 1)
        human_type(page, q)
        pause(3, 5)
        r = page.evaluate(JS_ROW_FUZZY, g)
        if r:
            if i:
                log(f"поиск: «{g}» нашлась по «{q}»")
            break
        try:
            seen = page.evaluate(JS_SEEN)
            log(f"поиск «{q}»: в списке {len(seen)}: {'; '.join(seen[:6])}")
        except Exception:
            pass
    return r

JS_SEEN = r"""() => {
  const dlg = [...document.querySelectorAll('[role=dialog]')].find(d => d.innerText.includes('Публикация в группах'));
  if (!dlg) return [];
  return [...dlg.querySelectorAll('input[type=checkbox]')].map(b => {
    let row = b.closest('[role=button]') || b.parentElement.parentElement;
    for (let i = 0; i < 6 && row && !(row.innerText || '').trim(); i++) row = row.parentElement;
    return ((row && row.innerText) || '').split('\n').map(x => x.trim()).filter(Boolean)[0] || '(пусто)';
  });
}"""

def _close_picker(page):
    b = page.get_by_role('button', name='Готово', exact=True)
    if b.count():
        human_click(page, b.last); pause(2, 4)

def _discard_reel(page):
    """Закрыть окно Reels без публикации (проверка)."""
    for _ in range(3):
        page.keyboard.press('Escape'); pause(1, 2)
        for nm in ('Выйти', 'Не сохранять', 'Удалить', 'Закрыть'):
            b = page.get_by_role('button', name=nm, exact=True)
            if b.count():
                try: human_click(page, b.last); pause(1, 2)
                except Exception: pass
    try: page.goto('about:blank')
    except Exception: pass
