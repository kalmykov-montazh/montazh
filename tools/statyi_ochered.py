#!/usr/bin/env python3
# Очередь готовых статей (решение Евгения 11.12.2026: «написать, но сразу не публиковать, а поставить в очередь»).
# Готовые статьи лежат в robot/statyi_ochered/<ГГГГ-ММ-ДД>/{ru,ua,en,es}/<адрес>.md.
# Каждое утро робот (.github/workflows/statyi-ochered.yml) берёт папки с датой не позже сегодняшней (Мадрид),
# раскладывает файлы в исходники сайта, ставит в шапку сегодняшнюю дату, собирает сайт и пишет адреса в очередь индексации.
# Даты выбирать в дни без обычных статей (задача «Статьи на сайт» выходит пн, чт, сб) — по одной статье в день.
import sys, re, shutil, subprocess, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
Q = ROOT / 'robot/statyi_ochered'
S = ROOT / 'sait'
DEST = {'ru': S / 'polezno/_src', 'ua': S / 'polezno/_src_ua', 'en': S / 'en/_src', 'es': S / 'es/_src'}
URL = {'ru': 'https://kalmykovgroup.com/polezno/{}', 'ua': 'https://kalmykovgroup.com/polezno/ua/{}',
       'en': 'https://kalmykovgroup.com/en/guides/{}', 'es': 'https://kalmykovgroup.com/es/guias/{}'}
OCHERED = ROOT / 'robot/indeksaciya_ochered.md'
ZHURNAL = ROOT / 'robot/statyi_ochered_zhurnal.md'


def main():
    dry = '--dry' in sys.argv
    today = datetime.datetime.now(ZoneInfo('Europe/Madrid')).date()
    papki = sorted(p for p in Q.glob('20??-??-??') if p.is_dir() and p.name <= today.isoformat()) if Q.is_dir() else []
    if not papki:
        print('Очередь: на сегодня статей нет'); return 0
    adresa, vyshlo = [], []
    for p in papki:
        for lang, dest in DEST.items():
            for f in sorted((p / lang).glob('*.md')):
                t = f.read_text(encoding='utf-8')
                if lang != 'ua':
                    t = re.sub(r'^date:.*$', f'date: {today.isoformat()}', t, count=1, flags=re.M)
                print(f'{p.name} {lang} {f.stem}')
                if not dry:
                    dest.mkdir(parents=True, exist_ok=True)
                    (dest / f.name).write_text(t, encoding='utf-8')
                adresa.append(URL[lang].format(f.stem))
                if lang == 'ru': vyshlo.append(f.stem)
        if not dry: shutil.rmtree(p)
    if dry: return 0
    r = subprocess.run([sys.executable, str(ROOT / 'tools/polezno_build.py')], capture_output=True, text=True, cwd=ROOT)
    print(r.stdout[-1500:], r.stderr[-1500:])
    if r.returncode: print('::error::сборка сайта упала'); return 1
    with OCHERED.open('a', encoding='utf-8') as fo:
        for a in adresa: fo.write(f'{today.isoformat()} | {a} | \n')
    with ZHURNAL.open('a', encoding='utf-8') as fo:
        fo.write(f'- {today:%d.%m.%Y} | вышли из очереди: {", ".join(vyshlo) or "—"} | адресов {len(adresa)}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
