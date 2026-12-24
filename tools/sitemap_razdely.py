# -*- coding: utf-8 -*-
"""18.12.2026, решение Евгения: карта сайта по языкам и разделам, чтобы в Search Console было видно,
какой раздел Google берёт, а какой нет. Общая sait/sitemap.xml остаётся как есть (её правят сборки),
отсюда раскладываем её адреса по файлам sait/sitemap-<раздел>.xml.
Зовут: tools/kg_v2.py run_all (все сборки) и .github/workflows/llms.yml (раз в день, подстраховка)."""
import os, re
SAIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sait')
HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
RAZDELY = ('uslugi-ru', 'uslugi-ua', 'statyi-ru', 'statyi-ua', 'novosti-ru', 'novosti-ua', 'en', 'es')


def razdel(put):
    if re.match(r'/en(/|$)', put): return 'en'
    if re.match(r'/es(/|$)', put): return 'es'
    ua = 'ua' if re.search(r'(/ua(/|$)|-ua$|-ua\.html$)', put) else 'ru'
    for nach, imya in (('/polezno', 'statyi'), ('/gaidy', 'statyi'), ('/novosti', 'novosti')):
        if put.startswith(nach): return f'{imya}-{ua}'
    return f'uslugi-{ua}'


def dopisat():
    """24.12.2026: сборка EN/ES стирала из карты страницы поездок, магазинов и калькуляторов, а русские страницы партнёров
    (растаможка, мебель, перевод денег…) в неё вообще не попадали: 15 страниц Google в карте не видел. Теперь всё, что открыто
    для поиска (canonical на саму себя, нет noindex), дописывается само перед раскладкой по разделам."""
    p = os.path.join(SAIT, 'sitemap.xml'); s = open(p, encoding='utf-8').read()
    est = set(re.findall(r'<loc>([^<]+)</loc>', s)); add = []
    for d, papki, files in os.walk(SAIT):
        papki[:] = [x for x in papki if not x.startswith('_') and x != 'functions']
        for f in files:
            if not f.endswith('.html') or f in ('404.html', 'legal.html'): continue
            t = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
            c = re.search(r'<link rel="canonical" href="(https://kalmykovgroup\.com[^"]*)"', t)
            if not c or c.group(1) in est or re.search(r'<meta[^>]+name="robots"[^>]+noindex', t): continue
            put = c.group(1)[len('https://kalmykovgroup.com'):]
            rel = os.path.relpath(os.path.join(d, f), SAIT).replace(os.sep, '/')
            if rel in ((put + 'index.html').lstrip('/'), put.lstrip('/') + '.html'): add.append(c.group(1)); est.add(c.group(1))
    if add:
        s = re.sub(r'\s*</urlset>\s*$', '', s) + ''.join(f'\n  <url><loc>{u}</loc></url>' for u in sorted(add)) + '\n</urlset>\n'
        open(p, 'w', encoding='utf-8').write(s); print('в карту сайта дописано:', len(add), ' '.join(sorted(add)))
    return add


def main():
    dopisat()
    s = open(os.path.join(SAIT, 'sitemap.xml'), encoding='utf-8').read()
    kuchi = {r: [] for r in RAZDELY}
    for blok, loc in re.findall(r'(<url>\s*<loc>([^<]+)</loc>.*?</url>)', s, re.S):
        kuchi[razdel(re.sub(r'^https?://[^/]+', '', loc) or '/')].append('  ' + blok)
    for r, spisok in kuchi.items():
        p = os.path.join(SAIT, f'sitemap-{r}.xml')
        new = HEAD + '\n'.join(spisok) + '\n</urlset>\n'
        if not os.path.exists(p) or open(p, encoding='utf-8').read() != new:
            open(p, 'w', encoding='utf-8').write(new)
    print('sitemap_razdely:', {r: len(x) for r, x in kuchi.items()}, 'всего', sum(map(len, kuchi.values())))


if __name__ == '__main__':
    main()
