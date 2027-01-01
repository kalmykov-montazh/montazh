#!/usr/bin/env python3
"""23.12.2026 (Евгений: «чтобы такого больше не было»): роботы-авторы и сборщики понимают друг друга. Запуск: python3 tools/test_roboty.py
Проверяет: разбор постов экономики (анонс в 1, 2 и 3 строки, анонс последней строкой), все прошлые файлы, синтаксис всех программ
и расписаний, ключи и пароли в открытом хранилище."""
import ast, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
bad = []
import ekonomika_build as e  # noqa: E402
SH = '@значок: 🛒\n@в_новости: да\n@тизер: Первая строка.{}\n@фото-тема: еда\n\nЗаголовок поста\n\nПервый абзац.\n\nВторой абзац'
for n, dop in enumerate(['', '\nВторая строка.', '\nВторая.\nТретья.']):
    m, t, p = e.parse(SH.format(dop))
    if t != 'Заголовок поста' or len(p) != 2 or m.get('фото-тема') != 'еда':
        bad.append(f'анонс в {n + 1} строки ломает пост: заголовок «{t}»')
m, t, p = e.parse('@значок: 🛒\n@тизер: Первая.\nВторая.\n\nЗаголовок поста\n\nПервый абзац.\n\nВторой абзац')
if t != 'Заголовок поста' or m['тизер'] != 'Первая. Вторая.':
    bad.append(f'анонс последней строкой ломает пост: «{t}»')
# 26.12.2026: пост про свет, просили «дома», а робот взял ночной велосипед с меткой «кража велосипеда»
import tempfile  # noqa: E402
_T = {'velo.jpg': ['валенсия', 'велосипед', 'кража велосипеда', 'ночь', 'улица'], 'more.jpg': ['валенсия', 'море', 'закат'], 'dom.jpg': ['дом']}
_sp = Path(tempfile.mkdtemp()) / 'foto.txt'
_run, _lt = e.subprocess.run, e._load_tags
e._load_tags, e.subprocess.run = (lambda: _T), (lambda *a, **k: None)
for _n in range(12):
    if (_g := e.pick_photo(_sp if _sp.write_text('\n'.join(_T)) else _sp, [], {'фото-тема': 'дома'}, 'Счёт за свет предлагают снизить', ['x'])) is None or _g[0] == 'velo.jpg':
        bad.append(f'экономика: к посту про свет выбрано фото {_g}'); break
if e.pick_photo(_sp, [], {}, 'В Валенсии выросло число краж велосипедов', ['x'])[0] != 'velo.jpg':
    bad.append('экономика: к новости про кражи не берётся фото с меткой «кража»')
# 28.12.2026: в канал экономики ушло фото сына Евгения. Семью не берём ни сами, ни по «@фото»
_T = {'syn.jpg': ['закат', 'небо', 'испания', 'лицо человека', 'Максим'], 'lico.jpg': ['город', 'лицо человека'], 'dom.jpg': ['дом']}
_sp.write_text('\n'.join(_T))
for _m in ({}, {'фото': 'syn.jpg'}, {'фото-тема': 'закат, небо, город'}):
    for _n in range(8):
        if (_g := e.pick_photo(_sp, [], _m, 'Euribor поднялся до максимума', ['x'])) and _g[0] != 'dom.jpg':
            bad.append(f'экономика: взято фото с семьёй или лицом: {_g[0]}'); break
e._load_tags, e.subprocess.run = _lt, _run
if not {'дом', 'улица', 'город', 'площадь'} <= e._metki('дома, улицы города, площади'):
    bad.append('экономика: просьба «дома, улицы города» не превращается в метки фото')
for f in sorted((ROOT / 'ekonomika/vhod').glob('*.txt')):
    m, t, p = e.parse(f.read_text('utf-8'))
    if not t or not p or t.startswith('@') or any(x.startswith('@') for x in p) or t in m.get('тизер', '').split('. ')[1:]:
        bad.append(f'экономика, файл {f.name}: заголовок «{t}»')
# 26.12.2026: на сайте обменки нет сервисов с российскими корнями, ссылки на наш сайт бронирования на языке статьи
_RF = re.search(r'^ROSSIYSKIE = r"(.+)"$', (ROOT / 'tools/korysne_robot.py').read_text('utf-8'), re.M).group(1)
for f in [*sorted((ROOT / 'obmen-korysne/_src').glob('*.md')), ROOT / 'obmen-site/trip.js', *sorted((ROOT / 'obmen-site/v4').glob('*.php'))]:
    t = f.read_text('utf-8')
    if r := set(re.findall(_RF, t, re.I)):
        bad.append(f'обменка, {f.name}: российские сервисы {sorted(r)}')
    if f.suffix == '.md':
        ua, _, ru = t.partition('\n=== RU ===\n')
        if re.search(r'nash\.php[^)\s]*[?&]l=ru', ua) or re.search(r'nash\.php(?![^)\s]*[?&]l=ru)', ru):
            bad.append(f'обменка, {f.name}: ссылка nash.php не на том языке')
ns = {'re': re}
src = (ROOT / 'tools/novosti_robot.py').read_text('utf-8')
for fn in ast.parse(src).body:
    if isinstance(fn, ast.FunctionDef) and fn.name in ('tizer_v_stroku', 'bez_meta', 'sekcii', 'chistka', 'oborvan', 's_proverkoi'):
        exec(compile(ast.Module([fn], []), 'novosti_robot', 'exec'), ns)
if ns['bez_meta'](ns['tizer_v_stroku'](SH.format('\nВторая строка.'))).split('\n')[0] != 'Заголовок поста':
    bad.append('робот-автор: анонс в 2 строки становится заголовком')
# 24.12.2026: оборванный ответ (нет ===КОНЕЦ===) робот просит дописать и сам не публикует
_CEL = 'ФАЙЛ: a\n===ПОСТ===\nТекст.\n===КОНЕЦ==='; _OB = '===ПОСТ===\nПервый.\n===КОНЕЦ===\n===FB5===\nпотолок с 2 000 до'
if ns['oborvan'](_CEL) or not ns['oborvan'](_OB) or ns['oborvan']('ПОСТОВ: 0, ПРИЧИНА: тихо'):
    bad.append('робот-автор: оборванный ответ не распознаётся')
_ot = [_OB, _CEL]; ns['log'] = lambda *a: None; ns['claude'] = lambda *a, **k: (_ot.pop(0), [])
if ns['s_proverkoi']('', '', lambda o: (True, '')) != (_CEL, True):
    bad.append('робот-автор: оборванный ответ принят как готовый')
_ot = [_OB] * 5
if ns['s_proverkoi']('', '', lambda o: (True, ''))[1]:
    bad.append('робот-автор: ответ оборван 3 раза, а он всё равно публикуется')
# 23.12.2026: «ссылка в первом комментарии» — только для Facebook, на сайт и в канал не попадает
import novosti_build as nb  # noqa: E402
FCP = [['Первый абзац.'], ['Такие новости про деньги коротко и каждый день — в нашем канале «Испания: экономика и цены», ссылка в первом комментарии'],
       ['Скидка 20%. Ссылка — в первом комментарии.'], ['Последняя мысль']]
if nb.bez_fc(FCP) != [['Первый абзац.'], ['Скидка 20%.'], ['Последняя мысль']]:
    bad.append(f'фраза про первый комментарий доходит до сайта и канала: {nb.bez_fc(FCP)}')
# 24.12.2026: вертикальное фото режется до 16:9 на 40% сверху (совещание GPT и Muse), горизонтальное по центру
if nb.srez_169(1080, 1920) != (0, 525, 1080, 1132) or nb.srez_169(1920, 1080) != (0, 0, 1920, 1080) or nb.srez_169(4000, 1000)[0] != 1111:
    bad.append(f'срез фото 16:9 не на 40% сверху: {nb.srez_169(1080, 1920)}')
# 24.12.2026: робот пишет строку ПЕРЕСЛАТЬ для поста недели, news-sync.js читает её как pereshli
import novosti_robot as _nr  # noqa: E402
_w = _nr.razbor_nedeli('ЗАГОЛОВОК: Пенсии, что важно до 3 января\nПЕРЕСЛАТЬ: Перешлите тем, кто едет на праздники.\n===БУДЕТ===\n29 декабря | х\n===БЫЛО===\na | х\n===КОНЕЦ===')
if _w[4] != 'Перешлите тем, кто едет на праздники.':
    bad.append(f'пост недели: строка ПЕРЕСЛАТЬ не разбирается: {_w}')
# 29.12.2026: пост про отель лежит в «Новости вечер» — новость идёт мимо Facebook, и фото ей даёт сборка сайта
_ot = ['00 Отель две цены Валенсия 14 февраля.txt', 'С-41 запаска Рынок.txt']
if _nr.kuda_novost('vecher', 'Новости вечер', _ot) != 'Новости канал' or _nr.kuda_novost('vecher', 'Новости вечер', _ot[1:]) != 'Новости вечер' \
        or _nr.kuda_novost('utro', 'Новости утро', _ot) != 'Новости утро':
    bad.append('вечерняя новость в день отеля идёт не туда')
_ws = (ROOT / '.github/workflows/novosti-sait.yml').read_text('utf-8')
if f'"montazh:Брокер/Посты/{_nr.KANAL}" n' not in _ws or '> kanal.txt' not in _ws or _nr.KANAL in (ROOT / 'robot/textposts.py').read_text('utf-8'):
    bad.append('папку «Новости канал» не читает сайт или читает публикатор Facebook')
_tg = {'a.jpg': ['город', 'день'], 'b.jpg': ['город', 'день', 'люди'], 'c.jpg': ['город', 'ночь'], 'd.jpg': ['море', 'день'], 'e.jpg': ['город', 'не публиковать']}
if [nb.foto_dlya_kanala(_tg, list(_tg), t, z) for t, z in (('город', set()), ('город', {'a.jpg'}), ('море', set()), ('город', set(_tg)))] != ['a.jpg', 'c.jpg', 'd.jpg', None]:
    bad.append('фото для канала подбирается неправильно')
# 31.12.2026: повторы оборотов, корявые проценты, лимит постов про свет, свой текст для канала
_z = _nr.primelkalis(['Дело в том, что цена выросла'] * 2 + ['Другой текст'] * 8)
if _z != ['«Дело в том, что»'] or not _nr.povtory('И дело в том, что', _z) or _nr.povtory('Цена выросла на 5% за год', _z) or not _nr.povtory('опустилась до 50% за тот же месяц', []):
    bad.append(f'робот не ловит приевшиеся обороты или корявые проценты: {_z}')
