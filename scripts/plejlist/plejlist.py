#!/usr/bin/env python3
# plejlist.py — В ПАПКЕ КАЖДОГО РОЛИКА ЕСТЬ «плейлист.txt» С ОДНИМ КЛЮЧОМ, КОТОРЫЙ ЗНАЕТ РОБОТ (29.12.2026)
# Причина: сборщики клали упаковку без плейлиста или с ключом «НЕДВ», «БИЗ», «Налоги», которого в роботе нет,
# и робот решал сам по словам. Список ключей и правила слов — одни, в robot/fb_playlists.py, здесь не повторяются.
#   python3 plejlist.py papka <папка на диске машины> [имя ролика]   проверить и дописать/исправить файл в папке
#   python3 plejlist.py klyuch "<ключ или пусто>" "<имя папки>" <упаковка.txt>   напечатать верный ключ
# Верный ключ не трогает никогда. Ключ, подобранный по словам, — запасной вариант: при упаковке его пишет Claude по смыслу.
import sys, types, tempfile
from pathlib import Path

def _robot():
    """fb_playlists.py робота без самого робота: ему нужен common только ради путей и журнала."""
    m = types.ModuleType('common'); m.QUEUE = Path('.'); m.PROFILE = Path('.'); m.log = m.tg = lambda *a: None
    p = Path(__file__).resolve().parents[2] / 'robot' / 'fb_playlists.py'; staryj = sys.modules.get('common')
    r = types.ModuleType('fb_playlists_chtenie'); r.__file__ = str(p); sys.modules['common'] = m
    try: exec(compile(p.read_text(encoding='utf-8'), str(p), 'exec'), r.__dict__)
    finally:
        if staryj is None: sys.modules.pop('common', None)
        else: sys.modules['common'] = staryj
    return r
R = _robot()
RAZDELY = ('НЕДВ', 'БИЗ')      # это метки папок, робот их как ключ не знает: выбираем внутри раздела
ZAMENA = {'НАЛОГИ': 'ДЕНЬГИ'}

def veren(tekst):
    """Ключ, который прочитает робот, или None. Проверяет его же функция."""
    with tempfile.TemporaryDirectory() as d:
        Path(d, 'плейлист.txt').write_text(tekst or '', encoding='utf-8'); return R._from_file(Path(d)) if (tekst or '').strip() else None

def podobrat(tekst, imya, upak):
    """→ (ключ, как получен): «верный», «исправлен» или «подобран по словам»."""
    k = veren(tekst)
    if k: return k, 'верный'
    v = ((tekst or '').replace('\ufeff', '').split() or [''])[0].upper()
    if v in ZAMENA: return ZAMENA[v], 'исправлен'
    slova = imya + '\n' + upak
    if v in RAZDELY: return R.pick(slova, v + ' ' + imya), 'исправлен'
    return R.pick(slova, imya), 'подобран по словам'

def papka(p, imya=None):
    p = Path(p); f = p / 'плейлист.txt'; u = p / 'упаковка.txt'
    bylo = f.read_text(encoding='utf-8-sig').strip() if f.exists() else ''
    k, kak = podobrat(bylo, imya or p.name, u.read_text(encoding='utf-8-sig') if u.exists() else '')
    if kak != 'верный': f.write_text(k + '\n', encoding='utf-8')
    return k, kak, bylo

if __name__ == '__main__':
    if sys.argv[1:2] == ['papka']:
        k, kak, b = papka(*sys.argv[2:4]); print(k, '|', kak, '|', 'было: ' + (b or 'файла не было'))
    elif sys.argv[1:2] == ['klyuch']:
        print(podobrat(sys.argv[2], sys.argv[3], Path(sys.argv[4]).read_text(encoding='utf-8-sig'))[0])
    else: sys.exit(__doc__ or 'plejlist.py papka <папка> [имя]')
