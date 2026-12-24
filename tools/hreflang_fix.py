#!/usr/bin/env python3
"""Связь языковых версий страниц (hreflang) — одна точка для всего сайта (11.12.2026).

Почему: каждый сборщик (статьи, новости, ипотека, юристы, страховка, магазины, EN/ES) ставил метки по-своему,
и связь ломалась: ипотека на EN/UA показывала «русская версия = эта же страница», а русские страницы страховки,
покупок, поездок и «Полезного» не ссылались обратно на EN/ES. На сайте обменки такая же поломка в ноябре 2026
уронила позиции в Google.

Что делает: собирает группы страниц-переводов (по меткам, которые уже стоят, + список EXTRA ниже), язык каждой
страницы берёт из <html lang>, и на КАЖДУЮ страницу группы ставит один и тот же полный набор:
ru / uk / en / es (какие есть) + x-default (английская, если есть, иначе русская). Canonical не трогает, только проверяет.

Запуск: python3 tools/hreflang_fix.py            — исправить все страницы
        python3 tools/hreflang_fix.py --check    — только проверить, ничего не менять (код выхода 1 при ошибках)
Запускается сам в конце tools/kg_v2.py (его вызывают все сборщики сайта).
"""
import os, re, sys, glob

SAIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sait')
SAIT = os.path.normpath(SAIT)
BASE = 'https://kalmykovgroup.com'
SKIP = ('montazh/', 'tg-test/', 'escuelas-captura/', 'functions/', '_i18n/', '_kg/', 'pins/', 'soc/', 'prazdniki/',
        'google', 'yandex', 'sait-varianty/')
LANGS = ('ru', 'uk', 'en', 'es', 'nl', 'de')   # nl, de — 6 страниц под покупку, 24.12.2026
# Переводы, у которых на страницах пока нет меток вовсе — связываем вручную (адреса как в canonical)
EXTRA = [
    ('/shkoly/', '/en/schools/', '/es/escuelas/'),
    ('/shkoly/aip/', '/en/schools/aip/', '/es/escuelas/aip/'),
    ('/shkoly/espanole/', '/en/schools/espanole/', '/es/escuelas/espanole/'),
    ('/shkoly/euroace/', '/en/schools/euroace/', '/es/escuelas/euroace/'),
    ('/strahovka/', '/en/insurance/', '/es/seguros/'),
    ('/pokupki/', '/en/shopping/', '/es/compras/'),
    ('/poezdki/', '/en/travel/', '/es/viajes/'),
    ('/polezno/', '/en/guides/', '/es/guias/'),
]
ALT = re.compile(r'<link rel="alternate" (?:hreflang="[^"]*" href="[^"]*"|href="[^"]*" hreflang="[^"]*")\s*/?>')


def norm(u):
    u = u.split('#')[0].split('?')[0]
    if u.startswith('/'): u = BASE + u
    if u.endswith('.html'): u = u[:-5]
    if u.endswith('/index'): u = u[:-5]
    return u if u == BASE + '/' else u.rstrip('/')


def load():
    pages = {}
    for f in glob.glob(SAIT + '/**/*.html', recursive=True):
        rel = os.path.relpath(f, SAIT).replace(os.sep, '/')
        if rel.startswith(SKIP) or '/_' in rel: continue
        s = open(f, encoding='utf-8').read()
        head = s.split('</head>')[0]
        if re.search(r'<meta name="robots" content="[^"]*noindex', head): continue
        can = re.findall(r'<link rel="canonical" href="([^"]*)"', head)
        svoy = norm('/' + rel)
        if len(can) == 1 and norm(can[0]) != svoy and 'data-glavnaya' in s: continue   # 24.12.2026: старая новость той же истории, главная страница другая (intl_build, «glavnaya:»)
        lang = re.search(r'<html lang="([a-zA-Z-]+)"', s)
        alts = re.findall(r'hreflang="([^"]*)" href="([^"]*)"', head) + [(b, a) for a, b in re.findall(r'<link rel="alternate" href="([^"]*)" hreflang="([^"]*)"', head)]
        pages[rel] = dict(f=f, s=s, can=can, lang=(lang.group(1)[:2].lower() if lang else '?'), alts=alts)
    return pages


def main(check=False):
    pages = load()
    by = {}
    for r, p in pages.items():
        if p['can']: by.setdefault(norm(p['can'][0]), r)
    for r, p in pages.items():
        u = norm('/' + r)
        by.setdefault(u, r)
    errs = []
    # canonical: один и на себя
    for r, p in pages.items():
        if len(p['can']) != 1: errs.append('%s: canonical %d шт.' % (r, len(p['can']))); continue
        if by.get(norm(p['can'][0])) != r: errs.append('%s: canonical ведёт на другую страницу %s' % (r, p['can'][0]))
    # группы
    parent = {r: r for r in pages}
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b): parent[find(a)] = find(b)
    for r, p in pages.items():
        for code, h in p['alts']:
            if code == 'x-default': continue
            t = by.get(norm(h))
            if t: union(r, t)
    for grp in EXTRA:
        ids = [by.get(norm(u)) for u in grp]
        ids = [i for i in ids if i]
        for i in ids[1:]: union(ids[0], i)
    groups = {}
    for r in pages: groups.setdefault(find(r), []).append(r)
    changed = 0
    for g in groups.values():
        if len(g) < 2: continue
        bylang = {}
        bad = False
        for r in g:
            l = pages[r]['lang']
            if l not in LANGS or l in bylang:
                errs.append('группа %s: два раза язык %s (%s и %s) — не трогаю' % (sorted(g)[0], l, bylang.get(l), r)); bad = True; break
            bylang[l] = r
        if bad: continue
        url = {l: BASE + norm(pages[r]['can'][0] if pages[r]['can'] else '/' + r).replace(BASE, '') for l, r in bylang.items()}
        url = {l: (u if u != BASE else BASE + '/') for l, u in url.items()}
        # адреса в метках пишем так же, как в canonical страницы (со слешем на конце, если он там есть)
        for l, r in bylang.items():
            if pages[r]['can']: url[l] = pages[r]['can'][0]
        xd = url.get('en') or url.get('ru')
        tags = ''.join('<link rel="alternate" hreflang="%s" href="%s">' % (l, url[l]) for l in LANGS if l in url) + \
            '<link rel="alternate" hreflang="x-default" href="%s">' % xd
        for r in g:
            p = pages[r]
            want = sorted([(l, url[l]) for l in url] + [('x-default', xd)])
            if sorted(p['alts']) == want: continue
            if check:
                errs.append('%s: метки не совпадают с группой (%s)' % (r, ', '.join(sorted(url)))); continue
            s = p['s']
            head, sep, rest = s.partition('</head>')
            head = ALT.sub('', head)
            if '<link rel="canonical"' in head:
                head = head.replace('<link rel="canonical"', tags + '<link rel="canonical"', 1)
            else:
                head = head + tags
            open(p['f'], 'w', encoding='utf-8').write(head + sep + rest)
            changed += 1
    if errs: print('hreflang: замечания:\n  ' + '\n  '.join(errs[:40]))
    print('hreflang: групп переводов %d, исправлено страниц %d' % (sum(1 for g in groups.values() if len(g) > 1), changed))
    return errs


if __name__ == '__main__':
    chk = '--check' in sys.argv
    e = main(check=chk)
    if chk and e: sys.exit(1)