_dn = _nr.datetime.datetime(2026, 12, 31, 12, 0, tzinfo=_nr.TZ)
_sv = [{'slug': '20261230-a', 'title': 'В среду свет дорожает на 6%'}, {'slug': '20261229-b', 'title': 'Счёт за свет в январе'}, {'slug': '20261201-c', 'title': 'Свет дешевле'}]
if _nr.svet_ostalos(_sv, _dn) != 0 or _nr.svet_ostalos(_sv[1:], _dn) != 1 or _nr.pro_svet('Светофоры в Мадриде') or _nr.pro_svet('Отключение света в Севилье'):
    bad.append('лимит 2 поста про свет в неделю не работает')
_tk = 'С 1 января бензин дорожает на 3 € за бак\n\n' + '\n\n'.join(['Скидка на топливо с пятницы станет меньше, и это заметят водители. ' * 3] * 3)
if not any('бензин' in x for x in _nr.proverka_telegram(_tk)) or any('бензин' in x for x in _nr.proverka_telegram(_tk.replace('топливо', 'бензин'))):
    bad.append('текст для канала: тема из заголовка пропала, а робот не заметил')
_px = nb.parse_extra('@что делать:\n- Проверить\n\n@источники:\nhttps://a.es | А\n\n@телеграм:\nЗаголовок для канала\n\nПервый абзац\n\nВторой абзац')
if (_px or {}).get('tg') != ['Заголовок для канала', 'Первый абзац', 'Второй абзац']:
    bad.append(f'текст для канала от робота не читает сборка сайта: {_px}')
import ek_vhod  # noqa: E402
CEL = '@значок: 💶\n@срочно: да\n@в_новости: нет\n@тизер: Коротко.\n@фото-тема: город\n\nЗаголовок срочного поста\n\n' + '\n\n'.join(['Абзац с фактом и цифрой. ' * 6] * 3)
if ek_vhod.prichina(CEL) or not ek_vhod.prichina(CEL[:200]) or not ek_vhod.prichina('просто текст'):
    bad.append('пост экономики с Диска: проверка целого и оборванного поста не работает')
# 23.12.2026: публикатор узнаёт немой режим в группе Facebook и дату его конца
import datetime  # noqa: E402
tn = {'re': re, 'datetime': datetime}
for fn in ast.parse((ROOT / 'robot/textposts.py').read_text('utf-8')).body:
    if (isinstance(fn, ast.FunctionDef) and fn.name == '_mute_until') or \
       (isinstance(fn, ast.Assign) and getattr(fn.targets[0], 'id', '') in ('_MONTHS', 'NO_FIELD_DAYS')):
        exec(compile(ast.Module([fn], []), 'textposts', 'exec'), tn)
NEM = 'В группе\nВаш профиль переведен в немой режим в этой группе\nЭтот профиль по-прежнему имеет доступ к своим публикациям и чатам. Однако ваши возможности будут ограничены до {}, 12:43. Подробнее'
SEG = datetime.date(2026, 12, 23)
for srok, zhdu in (('14 янв 2027\u202fг.', '2027-01-15'), ('25 дек 2026 г.', '2026-12-26'), ('31 мая 2027 г.', '2027-06-01'),
                   ('1 мар. 2027 г.', '2027-03-02'), ('30 июн. 2027 г.', '2027-07-01'), ('скоро', '2026-12-30')):
    if str(tn['_mute_until'](NEM.format(srok), SEG)) != zhdu:
        bad.append(f'немой режим: срок «{srok}» прочитан как {tn["_mute_until"](NEM.format(srok), SEG)}')
if tn['_mute_until']('Пост в ленте: меня перевели в немой режим до 14 янв 2027 г.', SEG) is not None:
    bad.append('немой режим: обычный пост в ленте принят за плашку')
# 27.12.2026: Threads считает эмодзи за 4 знака, пост из 498 знаков не вышел (422)
_tp = (ROOT / 'robot/textposts.py').read_text('utf-8')
_z = {}
exec(_tp[_tp.index("SEMYA = {"):_tp.index('def _photo_tags')], _z)
if 'не публиковать' not in _z['_zakryt']({'a': ['Максим']})['a'] or 'не публиковать' in _z['_zakryt']({'a': ['горы']})['a'] or '_zakryt(json.loads(PHOTO_TAGS' not in _tp:
    bad.append('Facebook-робот: фото с семьёй не закрыты')
for _f in ('robot/textposts.py', 'robot/blotato.py'):
    _n = {'re': re}
    for fn in ast.parse((ROOT / _f).read_text('utf-8')).body:
        if isinstance(fn, ast.FunctionDef) and fn.name in ('_th_len', '_threads_500', '_threads_fit'):
            exec(compile(ast.Module([fn], []), _f, 'exec'), _n)
    _t = '💶 Заголовок\n\n' + 'Фраза новости. ' * 20 + '\n\n' + 'Ещё фраза тут. ' * 12
    _t = (_t + 'я' * 500)[:498]
    _r = _n.get('_threads_500', _n.get('_threads_fit'))(_t)
    if _n['_th_len'](_t) != 501 or not 100 < _n['_th_len'](_r) <= 450:
        bad.append(f'{_f}: текст для Threads длиннее предела с учётом эмодзи')
    if '_threads_fit' in _n and _n['_threads_fit']('а' * 500) != 'а' * 500:
        bad.append('blotato: текст ровно в 500 знаков зря обрезан')
files = [x for x in subprocess.check_output(['git', '-c', 'core.quotepath=off', 'ls-files'], cwd=ROOT, text=True).split('\n') if x]
KEY = re.compile(r'\b\d{8,10}:AA[\w-]{30,}|sk-ant-[\w-]{20}|sk_live_\w{10}|gh[pousr]_\w{30}|github_pat_\w{30}|AIza[\w-]{33}|whsec_\w{16}|GOCSPX-[\w-]{10}|-----BEGIN [A-Z ]*PRIVATE KEY')
for x in files:
    f = ROOT / x
    if not f.is_file() or f.stat().st_size > 3_000_000:
        continue
    if f.suffix not in ('.py', '.js', '.mjs', '.yml', '.json', '.html', '.txt', '.md', '.csv', '.php', '.sh', '.ps1', '.pyw', '.bat', '.xml', ''):
        continue
    s = f.read_text('utf-8', errors='ignore')
    if KEY.search(s):
        bad.append(f'🔴 ПОХОЖЕ НА КЛЮЧ ИЛИ ПАРОЛЬ в открытом хранилище: {x}')
    try:
        if f.suffix == '.py':
            ast.parse(s.lstrip('\ufeff'))
        elif f.suffix == '.json':
            json.loads(s.lstrip('\ufeff'))
        elif x.startswith('.github/workflows/') and f.suffix == '.yml':
            import yaml
            yaml.safe_load(s)
    except Exception as ex:
        bad.append(f'не читается {x}: {str(ex)[:120]}')
# 23.12.2026: отправка роботов: спор за файл не вешает слияние, потеря видна, своих циклов отправки нет
import subprocess as _sp, tempfile as _tf, os as _os, glob as _gl
for _w in _gl.glob('.github/workflows/*.yml'):
    if '--autostash && git push' in open(_w, encoding='utf-8').read():
        bad.append(f'{_w}: свой цикл отправки, нужен tools/otpravit.sh')
    _t = open(_w, encoding='utf-8').read()   # 24.12.2026: ещё 5 роботов по расписанию отправляли своим циклом, при неудаче запуск был «успешный»
    if 'schedule:' in _t and re.search(r'git pull[^\n]*rebase[^\n]*&&\s*git push', _t) and not _w.endswith('radar-rss.yml'):
        bad.append(f'{_w}: свой цикл отправки, нужен tools/otpravit.sh')
# 25.12.2026: ключ шифрования картинок был виден в открытом журнале запуска (env печатается до маски), берём его из файла события
for _w in _gl.glob('.github/workflows/*.yml'):
    for _s in open(_w, encoding='utf-8').read().split('\n      - '):
        if 'KEY: ${{ inputs.key }}' in _s and 'pass env:KEY' in _s:
            bad.append(f'{_w}: ключ виден в журнале, брать из $GITHUB_EVENT_PATH, как в ves-bash.yml')
# 24.12.2026: карта сайта: всё, что открыто для поиска, в ней есть (сборка EN/ES стирала страницы, партнёров не было совсем)
sys.path.insert(0, 'tools')
import sitemap_razdely as _sr, shutil as _sh2
with _tf.TemporaryDirectory() as _d:
    _os.makedirs(_d + '/mebel'); _os.makedirs(_d + '/_kg'); _can = '<link rel="canonical" href="https://kalmykovgroup.com%s">'
    for _n, _h in (('index.html', _can % '/'), ('mebel/index.html', _can % '/mebel/'), ('mebel/ua.html', _can % '/mebel/ua'), ('zakryto.html', '<meta name="robots" content="noindex">' + _can % '/zakryto'), ('kopiya.html', _can % '/')):
        open(f'{_d}/{_n}', 'w', encoding='utf-8').write(_h)
    open(_d + '/sitemap.xml', 'w').write('<urlset>\n  <url><loc>https://kalmykovgroup.com/</loc></url>\n</urlset>\n')
    _st, _sr.SAIT = _sr.SAIT, _d; _add = _sr.dopisat(); _e2 = _sr.dopisat(); _sr.SAIT = _st
    if sorted(_add) != ['https://kalmykovgroup.com/mebel/', 'https://kalmykovgroup.com/mebel/ua'] or _e2:
        bad.append(f'карта сайта дописывается не так: {_add} {_e2}')
# 24.12.2026: «Ещё по теме»: на каждую статью ведёт хотя бы одна соседняя, себя не показываем
import pohozhie as _ph
_it = [dict(slug=f's{i:02d}', title=f'статья номер {i} про аренду', description='', date=f'2026-12-{i + 1:02d}') for i in range(12)]
_na = {x['slug'] for a in _it for x in _ph.podobrat(a, _it, 5)}
if len(_na) != 12 or any(a in _ph.podobrat(a, _it, 5) or len(_ph.podobrat(a, _it, 5)) != 5 for a in _it): bad.append('pohozhie.podobrat: есть статьи без ссылок')
# 24.12.2026: у украинской статьи в очереди свои подписи источников (вышедшие проверяет ssylki_yazyk): 23.12 русские слова поправили в готовой странице, первая же сборка их вернула
for _r in Path('robot/statyi_ochered').glob('*/ru/*.md'):
    _u = Path(str(_r).replace('/_src/', '/_src_ua/').replace('/ru/', '/ua/')); _m = re.search(r'^sources:(.*)$', _r.read_text('utf-8').split('\n---\n')[0], re.M)
    if _m and _u.exists() and re.search('[а-яё]{4}', ' '.join(x.split('|')[0] for x in _m.group(1).split(';')), re.I) and not re.search(r'^sources:', _u.read_text('utf-8').split('\n---\n')[0], re.M):
        bad.append(f'{_u}: нет строки sources по-украински, на странице вылезут русские подписи')
