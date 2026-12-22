#!/usr/bin/env python3
"""Архив цен (Евгений 22.12.2026): копирует фото ценников из «Посты/Фото» в «Посты/Цены/<ГГГГ-ММ>/<где снято>».
Оригиналы остаются в «Фото», их берёт робот постов. Чеки копируются в «Посты/Чеки». Место берём из разметки «_темы фото.json».
Запуск — .github/workflows/ceny-foto.yml (каждый понедельник и вручную). Повторно не копирует, руками разложенное не трогает."""
import json, re, subprocess, sys, tempfile
from collections import Counter, defaultdict
from pathlib import Path
P = 'montazh:Брокер/Посты'
GDE = [('Заправки', r'бензин|заправк|дизел'), ('Консум', r'консум|consum'), ('Lidl', r'лидл|lidl'), ('Меркадона', r'меркадон|mercadona'), ('Другие супермаркеты', r'супермаркет'),
       ('Кафе и рестораны', r'кафе|ресторан|меню|макдон|mcdonald|кофе'), ('Услуги', r'услуги|парикмахер|салон'), ('Жильё, витрины агентств', r'недвижим|агентство|жильё'),
       ('Транспорт', r'автобус|метро|транспорт|парковк'), ('Аптеки', r'аптек'), ('Рынки', r'рынок'), ('Другие магазины', r'')]


def rc(*a): return subprocess.run(['rclone', *a], capture_output=True, text=True)
def spisok(p): return {x for x in rc('lsf', '--files-only', p).stdout.split('\n') if x}


def main():
    t = json.loads(rc('cat', f'{P}/Фото/_темы фото.json').stdout); fo, isp = spisok(f'{P}/Фото'), spisok(f'{P}/Фото/использованные')
    est = {x.rsplit('/', 1)[-1] for x in rc('lsf', '-R', '--files-only', f'{P}/Цены').stdout.split('\n') if x}
    est_ch = {x.rsplit('/', 1)[-1] for x in rc('lsf', '-R', '--files-only', f'{P}/Чеки').stdout.split('\n') if x}
    plan, itog = defaultdict(list), Counter()
    for k, v in t.items():
        s = ' '.join(v).lower() if isinstance(v, list) else str(v).lower()
        src = 'Фото' if k in fo else 'Фото/использованные' if k in isp else None
        m = re.match(r'(20\d\d)(\d\d)\d\d', k)
        if not src or not m or 'обменка' in s or 'дубль кадра' in s or 'харьков' in s or '_4x5' in k: continue
        if re.search(r'\bчек\b', s):
            if k not in est_ch: plan[(src, 'Чеки')].append(k)
            continue
        eda = 'меркадон' in s and not re.search(r'касса|тележки|зал люди|режим|микроволновка|автомат', s)
        if not (re.search(r'\bцен[аы]|ценник|бензин|заправк|\bменю\b', s) or eda) or k in est: continue
        gde = next(n for n, r in GDE if re.search(r, s))
        plan[(src, f'Цены/{m[1]}-{m[2]}/{gde}')].append(k)
    for (src, kuda), f in sorted(plan.items(), key=lambda x: x[0][1]):
        with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8') as h: h.write('\n'.join(f))
        r = rc('copy', f'{P}/{src}', f'{P}/{kuda}', '--files-from', h.name, '--no-traverse')
        if r.returncode: print(f'::error::{kuda}: {r.stderr[-300:]}')
        else: itog[kuda] += len(f)
    print('::notice title=[1]::' + '%0A'.join(f'{k}: {n}' for k, n in itog.items()) + f'%0Aвсего скопировано {sum(itog.values())}')


if __name__ == '__main__': main()
