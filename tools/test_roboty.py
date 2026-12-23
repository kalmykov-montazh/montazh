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
    if isinstance(fn, ast.FunctionDef) and fn.name in ('tizer_v_stroku', 'bez_meta', 'sekcii', 'chistka'):
        exec(compile(ast.Module([fn], []), 'novosti_robot', 'exec'), ns)
if ns['bez_meta'](ns['tizer_v_stroku'](SH.format('\nВторая строка.'))).split('\n')[0] != 'Заголовок поста':
    bad.append('робот-автор: анонс в 2 строки становится заголовком')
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
