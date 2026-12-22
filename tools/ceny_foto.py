#!/usr/bin/env python3
"""Архив цен (Евгений 22.12.2026, перенос вместо копии с 23.12.2026): фото магазинов, ценников и заправок переезжают
из «Посты/Фото» в «Посты/Цены/<ГГГГ-ММ>/<магазин>», чеки — в «Посты/Чеки». Место берём из разметки «_темы фото.json»,
записи в ней остаются. Робот постов находит эти фото по имени сам (textposts.py, PRICES).
Запуск — .github/workflows/ceny-foto.yml (каждую ночь и вручную), «--proba» только показывает план."""
import json, re, subprocess, sys, tempfile
from collections import Counter, defaultdict
from pathlib import Path
P = 'montazh:Брокер/Посты'
GDE = [('Заправки', r'бензин|заправк|дизел'), ('Консум', r'консум|consum'), ('Lidl', r'лидл|lidl'), ('Меркадона', r'меркадон|mercadona'), ('Другие супермаркеты', r'супермаркет'),
       ('Кафе и рестораны', r'кафе|ресторан|меню|макдон|mcdonald|кофе'), ('Услуги', r'услуги|парикмахер|салон'), ('Жильё, витрины агентств', r'недвижим|агентство|жильё'),
       ('Транспорт', r'автобус|метро|транспорт|парковк'), ('Аптеки', r'аптек'), ('Рынки', r'рынок'), ('Другие магазины', r'')]


def rc(*a): return subprocess.run(['rclone', *a], capture_output=True, text=True)
def spisok(p): return {x for x in rc('lsf', '--files-only', p).stdout.split('\n') if x}


# 23.12.2026: эти разделы ПЕРЕНОСЯТСЯ из «Фото» целиком. Кафе, жильё, услуги, транспорт и аптеки остаются в «Фото»
# (их снимки нужны обычным постам), в «Цены» идёт копия.
PERENOS = {'Меркадона', 'Консум', 'Lidl', 'Другие супермаркеты', 'Другие магазины', 'Рынки', 'Заправки'}


def razdel(k, v):
    """Куда фото: ('Чеки' | «Цены/месяц/место», переносить ли) или None — остаётся в «Фото»."""
    s = ' '.join(v).lower() if isinstance(v, list) else str(v).lower()
    m = re.match(r'(20\d\d)(\d\d)\d\d', k)
    if not m or re.search('обменка|харьков|забастов|протест', s) or '_4x5' in k: return None
    if re.search(r'\bчек\b', s): return 'Чеки', True
    super_ = re.search(r'меркадон|mercadona|консум|consum|лидл|lidl|супермаркет', s)
    if not (super_ or re.search(r'\bцен[аы]|ценник|бензин|заправк|\bменю\b', s)): return None
    gde = next(n for n, r in GDE if re.search(r, s))
    return f'Цены/{m[1]}-{m[2]}/{gde}', gde in PERENOS


def main():
    proba = '--proba' in sys.argv
    t = json.loads(rc('cat', f'{P}/Фото/_темы фото.json').stdout); fo, isp = spisok(f'{P}/Фото'), spisok(f'{P}/Фото/использованные')
    est = {}
    for d in ('Цены', 'Чеки'):
        for x in rc('lsf', '-R', '--files-only', f'{P}/{d}').stdout.split('\n'):
            if x: est[(d, x.rsplit('/', 1)[-1])] = f'{d}/{x}'.rsplit('/', 1)[0]
    plan, itog = defaultdict(list), Counter()
    for k, v in t.items():
        r = razdel(k, v)
        if not r: continue
        kuda, ubrat = r; uzhe = est.get((kuda.split('/')[0], k))
        if k in fo:
            if uzhe and not ubrat: continue
            plan[('move' if ubrat else 'copy', 'Фото', uzhe or kuda)].append(k)
        elif k in isp and not uzhe: plan[('copy', 'Фото/использованные', kuda)].append(k)
    for (kak, src, kuda), f in sorted(plan.items(), key=lambda x: x[0][2]):
        itog[f'{kak} {src} → {kuda}'] += len(f)
        if proba: continue
        with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8') as h: h.write('\n'.join(f))
        # одинаковый файл уже в архиве — перенос просто убирает оригинал из «Фото» (в корзину Диска); другой файл с тем же именем не трогаем
        r = rc(kak, f'{P}/{src}', f'{P}/{kuda}', '--files-from', h.name, '--no-traverse', '--immutable')
        if r.returncode: print(f'::error::{kuda}: {r.stderr[-300:]}')
    print('::notice title=[1]::' + ('ПРОБА%0A' if proba else '') + '%0A'.join(f'{k}: {n}' for k, n in itog.items()) + f'%0Aвсего {sum(itog.values())}')
    print(f"::notice title=[2]::в «Фото» было {len(fo)}, стало {len(spisok(P + '/Фото'))}")


if __name__ == '__main__': main()
