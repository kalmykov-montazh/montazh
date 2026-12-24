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
for f in sorted((ROOT / 'ekonomika/vhod').glob('*.txt')):
    m, t, p = e.parse(f.read_text('utf-8'))
    if not t or not p or t.startswith('@') or any(x.startswith('@') for x in p) or t in m.get('тизер', '').split('. ')[1:]:
        bad.append(f'экономика, файл {f.name}: заголовок «{t}»')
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
print('файлов проверено:', len(files))
print('НАЙДЕНО %d:\n%s' % (len(bad), '\n'.join(bad)) if bad else 'РОБОТЫ В ПОРЯДКЕ')
sys.exit(1 if bad else 0)