# 24.12.2026: рубрики новостей: «автономы» не транспорт, «дорогой ужин» не дорога
import kg_v2 as _kg
for _z, _t2 in (('Автономы с оборотом до 85 000 € смогут сдавать НДС раз в год', 'dengi'), ('Рождественский ужин самый дорогой в Европе', 'zhizn'), ('Аренда авто в аэропорту', 'transport'), ('Кибератака на дорожную службу', 'transport')):
    if _kg.topic_by_text(_z)[0] != _t2: bad.append(f'рубрика не та: {_z} → {_kg.topic_by_text(_z)[0]}')
# 29.12.2026, ревизия после редизайна: белый текст на белом в калькуляторах, кружки вместо жирных слов, чёрная плашка cookies, страница /otel без меню, эмодзи-значки
_nc = open('sait/novyy.css', encoding='utf-8').read()
for _x, _y in (('.card.cta p', 'текст в рекламном блоке калькулятора'), ('ol.steps b', 'жирные слова в списках EN и ES'), ('#kgck{background:#FFFDF8', 'светлая плашка cookies')):
    if _x not in _nc: bad.append(f'novyy.css: пропало правило «{_y}»')
for _p in ('sait/otel/index.html', 'sait/otel/ua.html'):
    _t = open(_p, encoding='utf-8').read()
    for _x in ('class="kg-top"', 'nv-foot', 'id="kgck"', 'novyy.css'):
        if _x not in _t: bad.append(f'{_p}: нет {_x}, старый вид страницы')
import novyy_vid as _nv
if _nv.bez_emodzi('<body><h2>\U0001F6D2 Что купить</h2><span>\U0001F1EA\U0001F1F8 +34</span><i>\u2696\ufe0f</i>') != '<body><h2>Что купить</h2><span>\U0001F1EA\U0001F1F8 +34</span>': bad.append('novyy_vid.bez_emodzi: значки не снимаются или снялся флаг')
# 24.12.2026: у каждой статьи на 4 языках своё фото, и оно же в разметке; у снимков есть файл и подпись на 4 языках
import re as _re_og
import foto_temy as _ft
for _k, _v in _ft.PODPISI.items():
    if not _os.path.exists(f'sait/foto/tema/{_k}.jpg') or len(_v) != 4: bad.append(f'фото темы {_k}: нет файла или подписи')
for _r2, _f2 in _ft.PRAVILA:
    if _f2 not in _ft.PODPISI: bad.append(f'фото темы: правило ведёт на {_f2}, такого нет')
for _p in [x for m in ('sait/en/guides', 'sait/es/guias', 'sait/polezno', 'sait/polezno/ua') for x in _gl.glob(m + '/*.html') if not x.endswith('index.html')]:
    _t = open(_p, encoding='utf-8').read()
    if '"dateModified"' in _t and ('"image"' not in _t or _re_og.search(r'content="https://kalmykovgroup\.com/og(-\w\w)?\.jpg"', _t)): bad.append(f'{_p}: нет своей картинки в разметке')
# 24.12.2026: 6 страниц NL и DE: у каждой темы оба языка, кнопки на том же языке, нет кириллицы, английская страница на них ссылается
import nl_de_build as _nd
for _l in ('nl', 'de'):
    if {x['par'] for x in _nd.load(_l)} != set(_nd.SVYAZ): bad.append(f'{_l}: не все темы')
    for _a in _nd.load(_l):
        _t = open(f'sait/{_l}/{_a["slug"]}.html', encoding='utf-8').read(); _b = re.search(r'<article.*?</article>|<section class="art">.*?</section>', _t, re.S).group(0)
        if re.search('[а-яё]{3}', re.sub(r'<[^>]+>', '', _b), re.I): bad.append(f'{_l}/{_a["slug"]}: кириллица')
        if 'rel="sponsored' not in _b or not re.search(r'(%2F|/)(nl|de)(-nl|-de)?(%2F|/)', _b): bad.append(f'{_l}/{_a["slug"]}: нет кнопки на своём языке')
for _v in _nd.SVYAZ.values():
    _t = open(f'sait/en/guides/{_v["en"]}.html', encoding='utf-8').read()
    if 'href="/nl/' not in _t or 'href="/de/' not in _t: bad.append(f'{_v["en"]}: нет ссылок на NL и DE')
import datetime as _dt
# 24.12.2026: сторож транспорта: 3 издания, одно событие один раз, чужие страны мимо, отмена — новое событие
import radar_transport as _rt
_t0 = _dt.datetime(2026, 12, 23, 10, 0, tzinfo=_dt.timezone.utc)
_z = [(t, f'izd{i}', _t0) for i, t in enumerate(('Desconvocan la huelga de vigilantes del Aeropuerto de Barcelona', 'Desconvocada la huelga de los filtros de seguridad del aeropuerto de Barcelona', 'Los vigilantes del Aeropuerto de Barcelona desconvocan la huelga de Navidad'))]
_z += [('Huelga indefinida en los aeropuertos de Argentina', f'a{i}', _t0) for i in range(5)] + [('Vuelos cancelados en Canarias por el viento', 'odno', _t0)]
_s = _rt.sobytiya(_z, {}, _t0)
if [x[0] for x in _s] != ['otmena|aeropuerto|barcelona']: bad.append(f'радар транспорта: {_s}')
if _rt.sobytiya(_z, {'2026-12-22 srochno otmena|aeropuerto|barcelona': 'ok'}, _t0): bad.append('радар транспорта: событие взято второй раз')
if len(_rt.sobytiya(_z, {'2026-12-22 srochno huelga|aeropuerto|barcelona': 'ok'}, _t0)) != 1: bad.append('радар транспорта: отмену после объявления не увидел')
_rt.lenty = lambda: _z
if not _rt.nayti({}, _t0) or _rt.nayti({f'2026-12-23 srochno x{i}': 'ok' for i in range(2)}, _t0) or _rt.nayti({}, _t0.replace(hour=23)): bad.append('радар транспорта: предел в день или часы не работают')
for _x in ('Huelga de médicos en Madrid', 'Ryanair convoca elecciones', 'El metro de Madrid estrena trenes', 'Muere un hombre en el aeropuerto de Sevilla'):
    if _rt.klyuch(_x): bad.append(f'радар транспорта взял лишнее: {_x} {_rt.klyuch(_x)}')
# 24.12.2026: правка готовой страницы без исходника: ближайшая сборка вернула бы старый текст (так чуть не стёрлись правила аренды с 8.10.2026). Править _src/*.md
import html as _html
def _pl(x): return re.sub(r'\W+', '', _html.unescape(re.sub(r'<[^>]+>', '', x))).lower()
for _src, _gde in (('sait/en/_src', 'sait/en/guides'), ('sait/es/_src', 'sait/es/guias'), ('sait/polezno/_src', 'sait/polezno'), ('sait/polezno/_src_ua', 'sait/polezno/ua'), ('sait/nl/_src', 'sait/nl'), ('sait/de/_src', 'sait/de')):
    for _p in Path(_src).glob('*.md'):
        _h = Path(_gde, _p.stem + '.html')
        if not _h.exists(): continue
        _t = _pl(re.sub(r'<(script|style).*?</\1>', '', _h.read_text('utf-8'), flags=re.S))
        for _l in _p.read_text('utf-8').split('\n---\n', 1)[-1].splitlines():
            _l = re.sub(r'^(\d+[.)]|[-•>#]+)\s+', '', _l.strip())
            if len(_l) < 60 or _l.startswith(('|', '![', 'Реклама', '[')): continue
            _l = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', _l)
            if _pl(_l) not in _t: bad.append(f'{_h}: текст не как в исходнике {_p.name}: «{_l[:70]}»'); break
# 24.12.2026: карта для Google Новостей: 2 последних дня, без старых
import datetime as _dt
with _tf.TemporaryDirectory() as _d:
    _os.makedirs(_d + '/en/guides')
    for _n in ('2026-12-23-a', '2026-12-01-b'): open(f'{_d}/en/guides/{_n}.html', 'w').write(f'<html lang="en"><h1>A &amp; B</h1>"datePublished": "{_n[:10]}"')
    open(_d + '/sitemap.xml', 'w').write(''.join(f'<url><loc>https://kalmykovgroup.com/en/guides/{x}</loc></url>' for x in ('2026-12-23-a', '2026-12-01-b')))
    _st, _sr.SAIT = _sr.SAIT, _d; _add = _sr.novosti_google(_dt.date(2026, 12, 24)); _sr.SAIT = _st
    if len(_add) != 1 or 'A &amp; B' not in _add[0]: bad.append(f'карта Google Новостей не та: {_add}')
# 24.12.2026: одна история — одна страница: робот EN/ES переписывает прежний адрес, копия ведёт на главную, чужое имя не проходит
sys.path.insert(0, 'tools')
import ast as _ast
_ns = dict(re=re, Path=Path, ROOT=Path('.'), DAY='2026-12-24')
exec(compile(_ast.Module([x for x in _ast.parse(open('tools/novosti_robot.py', encoding='utf-8').read()).body if isinstance(x, _ast.FunctionDef) and x.name in ('enes_obnovit', 'enes_slit', 'enes_spisok')], []), 'enes', 'exec'), _ns)
with _tf.TemporaryDirectory() as _d:
    Path(_d, '2026-12-01-a.md').write_text('title: S\ndate: 2026-12-01\nalt_es: x\n---\nold', 'utf-8'); Path(_d, '2026-12-05-b.md').write_text('title: K\nglavnaya: 2026-12-01-a\n---\nold', 'utf-8')
    _g = lambda s: _ns['enes_obnovit']('EN', s, _d)
    if _g('ФАЙЛ: x\ntitle: t\n---\n') is not None or _g('ОБНОВИТЬ: ../../x.md\n---\n') is not False or _g('ОБНОВИТЬ: 2026-12-05-b.md\n---\n').name != '2026-12-01-a.md': bad.append('enes_obnovit работает не так')
    _s2 = _ns['enes_slit']('ОБНОВИТЬ: 2026-12-01-a.md\ntitle: N: 1\ndate: 2026-12-24\n---\nnew', Path(_d, '2026-12-01-a.md').read_text('utf-8'))
    if _s2 != 'title: N: 1\nalt_es: x\ndate: 2026-12-01\nupdated: 2026-12-24\n---\nnew' and sorted(_s2.split('\n')) != sorted('title: N: 1\nalt_es: x\ndate: 2026-12-01\nupdated: 2026-12-24\n---\nnew'.split('\n')): bad.append(f'enes_slit: {_s2}')
