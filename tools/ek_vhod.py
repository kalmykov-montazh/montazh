#!/usr/bin/env python3
"""23.12.2026: срочный пост в канал экономики можно положить с Диска, без доступа к GitHub.
22.12 радар нашёл пенсии +3,5%, а в канал не положил: у задач по расписанию нет доступа к репозиторию.
Папка «Брокер/Посты/Экономика вход», файл .txt в формате ekonomika/README.md. novosti-sait.yml забирает каждые 20 минут.
Запуск: python3 tools/ek_vhod.py <папка с файлами> → печатает «взял <исходное имя>» или «СЛОМАН <имя>: причина»."""
import datetime, re, sys
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import ekonomika_build as eb  # noqa: E402


def prichina(text):
    meta, zag, abz = eb.parse(text)
    if len(zag) < 12 or zag.startswith('@') or len(zag) > 160: return 'нет заголовка или он слишком длинный'
    if len(abz) < 3 or sum(map(len, abz)) < 300: return 'текст оборван или слишком короткий'
    if any(a.startswith('@') or '===' in a for a in abz): return 'служебная строка внутри текста'
    return ''


def main(src):
    vhod = ROOT / 'ekonomika/vhod'
    now = datetime.datetime.now(ZoneInfo('Europe/Madrid'))
    est = {re.sub(r'\W+', '', eb.parse(f.read_text('utf-8'))[1].lower()) for f in vhod.glob('*.txt')}
    for n, f in enumerate(sorted(Path(src).glob('*.txt'))):
        t = f.read_text('utf-8', errors='replace').lstrip('\ufeff').replace('\r\n', '\n').strip() + '\n'
        s = prichina(t)
        if not s and re.sub(r'\W+', '', eb.parse(t)[1].lower()) in est: s = 'такой заголовок уже был'
        if s: print(f'СЛОМАН {f.name}: {s}'); continue
        (vhod / f'{now + datetime.timedelta(minutes=n):%Y-%m-%d_%H%M}_s-diska.txt').write_text(t, 'utf-8')
        print(f'взял {f.name}')


if __name__ == '__main__':
    main(sys.argv[1])
