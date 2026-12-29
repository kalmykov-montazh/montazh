#!/usr/bin/env python3
"""Проверка «сайт на 4 языках одинаково» (правило Евгения 10.12.2026, файл проекта «Сайт — 4 языка сразу»).
Запуск: python3 tools/proverka_4yazyka.py — печатает, чего не хватает на UA, EN, ES. Пусто = всё на месте.
"""
import re, glob, os
from pathlib import Path

S = Path(__file__).resolve().parent.parent / 'sait'
SKIP_GO = {'tp', 'yt', 'razbor', 'rastamozhka', 'montazh', 'remont', 'kondicionery', 'zhile', 'perevodchik', 'diplom', 'avtotur'}   # 13.12.2026: ремонт и кондиционеры — местные русскоязычные мастера, на EN/ES не ставим (правило 22.11)          # русскоязычные услуги, на EN/ES не переносим (решение 10.12.2026); yt — длинные видео на русском, только RU и UA (29.12.2026)
NO_INTL = {'rastamozhka', 'zashchit', 'ukrain', 'govoryat-po-russki', 's-chego-nachat-v-ispanii'}   # темы только для русскоязычных и украинцев (решение 16.12.2026)
bad = 0


def go(f):
    return set(re.findall(r'/go/([a-z0-9_]+)', (S / f).read_text(encoding='utf-8')))


ru = go('index.html')
for name, f in (('UA', 'ua.html'), ('EN', 'en/index.html'), ('ES', 'es/index.html')):
    extra = set() if name == 'UA' else go({'EN': 'en/travel/index.html', 'ES': 'es/viajes/index.html'}[name]) | go({'EN': 'en/shopping/index.html', 'ES': 'es/compras/index.html'}[name])  # 13.12.2026: на EN/ES разделы поездок и магазинов — на своих страницах
    if 'iatiglobal' in extra: extra.add('iati')   # 13.12.2026: на EN та же страховка IATI идёт английской ссылкой iatiglobal
    miss = sorted(ru - go(f) - extra - (SKIP_GO if name != 'UA' else {'tp'}))
    if miss: bad += 1; print(f'{name} главная: нет ссылок /go/', ', '.join(miss))

for f in ('en/index.html', 'es/index.html', 'en/shopping/index.html', 'es/compras/index.html', 'en/travel/index.html', 'es/viajes/index.html'):
    p = S / f
    if not p.exists(): bad += 1; print('нет страницы', f); continue
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', p.read_text(encoding='utf-8'), flags=re.S)
    cyr = sorted(set(x.strip() for x in re.findall(r'>([^<]*[А-Яа-яЁё][^<]*)<', t)))
    if cyr: bad += 1; print(f, 'кириллица:', ' | '.join(cyr[:8]))

for p in sorted(glob.glob(str(S / 'polezno/_src/*.md'))):
    s = os.path.basename(p)[:-3]
    h = open(p, encoding='utf-8').read().split('---\n', 1)[0]
    need = []
    if not (S / 'polezno/_src_ua' / (s + '.md')).exists(): need.append('UA')
    if not any(x in s for x in NO_INTL):
        if not re.search(r'^alt_en:', h, re.M): need.append('EN')
        if not re.search(r'^alt_es:', h, re.M): need.append('ES')
    if need: bad += 1; print('статья', s, '— нет', ', '.join(need))

print('ВСЁ НА 4 ЯЗЫКАХ' if not bad else f'Итого расхождений: {bad}')