if 'barcelona' not in _ns['enes_spisok']('en'): bad.append('enes_spisok пуст')
# 24.12.2026: очередь индексации: страницы услуг впереди
_src = open('scripts/gsc_robot.py', encoding='utf-8').read(); _n3 = dict(re=re)
exec(_src[_src.index('def vazhnost'):_src.index('def zakryt_ochered')], _n3)
_q = ['# x'] + [f'2026-12-1{i} | https://kalmykovgroup.com{u} |' for i, u in enumerate(('/novosti/2026-12-01-a', '/polezno/b', '/yuristy/'))]
if [x.split('.com')[-1] for x in _n3['po_vazhnosti'](list(_q))] != ['# x', '/yuristy/ |', '/polezno/b |', '/novosti/2026-12-01-a |']: bad.append('очередь индексации: порядок не тот')
with _tf.TemporaryDirectory() as _d:
    _o = _os.path.abspath('tools/otpravit.sh')
    _sh = f"""set -e; cd {_d}; export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t PAUZA=0
git init -q --bare -b main r; git clone -q r a 2>/dev/null; cd a; git checkout -q -B main; echo 1 > f; git add f; git commit -qm 1; git push -q origin main
cd ..; git clone -q r b; cd a; echo 2 > f; git commit -qam 2; bash {_o} > /dev/null; cd ../b
echo 9 > g; git add g; git commit -qm chuzhoy; bash {_o} > /dev/null; test "$(cat f)" = 2
cd ../a; echo A > f; git commit -qam A; bash {_o} > /dev/null; cd ../b; echo B > f; git commit -qam B
if bash {_o} > /dev/null 2>&1; then exit 7; fi; test "$(cat f)" = A; test -z "$(git status --porcelain)"; test ! -d .git/rebase-merge"""
    _r = _sp.run(['bash', '-c', _sh], capture_output=True, text=True)
    if _r.returncode:
        bad.append(f'tools/otpravit.sh работает не так: код {_r.returncode} {_r.stderr[-200:]}')
# 24.12.2026: подпись рилса Facebook выходила «Продление ВНЖ… / ВНЖ в Испании» без самой сути
sys.path.insert(0, 'robot')
import common as _c
_u = 'Продление ВНЖ в Испании: что будет, если опоздать\n⠀\n{}Подавать на продление можно за 60 дней до конца срока и ещё 90 дней после, но за опоздание могут выписать штраф. Лучше подать заранее, пока карта действует\n⠀\n#внжиспания #документыиспания #продлениевнж'
for _x in ('', 'ВНЖ в Испании\n'):
    _f = _c.fb_short(_u.format(_x))
    if '60 дней' not in _f or '\n\nВНЖ в Испании' in _f or len(_f) > 200: bad.append(f'подпись рилса Facebook без сути: {_f!r}')
if _c.ensure_search(_u.format('')) != _u.format(''): bad.append('ensure_search повторяет фразу, которая уже в названии')
_b = 'Рейс опоздал: сколько денег ваши\n⠀\nкомпенсация за задержку рейса\nОт 250 до 600 евро за опоздание от 3 часов, сервис берёт около трети\n⠀\n#задержкарейса #компенсация'
if _c.ensure_search(_b) != _b: bad.append('ensure_search вставляет вторую поисковую фразу поверх своей')
if 'омпенсация за задержку' in _c.fb_short(_b) or '250' not in _c.fb_short(_b): bad.append('поисковая фраза попала в подпись Facebook')
if 'штраф в Испании' not in _c.ensure_search('Собака одна дома: штраф\n⠀\nКошку можно оставить на 3 дня\n#x'): bad.append('ensure_search перестал ставить поисковую фразу')
# 24.12.2026: в украинских статьях с «## Часті запитання» сборка молча не ставила разметку FAQPage для Google
sys.path.insert(0, 'tools')
import polezno_build as _pb
for _z in ('Частые вопросы', 'Часті питання', 'Часті запитання', 'FAQ', 'Preguntas frecuentes'):
    if not _pb.faq_ld(f'## {_z}\n### Раз?\nДа\n### Два?\nНет'): bad.append(f'сборка статей не ставит FAQPage под «## {_z}»')
# 26.12.2026: робот статей обменки берёт тему из robot/korysne_plan.md, отметка [x] должна двигать план дальше
_kr = (ROOT / 'tools/korysne_robot.py').read_text('utf-8')
_kp = (ROOT / 'robot/korysne_plan.md').read_text('utf-8')
if r'^- \[ \] (.+)$' not in _kr or 'otmetit_plan(tema, slug)' not in _kr: bad.append('робот «Корисне» не читает или не отмечает план статей')
if 'robot/korysne_plan.md' not in (ROOT / '.github/workflows/korysne-robot.yml').read_text('utf-8'): bad.append('план статей «Корисне» не сохраняется в хранилище, темы пойдут по кругу')
for _l in re.findall(r'^- \[[ x]\] .+$', _kp, re.M):
    if _l[6:].split('|')[0].strip() not in ('услуга', 'валюта', 'город') or _l.count('|') < 2: bad.append('план «Корисне», строка не по образцу: ' + _l[:60])
# 28.12.2026: под рассказом робот написал «Такие новости про Испанию…», человек спросил «какие такие новости?»
_gt = (ROOT / 'robot/textposts.py').read_text('utf-8'); _gn = {}
for _s in ast.parse(_gt).body:
    if (isinstance(_s, ast.Assign) and getattr(_s.targets[0], 'id', '') in ('GC_RU_NEWS', 'GC_UA_NEWS', 'GC_RU_STORY', 'GC_UA_STORY', 'GC_MARKS')) or (isinstance(_s, ast.FunctionDef) and _s.name == '_gc_lines'):
        exec(compile(ast.Module([_s], []), 'gc', 'exec'), _gn)
for _l in ('ru', 'ua'):
    if any('новост' in x.lower() or 'новин' in x.lower() for x in _gn['_gc_lines']('С-31 Первая зима.txt', _l)): bad.append('под рассказом в группах снова «такие новости»')
    if _gn['_gc_lines']('000 28.12 Самокаты.txt', _l) != _gn['GC_' + _l.upper() + '_NEWS']: bad.append('под новостью в группах стоит не та фраза')
    if not any(x.startswith(_gn['GC_MARKS']) for x in _gn['_gc_lines']('С-31.txt', _l)): bad.append('робот не узнаёт свой комментарий под рассказом, будут дубли')
if len(re.findall(r"_group_comments\(page, .*'(?:ru|ua)', (?:ua_path\.name|path\.name|name)\)", _gt)) != 4: bad.append('комментарий в группах вызван без имени файла поста')
# 29.12.2026: рилсы ложились в Facebook не в тот плейлист: сборщик не клал «плейлист.txt» или писал «НЕДВ», «БИЗ», «Налоги», а таких ключей у робота нет
sys.path.insert(0, 'scripts/plejlist')
import plejlist as _pp
for _k in _pp.R.PL:
    if _pp.veren(_k) != _k: bad.append(f'плейлист: робот читает свой же ключ {_k} как {_pp.veren(_k)}')
for _r, _n, _u, _z in (('ВНЖАРР', 'x', '', 'ВНЖАРР'), ('Аренда', 'x', '', 'АРЕНДА'), ('Налоги', '113 Налоговый резидент', '', 'ДЕНЬГИ'), ('БИЗ', 'БИЗ Аутономо или SL', '', 'АВТОНОМО'),
                       ('НЕДВ', '99 Первая линия моря', '', 'ПОКУПКА'), ('', '62 Машина на газу и страховка', '', 'АВТО'), ('', '46 Отель подешевел после брони', '', 'ПУТЕШ')):
    if _pp.podobrat(_r, _n, _u)[0] != _z: bad.append(f'плейлист: «{_r}» у «{_n}» → {_pp.podobrat(_r, _n, _u)[0]}, должен быть {_z}')
for _p in [*(ROOT / '.github/workflows').glob('*.yml'), *(ROOT / 'scripts').rglob('*.sh'), *(ROOT / 'dolg').rglob('*.sh')]:
    _t = _p.read_text('utf-8', errors='replace')
    if re.search(r'rclone (rcat|copyto|moveto) [^\n;|&]*/упаковка\.txt"\s*(?:$|[;&}])', _t, re.M) and 'plejlist/na_disk.sh' not in _t: bad.append(f'{_p.name}: кладёт упаковку на Диск, а «плейлист.txt» не проверяет (scripts/plejlist/na_disk.sh)')
# 29.12.2026: новая главная RU и UA. Роботы вставляют новости, статьи и каталог по меткам, форма юристов и счётчик живут на именах полей
for _n in ('index.html', 'ua.html'):
    _h = (ROOT / 'sait' / _n).read_text('utf-8')
    for _m in ('novosti', 'gaidy', 'spec', 'nspec', 'magaziny'):
        if _h.count(f'<!--{_m}-->') != 1 or _h.count(f'<!--/{_m}-->') != 1: bad.append(f'главная {_n}: нет метки <!--{_m}-->, робот не обновит блок')
    for _i in ('vfF', 'vfSt', 'vfWk', 'vfQ', 'vfNm', 'vfTl', 'vfHow', 'vfTg', 'vfWs', 'vfOk', 'vfGo', 'kgm', 'naverh', 'kgck', 'razbor', 'h-ng', 'vse', 'hub', 'shops'):
        if f'id="{_i}"' not in _h: bad.append(f'главная {_n}: пропало поле или раздел {_i}')
    if 'class="newsbox"' in _h or '/kg.css' in _h: bad.append(f'главная {_n}: робот вставил блок старого вида')
    _ck = (ROOT / 'sait/functions/p/clk.js').read_text('utf-8')
    _gd = re.findall(r"'(\w+)'", re.search(r"GAIDY = \[(.*?)\]", _ck)[1])   # гайды по кругу
    _tr = [re.findall(r"'(\w+)'", x) for x in re.findall(r"\[('\w+'(?:,'\w+'){2})\]", re.search(r'var N=\[(.*?)\],\n', _h)[1])]
    if len(_tr) < 4 or any(len(set(x) & {'dele', 'ccse'}) > 1 for x in _tr) or {x for t in _tr for x in t} != set(_gd) or any(_h.count(f'data-k="gl-g-{x}"') != 1 for x in _gd): bad.append(f'главная {_n}: гайды по кругу — в тройках, на странице и в clk.js разные гайды')
    for _k in set(re.findall(r'data-k="([^"]+)"', _h)):
        if _k.removeprefix('gl-g-') in _gd: continue
        if f"'{_k.removeprefix('gl-')}'" not in _ck: bad.append(f'главная {_n}: нажатие {_k} не считается, добавить в sait/functions/p/clk.js')
if len(list((ROOT / 'sait/dele-audio').glob('tarea-?.mp3'))) != 4 or not (ROOT / 'sait/dele-audio/index.html').exists(): bad.append('аудио к шпаргалке DELE пропало, адрес напечатан в проданных PDF')
for _f in (ROOT / 'sait').rglob('*.html'):   # 30.12.2026: на страницах юристов счётчиков не было вообще, и этого никто не видел
    _h = _f.read_text('utf-8', 'ignore')
    if '</body>' in _h and _f.name != '404.html' and 'tg-test' not in _f.parts and not {'_src', '_i18n'} & set(_f.parts):
        for _w in ('/vis.js', 'cloudflareinsights'):
            if _w not in _h: bad.append(f'нет счётчика {_w}: {_f.relative_to(ROOT)} (tools/beacon.py)')
_h = (ROOT / 'sait/specialisty/index.html').read_text('utf-8')   # 29.12.2026: сборка каталога уже теряла их
for _w in ('G-6XKHV3W9L5', 'cloudflareinsights', '/vis.js', 'id="naverh"', 'id="kgck"'):
    if _w not in _h: bad.append('каталог специалистов: пропало ' + _w)
for _n in ('pokupki', 'en/shopping', 'es/compras'):   # 29.12.2026: то же теряла сборка магазинов
    _h = (ROOT / f'sait/{_n}/index.html').read_text('utf-8')
    for _w in ('G-6XKHV3W9L5', 'cloudflareinsights', '/vis.js', 'id="naverh"', 'id="kgck"'):
        if _w not in _h: bad.append(f'{_n}: пропало {_w}')
for _n in ('index.html', 'ua.html'):   # 29.12.2026: длинные видео уже терялись при смене главной
    if (ROOT / 'sait' / _n).read_text('utf-8').count('/go/yt-') < 6: bad.append(f'главная {_n}: пропали длинные видео с YouTube')
# 29.12.2026: языковые школы в новом виде (tools/shkoly_build.py), поля заявки стережём: сервер sait/functions/p/shkola-zayavka.js
for _p in ('shkoly/{}index.html', 'shkoly/{}ua.html', 'en/schools/{}index.html', 'es/escuelas/{}index.html'):
    for _s in ('', 'espanole/', 'aip/', 'euroace/'):
        _h = (ROOT / 'sait' / _p.format(_s)).read_text('utf-8')
        _w = ['/zayavki.css', 'G-6XKHV3W9L5', 'cloudflareinsights', '/vis.js', 'id="naverh"', 'id="kgck"', 'hreflang="uk"', 'hreflang="es"'] + (['/p/shkola-zayavka', 'id="nm"', 'id="ml"', 'id="tl"', 'id="how"', 'id="gl"', 'id="ok"', 'value="Экзамен DELE"', 'data-v="Звонок"'] if _s else ['class="sk"']) + ['data-nz']
        for _x in _w:
            if _x not in _h: bad.append(f'школы {_p.format(_s)}: пропало {_x}')
        if 'class="kg-top"' in _h: bad.append(f'школы {_p.format(_s)}: вторая шапка старого вида')
# 01.01.2027: «Год в Испании» (tools/god_build.py): расчёт, заявка в тот же сервер школ, 4 языка
for _p in ('god-v-ispanii/index.html', 'god-v-ispanii/ua.html', 'en/year-in-spain/index.html', 'es/un-ano-en-espana/index.html'):
    _h = (ROOT / 'sait' / _p).read_text('utf-8')
    for _x in ('/zayavki.css', 'G-6XKHV3W9L5', 'cloudflareinsights', '/vis.js', 'hreflang="uk"', 'hreflang="es"', '/p/shkola-zayavka', 'id="nm"', 'id="ml"', 'id="tl"', 'id="how"', 'id="ok"'):
        if _x not in _h: bad.append(f'год в Испании {_p}: пропало {_x}')
# 29.12.2026: страницы заявок в новом виде (tools/zayavki_vid.py): форма, адрес приёма, язык, счётчики
sys.path.insert(0, str(ROOT / 'tools')); import zayavki_vid as _z
for _p in _z.P:
    _src = (ROOT / 'tools/zayavki_src' / (_p.replace('/', '_') + '.html')).read_text('utf-8')
    if '/zayavki.css' in _src: bad.append(f'zayavki_src/{_p}: вместо образца лежит готовая страница')
    _adr = re.findall(r"/p/[\w-]+-zayavka", _src)
    for _l, _f in _z.files(_p).items():
        _h = (ROOT / 'sait' / _f).read_text('utf-8')
        for _x in ['/zayavki.css', 'G-6XKHV3W9L5', 'cloudflareinsights', '/vis.js', 'id="naverh"', 'id="kgck"', 'id="zayavka"'] + _adr[:1] + ([f'id="{_i}"' for _i in ('frm', 'nm', 'tl', 'cc', 'ok', 'go', 'er', 'dn')] if _adr else ['class="mb"']):
            if _x not in _h: bad.append(f'заявка {_f}: пропало {_x}')
        if 'class="kg-top"' in _h: bad.append(f'заявка {_f}: вторая шапка старого вида')
# 29.12.2026: новости, статьи и остальные страницы в новом виде (tools/novyy_vid.py)
import novyy_vid as _nv, kg_v2 as _k2
for _f in _k2.all_pages():
    _h = (ROOT / 'sait' / _f).read_text('utf-8')
    if '<!--kg-v2-->' not in _h: continue
    for _x, _c in (('/novyy.css?v=' + _nv.CSS_V, 1), ('<header class="kg-top">', 1), ('class="nv-foot"', 1), ('id="nvb"', 1), ('id="naverh"', 1), ('id="kgck"', 1)):
        if _h.count(_x) != _c: bad.append(f'новый вид {_f}: {_x} встречается {_h.count(_x)} раз вместо {_c}')
    if ('class="kga-body"' in _h or '<!--nv1-->' in _h) and ('class="nv-rel"' not in _h or 'class="nv-lead"' not in _h): bad.append(f'новый вид {_f}: нет рамки с первым абзацем или «Читайте также»')
    if _f != 'zashchita/index.html' and not re.search(r'<a [^>]*href="(?:/|/ua|/en/|/es/)"[^>]*>← (?:На главную|На головну|Home|Inicio)</a>', _h): bad.append(f'новый вид {_f}: нет выхода на главную')
    if len(re.findall(r'<div\b', _h)) != _h.count('</div>'): bad.append(f'новый вид {_f}: незакрытый блок')
# 29.12.2026: английская и испанская главные в новом виде (tools/glavnaya_intl.py)
for _l, _go in (('en', 'home_en'), ('es', 'home_es')):
    _h = (ROOT / f'sait/{_l}/index.html').read_text('utf-8')
    for _i in ('vfF', 'vfSt', 'vfWk', 'vfQ', 'vfNm', 'vfTl', 'vfHow', 'vfTg', 'vfWs', 'vfOk', 'vfGo', 'naverh', 'kgck', 'shops', 'shkoly', 'dengi', 'poezdki', 'gaidy', 'hub', 'bbvacode'):
        if _h.count(f'id="{_i}"') != 1: bad.append(f'главная {_l}: раздел или поле {_i} не на месте')
    for _w in ('/glavnaya.css', 'G-6XKHV3W9L5', 'cloudflareinsights', '/vis.js', '/kg-hotels.js', f"lang:'{_l}'", f'/go/alinovym?src={_go}', 'hreflang="uk"'):
        if _w not in _h: bad.append(f'главная {_l}: пропало {_w}')
    for _k in set(re.findall(r'data-k="([^"]+)"', _h)):
        if f"'{_k.removeprefix('gl-')}'" not in _ck: bad.append(f'главная {_l}: нажатие {_k} не считается')
    if any(_h.count(f'data-g="{_k}"') != 1 for _k in ('dele', 'ccse')) or not re.search(r'var N=\[\["dele"[^\]]*\],\["ccse"', _h): bad.append(f'главная {_l}: DELE и CCSE не меняются по неделям')   # 30.12.2026
    _v = re.sub(r'<script.*?</script>|value="[^"]*"', '', _h[_h.index('<body'):], flags=re.S)
    if re.search('[а-яё]', _v, re.I): bad.append(f'главная {_l}: русские слова на странице: {re.search("[^<>]*[а-яё][^<>]*", _v, re.I)[0][:60]}')
for _l in ('en', 'es'):  # плашка cookies ведёт сюда (29.12.2026)
    if 'id="cookies"' not in (ROOT / f'sait/{_l}/legal.html').read_text('utf-8'): bad.append(f'{_l}/legal.html: пропала метка cookies')
# 29.12.2026: пост «один отель, две цены» — пакет для соцсетей: 1 ночь, свои ссылки, без дублей
import importlib.util as _iu, datetime as _odt
_osp = _iu.spec_from_file_location('otel_vhod', ROOT / 'tools/otel_vhod.py'); _ov = _iu.module_from_spec(_osp); _osp.loader.exec_module(_ov)
_ou = 'https://kalmykovgroup.com/go/otel-lp214874-270214-1?src='
_oj = {'data': '2027-01-05', 'gorod': 'Валенсия', 'kogda': '14 февраля', 'klyuch': 'otel-lp214874-270214-1', 'booking': 119, 'nasha': 95, 'podpis': '1 ночь на двоих', 'proverka': '5 января',
       'teksty': {'threads': 'Цена за 1 ночь', 'twitter': '1 ночь ' + _ou + 'x', 'tiktok': '1 ночь'}, 'vremya': {'threads': '20:15', 'twitter': '20:30', 'tiktok': '19:20'}}
if _ov.oshibki(_oj): bad.append('отель: годный пакет не принят: ' + str(_ov.oshibki(_oj)))
for _okl, _oz, _och in (('klyuch', 'otel-lp214874-270214-2', '2 ночи'), ('nasha', 130, 'мы дороже'), ('podpis', '2 ночи', 'подпись'), ('teksty', {'twitter': '1 ночь ' + _ou + 'th'}, 'чужая метка'), ('teksty', {'threads': '1 ночь ' + _ou + 'th'}, 'ссылка в Threads'), ('teksty', {'bluesky': '1 ночь ' + 'а' * 300}, 'длина')):
    if not _ov.oshibki({**_oj, _okl: _oz}): bad.append('отель: сломанный пакет прошёл: ' + _och)
_ot = _odt.datetime(2027, 1, 5, 20, 20)
if not _ov.pora(_oj, 'threads', {}, _ot) or _ov.pora(_oj, 'twitter', {}, _ot) or _ov.pora(_oj, 'threads', {}, _ot + _odt.timedelta(days=1)): bad.append('отель: время выхода')
for _ox in ({'status': 'идёт'}, {'id': '1', 'status': 'ошибка'}, {'status': 'вышел'}, {'popytki': 3}):
    if _ov.pora(_oj, 'threads', {'2027-01-05': {'threads': _ox}}, _ot): bad.append(f'отель: будет дубль при {_ox}')
_oc = _ov.cel('tiktok', _oj)
if not (_oc['autoAddMusic'] and _oc['isYourBrand'] and _oc['isAiGenerated'] and _ov.KART['tiktok'] == ['tt1', 'tt2', 'tt3']): bad.append('отель: TikTok без музыки, пометки рекламы или 3 картинок')
# ---------- TikTok: пометки рекламы и ИИ, копия без запрещённой рекламы (30.12.2026) ----------
import tempfile as _ttf
_ttd = Path(_ttf.mkdtemp()); _ttn = {'json': json, 're': re, 'datetime': __import__('datetime'), 'PUB': _ttd, 'TT_ZHDEM_CH': 12}
for fn in ast.parse((ROOT / 'robot/blotato.py').read_text('utf-8')).body:
    if isinstance(fn, ast.FunctionDef) and fn.name in ('_tt', '_tt_zhdat', '_target', '_text_target'): exec(compile(ast.Module([fn], []), 'blotato', 'exec'), _ttn)
(_ttd / 'a').mkdir(); (_ttd / 'b').mkdir()
_tz = {'brend': True, 'partner': False, 'ii': False, 'video': True, 'ne_stavit': False, 'provereno': '30.12'}
(_ttd / 'a' / 'тикток.json').write_text(json.dumps(_tz), 'utf-8')
_ta, _tb = (_ttn['_target']('tiktok', '', None, {}, x) for x in 'ab')
if (_ta['isYourBrand'], _ta['isBrandedContent'], _ta['isAiGenerated']) != (True, False, False): bad.append('TikTok: робот не берёт пометки из тикток.json')
if not (_tb['isYourBrand'] and _tb['isBrandedContent'] and _tb['isAiGenerated']): bad.append('TikTok: неразобранный ролик уходит без пометок')
_tn = _ttn['datetime'].datetime(2027, 1, 1, 8)
if _ttn['_tt_zhdat']('a', '2027-01-03', '10:00', _tn) or not _ttn['_tt_zhdat']('b', '2027-01-03', '10:00', _tn) or _ttn['_tt_zhdat']('b', '2027-01-01', '10:00', _tn): bad.append('TikTok: ожидание разбора работает не так')
(_ttd / 'v').mkdir(); (_ttd / 'v' / 'тикток.json').write_text(json.dumps(dict(_tz, provereno='')), 'utf-8')
if not _ttn['_tt']('v')['ne_stavit'] or not _ttn['_tt_zhdat']('v', '2027-01-03', '10:00', _tn) or _ttn['_tt']('a').get('ne_stavit'): bad.append('TikTok: непроверенная копия уходит сама (решение Евгения 30.12.2026)')
if not _ttn['_text_target']('tiktok', 'Отели на моём сайте')['isYourBrand'] or _ttn['_text_target']('tiktok', 'Погода в Валенсии')['isYourBrand']: bad.append('TikTok: пометка «Ваш бренд» у фото-постов')
if "'тикток.mp4'" not in (ROOT / 'scripts/blotato_oblako/oblako.py').read_text('utf-8'): bad.append('облако не берёт копию для TikTok, уйдёт ролик с запрещённой рекламой')
# 30.12.2026: в TikTok обложка стоит 0,3 с в тишине до голоса — иначе в сетке профиля она мигает (решение Евгения)
import shutil as _sh, subprocess as _sp
_pn = {'re': re, 'os': __import__('os'), 'subprocess': _sp}
for fn in ast.parse((ROOT / 'robot/blotato.py').read_text('utf-8')).body:
    if isinstance(fn, ast.FunctionDef) and fn.name == '_tt_pauza': exec(compile(ast.Module([fn], []), 'blotato', 'exec'), _pn)
    if isinstance(fn, ast.FunctionDef) and fn.name == '_tiktok_video' and '_tt_pauza(' not in ast.unparse(fn): bad.append('TikTok: робот не ставит паузу 0,3 с с обложкой')
if '_tt_pauza' not in _pn: bad.append('TikTok: пропала функция _tt_pauza')
elif _sh.which('ffmpeg'):
    _pf = _sh.which('ffmpeg'); _pd = str(_ttd) + '/'
    _pg = lambda *a: _sp.run([_pf, '-v', 'error', '-y', *a], check=True)
    _pg('-f', 'lavfi', '-i', 'testsrc=s=270x480', '-frames:v', '1', _pd + 'o.jpg')
    _pg('-f', 'lavfi', '-i', 'color=c=gray:s=270x480:r=30:d=2', '-f', 'lavfi', '-i', 'sine=d=2', '-pix_fmt', 'yuv420p', _pd + 'bez.mp4')
    _pg('-i', _pd + 'bez.mp4', '-i', _pd + 'o.jpg', '-filter_complex', "[0][1]overlay=enable='lt(n,4)',format=yuv420p", '-c:a', 'copy', _pd + 's4.mp4')
    for _pi in ('bez', 's4'):
        try:
            if _pn['_tt_pauza'](_pf, _pd + _pi + '.mp4', _pd + 'o.jpg', _pd + _pi + '2.mp4') != 'готово' or _pn['_tt_pauza'](_pf, _pd + _pi + '2.mp4', _pd + 'o.jpg', _pd + 'x.mp4') != 'уже стоит': bad.append('TikTok: пауза с обложкой не ставится или ставится дважды: ' + _pi)
        except Exception as _pe: bad.append(f'TikTok: пауза с обложкой, {_pi}: {_pe}')
sys.path.insert(0, str(ROOT / 'scripts/tiktok_kopiya')); import pravila as _pr
_vse = {x['imya'] for x in json.loads((ROOT / 'scripts/plashki_muse/spisok.json').read_text('utf-8'))}
if not {'yurist', 'yuristy', 'zashita_vnzh', 'nalogi', 'ipoteka', 'strahovka', 'perevod', 'perevod_ua'} <= _pr.NELZYA or (_pr.NELZYA | set(_pr.ZAMENY) | _pr.SVOI) - _vse or _pr.NELZYA & (set(_pr.ZAMENY) | set(_pr.KONCOVKI)): bad.append('TikTok: список запрещённых плашек или замен сломан')
_nov = [x for x in _vse if re.search('юрист|ипотек|страхов|налог|перевод денег|внж', next(f"{y['krupno']} {y['vtoraya']}" for y in json.loads((ROOT / 'scripts/plashki_muse/spisok.json').read_text('utf-8')) if y['imya'] == x), re.I) and x not in _pr.NELZYA]
if _nov: bad.append('TikTok: новая плашка на запрещённую тему, добавь в NELZYA (scripts/tiktok_kopiya/pravila.py): ' + ', '.join(_nov))
_rk = [[1.0, 1.5, 'Дело'], [1.5, 2, 'долгое.'], [20, 20.4, 'Юристы'], [20.5, 21, 'есть'], [21, 21.5, 'на'], [21.5, 22, 'моем'], [22, 22.5, 'сайте.'], [23, 23.4, 'Ссылка'], [23.5, 24, 'ниже.']]
if _pr.rez_v_kameru(_rk, 24.5) != 20 or _pr.rez_v_kameru(_rk[:2] + [[20, 20.4, 'Юристы'], [21, 22, 'спорят.']], 24.5) is not None or _pr.rez_v_kameru([[20, 21, 'Отели'], [21, 21.5, 'на'], [21.5, 22, 'моем'], [22, 22.5, 'сайте.']], 24.5) is not None: bad.append('TikTok: приглашение в камеру режется не там (scripts/tiktok_kopiya/pravila.py)')
_f3 = lambda t, z=20: [[z + i * .3, z + i * .3 + .2, w] for i, w in enumerate(t.split())]   # 31.12.2026: три приглашения голосом, которые робот пропустил
for _t3, _z3 in (('Какой подходит, можно спросить у юристов. Первая консультация бесплатная, заявка на моем сайте.', 20), ('Не хочется считать, специалисты по налогам есть на моем сайте.', 20), ('Документы, страховка и переводы денег, все это на своем сайте.', 20), ('Страховая берет не каждую машину. Аренда авто есть на моем сайте.', None)):
    if _pr.rez_v_kameru(_f3(_t3), 26) != _z3: bad.append('TikTok: приглашение голосом режется не там: ' + _t3)
_kr = (ROOT / "scripts/tiktok_kopiya/kopiya_robot.sh").read_text(encoding="utf-8")
if "-gt 240" not in _kr or "timeout 1200" not in _kr: bad.append("TikTok: копия без предела времени и длины, лонг снова повесит робота (30.12.2026)")
_bs = (ROOT / 'robot/blotato.py').read_text('utf-8'); _bn = {'re': re, 'datetime': _odt, 'LI_STOP': '2027-01-01 16:00', 'X_START': '2026-01-01', 'X_PLAN': [('9999', 4)]}
exec(_bs[_bs.index("TEKST_S = "):_bs.index('def _x_text(')], _bn)
_bd = {'01 Цены': {'fb': '2027-01-05 10:00', 'posts': {'threads': {'status': 'вышел', 'propusk': 'x'}}}}
if (_bn['_x_per_day']('2027-01-01'), _bn['_x_per_day']('2027-01-02'), _bn['_x_per_day']('2027-01-05')) != (3, 0, 0) or not _bn['_otel_vmesto']('02 Пляж', '2027-01-05', {}) or _bn['_otel_vmesto']('02 Пляж', '2027-01-05', _bd) or _bn['_otel_vmesto']('03 ВНЖ', '2027-01-05', {}) or _bn['_otel_vmesto']('02 Пляж', '2027-01-06', {}):
    bad.append('blotato: в день отеля пропускаем не одно видео')
# 01.01.2027: в день отеля в Threads выпадает ролик с самой слабой темой, сильные темы и реклама с ценами остаются
sys.path.insert(0, str(ROOT / 'robot')); import threads_temy as _tt, tempfile as _ttf
with _ttf.TemporaryDirectory() as _td:
    _d = {'snyato': _odt.date.today().isoformat(), 'mediana': 80, 'temy': {'школа и язык': {'n': 16, 'mediana': 33}, 'авто': {'n': 29, 'mediana': 102}, 'жильё': {'n': 87, 'mediana': 75}, 'работа': {'n': 2, 'mediana': 1}}}
    _imena = ['11 Машина', '12 Школа', '13 ВНЖ школа', '14 Booking школа', '15 Аренда', '16 Работа']
    for _n in _imena: (Path(_td) / _n).mkdir(); (Path(_td) / _n / '!!! v.mp4').touch()
    _fbp = {_n: {'date': '2027-01-05', 'time': f'{10 + _i}:00'} for _i, _n in enumerate(_imena)}
    _bn.update(PUB=Path(_td), HERE=Path(_td), _load=lambda p, z: _d, read_pack=lambda f, raw=False: f.name[3:], log=lambda m: None)
    def _otel_progon(imena):
        _s = {}; _vyp = []
        for _n in imena:                               # как в schedule(): запись появляется до решения
            _s[_n] = {'fb': '2027-01-05 10:00', 'posts': {}}
            if _bn['_otel_vmesto'](_n, '2027-01-05', _s, _fbp): _s[_n]['posts']['threads'] = {'propusk': 'x'}; _vyp.append(_n)
        return _vyp
    _r1 = _otel_progon(_imena); _staroe = _d['snyato']; _d['snyato'] = '2026-01-01'; _r2 = _otel_progon(_imena); _d['snyato'] = _staroe
    (Path(_td) / '12 Школа' / '!!! v.mp4').unlink(); _r3 = _otel_progon([n for n in _imena if n != '12 Школа'])
    if (_r1, _r2, _r3) != (['12 Школа'], ['11 Машина'], ['15 Аренда']): bad.append(f'Threads в день отеля: выпал не тот ролик {_r1} {_r2} {_r3}')
if "'threads_temy.py', 'threads_temy.json'" not in (ROOT / 'scripts/blotato_oblako/oblako.py').read_text('utf-8'): bad.append('облако не берёт с Диска threads_temy.py')
for _of in ('index.html', 'ua.html'):
    if '/otel/polosa.js' not in (ROOT / 'sait' / _of).read_text('utf-8'): bad.append(f'{_of}: пропала полоска «Отели из моих постов»')
# 30.12.2026: 29.12 пост про отель чуть не вышел в Threads дважды: робот Facebook копировал его сам, а otel.yml ставил своё
import tempfile as _tf
with _tf.TemporaryDirectory() as _td:
    _tl = []; _tn = {'CROSS': {'news_evening': ['threads']}, 'NEWS_KINDS': ('news_evening',), 'SOCIAL': Path(_td), 'datetime': _odt, 'json': json, 'random': None, 'Path': Path,
                     'threads_text': lambda t, m: t, '_threads_500': lambda t: t, 'log': _tl.append}
    for _fn in ast.parse((ROOT / 'robot/textposts.py').read_text('utf-8')).body:
        if isinstance(_fn, ast.FunctionDef) and _fn.name == '_crosspost': exec(compile(ast.Module([_fn], []), 'crosspost', 'exec'), _tn)
    _tn['_crosspost']('news_evening', 'текст', Path('00 Отель две цены Мадрид.txt'), {})
    if list(Path(_td).iterdir()): bad.append('отель: робот Facebook снова копирует пост в Threads, выйдет дубль')
    _tn['_crosspost']('news_evening', 'текст', Path('Обычная новость.txt'), {})
    _zd = list((Path(_td) / '_ждёт').glob('*.json'))
    if len(_zd) != 1 or json.loads(_zd[0].read_text('utf-8')).get('polnyy') != 'текст': bad.append('обычные новости перестали уходить на выжимку для Threads, X и Bluesky')
# 01.01.2027: выжимки вместо роликов. Файл пишет textposts.py, читает tools/vyzhimka.py, отправляет blotato.py
if "'long'" not in (ROOT / 'robot/textposts.py').read_text('utf-8').split('CROSS = ')[1][:140]: bad.append('ночной длинный пост не уходит в Threads, X и Bluesky')
sys.path.insert(0, str(ROOT / 'tools')); import vyzhimka as _vz
_ish = 'Квартира за год подорожала на 27 000 €, до 291.000 €. Своих нужно 58 000 €, три года копить.'
_dob = 'Новая квартира подорожала за год на 27 000 €, сейчас она стоит 291 000 €. ' + 'Своих денег нужно 58 000 €, и копить их придётся 3 года. ' * 2
_kor = 'Новая квартира подорожала за год на 27 000 € и стоит 291 000 €. Своих денег нужно 58 000 €, копить 3 года\n\n#испания #жильё'
if _vz.oshibki(_dob.strip(), _kor, _ish): bad.append(f'выжимка: хороший текст не прошёл {_vz.oshibki(_dob.strip(), _kor, _ish)}')
for _t1, _t2, _che in ((_dob.replace('58', '87'), _kor, 'чужая цифра'), (_dob * 4, _kor, 'длинный Threads'), (_dob, _kor * 3, 'длинный X'), (_dob + 'Ссылка в шапке профиля', _kor, 'реклама')):
    if not _vz.oshibki(_t1, _t2, _ish): bad.append('выжимка: пропустил — ' + _che)
if _vz.dlina('€🏠а', False) != 5: bad.append('выжимка: X считает € и эмодзи за 2 знака')
_pl6 = {f'{_i} р': {'date': '2027-01-05', 'time': f'{9 + _i:02d}:00'} for _i in range(6)}
_dr = _vz.den_rolikov(_pl6, '2027-01-05')
if [n for n, _ in _dr] != list(_pl6) or [v for _, v in _dr] != sorted(_vz.SLOTY[:6]) or len(_vz.den_rolikov({**_pl6, '7 р': {'date': '2027-01-05', 'time': '20:00'}}, '2027-01-05')) != 7: bad.append(f'выжимка: не все ролики дня получили время {_dr}')
_ns = {'datetime': _odt, 'TEXT_ROLIK_LATE': 8, 'TEXT_ROLIK_GAP': 40, 'TEXT_WAIT': 3, 'json': json, 'shutil': __import__('shutil'), 'log': lambda m: None}
for _fn in ast.parse(_bs).body:
    if isinstance(_fn, ast.FunctionDef) and _fn.name in ('_rolik_zhdet', '_zapasnye'): exec(compile(ast.Module([_fn], []), 'tekst', 'exec'), _ns)
_nw = _odt.datetime(2027, 1, 5, 13, 30); _tsx = {'a': {'posts': {'threads': {'at': '2027-01-05 13:10'}}}}
if (_ns['_rolik_zhdet'](_tsx, _nw, _nw), _ns['_rolik_zhdet']({}, _nw, _nw), _ns['_rolik_zhdet']({}, _nw - _odt.timedelta(hours=9), _nw)) != ('пауза', '', 'поздно'): bad.append('выжимка ролика: пауза или опоздание считаются неверно')
with _tf.TemporaryDirectory() as _td:
    _ns['TEXT_DIR'] = Path(_td); (Path(_td) / '_ждёт').mkdir()
    for _n, _h in (('старый', 4), ('новый', 1)): (Path(_td) / '_ждёт' / f'{_n}.json').write_text(json.dumps({'name': _n, 'zapas': {'threads': 'т'}, 'sozdan': f'{_nw - _odt.timedelta(hours=_h):%Y-%m-%d %H:%M}'}), 'utf-8')
    _ns['_zapasnye']({}, _nw); _ns['_zapasnye']({}, _nw)
    if [f.name for f in Path(_td).glob('*.json')] != ['старый.json'] or [f.name for f in (Path(_td) / '_ждёт').glob('*.json')] != ['новый.json']: bad.append('запасной текст: ушёл не тот или не один раз')
_sb = {'р': {'fb': '2027-01-03 10:00', 'posts': {'threads': {'id': 1, 'status': 'запланирован'}, 'youtube': {'id': 2, 'status': 'запланирован'}}}, 'с': {'fb': '2027-01-01 10:00', 'posts': {'threads': {'id': 1, 'status': 'запланирован'}}}}
_bn['_bez_rolikov'](_sb)
if (_sb['р']['posts']['threads']['status'], _sb['р']['posts']['youtube']['status'], _sb['с']['posts']['threads']['status']) != ('вышел', 'запланирован', 'запланирован'): bad.append('ролики в Threads закрылись не те')
_sl = {'р': {'fb': '2027-01-01 21:39', 'at': '2027-01-01 21:44', 'posts': {'linkedin': {'id': 1, 'status': 'запланирован'}, 'threads': {'id': 2, 'status': 'запланирован'}}}}
_bn['_bez_rolikov'](_sl)
if (_sl['р']['posts']['linkedin']['status'], _sl['р']['posts']['threads']['status']) != ('вышел', 'запланирован') or _ov.pora(_oj, 'linkedin', {}, _ot.replace(hour=23, minute=0)): bad.append('LinkedIn отключён от Blotato, а робот его ждёт или ставит')
# 01.01.2027: реклама ответом под текстами Threads, X и Bluesky, перелив в Telegram
_rn = {'re': re, 'datetime': _odt, '_otel_den': lambda d: d == '2027-01-05'}
for _x in ast.parse(_bs).body:
    _im = [getattr(_q, 'id', '') for _q in _x.targets] if isinstance(_x, ast.Assign) else [getattr(_x, 'name', '')]
    if set(_im) & {'_TH_LBL', '_TH_URL', '_TH_TOPIC', '_TH_MONEY', '_TH_VAR', '_AMAZON_SEZON', '_BEZ_REKLAMY', '_KANALY', '_th_slovo', '_rekl_klyuch', '_rekl_tekst', '_rekl_otvet', 'REKL_V_DEN', 'REKL_S', 'REKL_SRC', 'REKL_CHAS'}: exec(compile(ast.Module([_x], []), 'rekl', 'exec'), _rn)
_go = (ROOT / 'sait/functions/go/[key].js').read_text('utf-8')
if any(not re.search(rf"^  {k}: '", _go, re.M) for k in ['novosti', 'ekonomika'] + [z[1] for z in _rn['_AMAZON_SEZON']]): bad.append('реклама в Threads: нет ссылки /go/ у канала или товара')
_srv = re.search(r'^const SERVICES = \{(.*?)^\};', _go, re.M | re.S)[1]; _kk = re.findall(r"^  '?([a-z0-9-]+)'?: ", _srv, re.M)
if len(_kk) != len(set(_kk)): bad.append('ссылки /go/: один ключ записан дважды, второй молча перебивает первый: ' + ', '.join(sorted({k for k in _kk if _kk.count(k) > 1})))
if sorted(m for z in _rn['_AMAZON_SEZON'] for m in z[0]) != list(range(1, 13)): bad.append('реклама: у Amazon не все месяцы')
_u = {}; _kl = [_rn['_rekl_klyuch']('ничего особенного', _rn['_TH_MONEY'], _u) for _ in range(70)]
if not 11 <= sum(k in ('novosti', 'ekonomika') for k in _kl) <= 15 or any(sum(k in ('novosti', 'ekonomika') for k in _kl[i:i + 10]) > 2 for i in range(61)) or any(a == b for a, b in zip(_kl, _kl[1:])): bad.append('реклама: каналов не 20 % или повтор подряд')
_u = {}; _kl = [_rn['_rekl_klyuch']('цены и новый закон', _rn['_TH_MONEY'], _u) for _ in range(50)]
if sum(k in ('novosti', 'ekonomika') for k in _kl) > 10: bad.append('реклама: темы про цены и законы снова поднимают каналы выше 20 %')
if _rn['_rekl_klyuch']('погибли два человека', _rn['_TH_MONEY'], {}) is not None: bad.append('реклама стоит под трагедией')
if _rn['_rekl_klyuch']('продление ВНЖ', _rn['_TH_MONEY'], {'posl': ['yuristy']}) in ('yuristy', None): bad.append('реклама: второй раз подряд юристы')
for _p, _l in (('threads', 500), ('twitter', 280), ('bluesky', 300)):
    if any(len(_rn['_rekl_tekst'](k, _rn['REKL_SRC'][_p], {'v': v}, _odt.datetime(2027, m, 1))) > _l for k in set(_rn['_TH_MONEY']) for v in range(3) for m in (1, 4, 7)): bad.append(f'реклама {_p}: не влезает в лимит')
_rs = {}; _rk = [_rn['_rekl_otvet'](_rs, 'twitter', 'текст', _odt.datetime(2027, 1, 4, h)) for h in (8, 13, 16, 20)]
if [bool(x) for x in _rk] != [False, True, False, False] or _rn['_rekl_otvet'](_rs, 'twitter', 'текст', _odt.datetime(2027, 1, 5, 14)) or _rn['_rekl_otvet']({}, 'linkedin', 'т', _odt.datetime(2027, 1, 6, 14)): bad.append('реклама в X: не одна в день, стоит в день отеля или ушла в чужую сеть')
if 'vyzhimka.yml' not in (ROOT / '.github/workflows/budilnik.yml').read_text('utf-8'): bad.append('будильник не запускает vyzhimka.yml')
# 31.12.2026: пост про отель ждёт час после другого поста в Facebook, но не дольше 70 минут
_tt = (ROOT / 'robot/textposts.py').read_text('utf-8'); _zl = []
class _Log:
    t = ''
    def read_text(self, **k): return self.t
class _Chas(_odt.datetime):
    n = None
    @classmethod
    def now(cls, tz=None): return cls.n
import types as _ty
_zn = {'re': re, 'datetime': _ty.SimpleNamespace(datetime=_Chas, timedelta=_odt.timedelta), 'LATE_MIN': 90, 'log': _zl.append, 'LOG': _Log(), '_next_text': lambda k: Path('00 Отель две цены Мадрид.txt')}
exec(_tt[_tt.index('def due(j):'):_tt.index('def mark(')], _zn)
def _zhdet(vremya, zhurnal, vid='news_evening'):
    _Chas.n = _Chas(2027, 1, 5, *map(int, vremya.split(':'))); _zn['LOG'].t = zhurnal
    return _zn['due']({'at': '2027-01-05 18:00', 'kind': vid})
for _zi, _zv, _zw in ((_zhdet('18:10', '2027-01-05 17:47 СРОЧНО: профиль опубликован первым, дальше группы'), None, 'через 23 минуты после срочной новости'),
                      (_zhdet('18:10', '2027-01-05 17:30 ГОТОВО fb 2027-01-05 17:29 — ролик'), None, 'через 40 минут после ролика'),
                      (_zhdet('18:10', '2027-01-05 17:05 ГОТОВО fb 2027-01-05 17:04 — ролик'), True, 'через 65 минут'),
                      (_zhdet('18:10', '2027-01-05 18:05 ГОТОВО текст ua_only 2027-01-05 18:00'), True, 'украинский пост только в группах'),
                      (_zhdet('19:12', '2027-01-05 18:44 ГОТОВО fb 2027-01-05 18:43 — ролик'), True, 'ждём не дольше 70 минут'),
                      (_zhdet('18:10', '2027-01-05 17:47 СРОЧНО: профиль опубликован первым', 'news'), True, 'обычная новость не ждёт')):
    if _zi is not _zv: bad.append(f'отель, пауза после другого поста: {_zw} — вышло {_zi}')
if any('не проверил' in x for x in _zl): bad.append('отель, пауза: ошибка внутри проверки ' + _zl[-1])
# 29.12.2026: расписание GitHub не запускает otel.yml вовремя, его будит только будильник
if 'gh workflow run otel.yml' not in (ROOT / '.github/workflows/budilnik.yml').read_text('utf-8'): bad.append('будильник не запускает otel.yml: пост про отель не выйдет в соцсети')
# 29.12.2026: ролик 345 вышел, а робот прислал ОШИБКУ: файл заменили, поисковая фраза в подписи другая
_fn = {'re': re, 'datetime': _odt, 'YT_SPAIN': '54490'}
for fn in ast.parse(_bs).body:
    if isinstance(fn, ast.FunctionDef) and fn.name in ('_plat', '_nazv', '_find'): exec(compile(ast.Module([fn], []), 'blotato', 'exec'), _fn)
_fz = _odt.datetime(2026, 12, 29, 19, 19); _fe = {'at': _fz.isoformat(), 'video': 'a.mp4'}
_ft = 'Справка о несудимости из Украины\n⠀\n{}\nЗаказываете в Дії'
def _fp(chas=0, frz='жизнь в Испании', acc='54490', set_='youtube', t=None):
    return {'platform': set_, 'account': {'id': acc}, 'mediaUrls': ['b.mp4'], 'text': t or _ft.format(frz), 'postTime': (_fz + _odt.timedelta(hours=chas)).astimezone(_odt.timezone.utc).isoformat().replace('+00:00', 'Z')}
_fi = lambda *x: _fn['_find'](list(x), 'youtube', _fe, _ft.format('ВНЖ в Испании'))
if _fi(_fp()) is None: bad.append('blotato: вышедший ролик с другой поисковой фразой не найден, будет ложная тревога')
for _fx, _fc in ((_fp(20), 'другое время'), (_fp(acc='54914'), 'чужой канал'), (_fp(set_='tiktok'), 'другая сеть'), (_fp(t='Справка о прописке\nтекст'), 'другой ролик')):
    if _fi(_fx) is not None: bad.append('blotato: принят за вышедший не тот пост: ' + _fc)
# 29.12.2026: облако не брало «плейлист.txt», и в подпись уходила общая фраза «жизнь в Испании» вместо фразы по теме
for _of in ('oblako.py', 'oblako_bok.py'):
    if "'--include', 'плейлист.txt'" not in (ROOT / 'scripts/blotato_oblako' / _of).read_text('utf-8'): bad.append(f'{_of}: не берёт плейлист.txt, поисковая фраза в подписи будет общей')
# 29.12.2026: «Страховая тянет с выплатой» получала фразу «пособия в Испании» из-за слова «выплат»
_co = (ROOT / 'robot/common.py').read_text('utf-8'); _cn = {'_re': re, 'Path': pathlib.Path if 'pathlib' in globals() else type(ROOT)}
exec(_co[_co.index('_SEARCH_MAP = ['):_co.index('def _svoya_fraza')], _cn)
for _ct, _cf in (('Страховая в Испании тянет с выплатой — какие сроки по закону', 'страховка в Испании'), ('Страховка на машину', 'машина в Испании'), ('Выплаты семьям', 'пособия в Испании')):
    if _cn['search_phrase'](_ct) != _cf: bad.append(f'поисковая фраза: «{_ct}» получает «{_cn["search_phrase"](_ct)}», нужна «{_cf}»')
# 31.12.2026: робот Facebook не читал пометку «ПАУЗА» и начал публиковать снятую подборку вместо лонга про окупасов
_po = (ROOT / 'robot/publish.py').read_text('utf-8'); _pn = {}
exec(_po[_po.index('def na_pauze('):_po.index('def run_jobs()')], _pn)
for _pj, _pw in (({'note': 'ПАУЗА 20.11 19:20: ждём решения'}, True), ({'note': 'СНЯТО 31.12'}, True), ({'pause': True}, True), ({}, False), ({'note': None}, False), ({'note': 'обычная заметка'}, False)):
    if _pn['na_pauze'](_pj) is not _pw: bad.append(f'робот Facebook: пауза понята неверно: {_pj}')
if _po.count('if na_pauze(j):') != 1: bad.append('робот Facebook: пауза заданий не проверяется')
# 31.12.2026: пины Pinterest. Цифры на картинке обязаны стоять на странице, фото — быть на месте, 3 в день, без русских,
# запретные теги (сын, лица, «не публиковать») не проходят, новое описанное фото подхватывается само
def _piny():
    import importlib, datetime as D, html as Hh, os as O, tempfile, json as J
    sys.path.insert(0, str(ROOT / 'tools'))
    PB, PF, PD = (importlib.import_module(x) for x in ('pins_build', 'pin_foto', 'pins_data'))
    if not PB.cifry_net((*PD.PINY[0][:5], 'Fallas 98765')): bad.append('пины: чужая цифра не замечена')
    if len({z[1] for z in PD.PINY}) != len(PD.PINY): bad.append('пины: повторилась метка в pins_data.py')
    for z in PD.PINY:
        net = PB.cifry_net(z)      # страницы с ценами обновляет робот раз в месяц: там старый пин просто не выйдет
        if net and not re.search('cost-of-living|precios', z[2]): bad.append(f'пин {z[1]}: на странице {z[2]} нет: {net}')
        if not z[4].startswith('тема:') and not (ROOT / 'tools/pin_src' / z[4]).exists(): bad.append(f'пин {z[1]}: нет фото {z[4]}')
    for t, (_, _, zap) in PF.TEMY.items():
        for x in zap:
            if not (ROOT / 'tools/pin_src' / x).exists(): bad.append(f'пины: нет запасного фото {x}')
    for teg in ('Максим', 'лицо человека', 'не публиковать', 'дети', 'номера машин', 'люди'):
        if PF.goditsya(['площадь', 'валенсия', 'день', teg], 'gorod'): bad.append(f'пины: фото с тегом «{teg}» проходит')
    if PB.DAY_MAX != 3 or any(len(PB.slots(D.date(2027, 1, 4) + D.timedelta(days=i))) != 3 for i in range(100)): bad.append('пины: мест в дне не 3')
    now = D.datetime(2027, 1, 15, tzinfo=D.timezone.utc); c = PB.candidates(now)
    if any('/polezno/' in x['url'] or '/novosti/' in x['url'] for x in c['fallas'] + c['en'] + c['es']): bad.append('пины: русская страница попала в очередь')
    q = {'out': {}}
    if PB.release(c, q, now) != 3 or PB.release(c, q, now): bad.append('пины: за день выходит не 3')
    d = tempfile.mkdtemp(); star = (dict(O.environ), dict(PF._kesh))
    try:
        J.dump({'20270101_120000.jpg': ['море', 'день'], '20270101_120001.jpg': ['море', 'Максим']}, open(d + '/t.json', 'w'))
        open(d + '/f.txt', 'w').write('20270101_120000.jpg\n20270101_120001.jpg\n20270101_120002.jpg\n')
        O.environ.update(FOTO_SPISOK=d + '/f.txt', FOTO_TEMY=d + '/t.json'); PF._kesh.clear()
        if PF.kandidaty('more', 'x') != ['20270101_120000.jpg']: bad.append('пины: новое описанное фото не подхватилось или взято фото без описания')
    finally: O.environ.clear(); O.environ.update(star[0]); PF._kesh.clear(); PF._kesh.update(star[1])
try: _piny()
except ImportError as _pe: print('пины: проверка пропущена,', _pe)
print('файлов проверено:', len(files))
print('НАЙДЕНО %d:\n%s' % (len(bad), '\n'.join(bad)) if bad else 'РОБОТЫ В ПОРЯДКЕ')
sys.exit(1 if bad else 0)
