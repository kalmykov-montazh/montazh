# -*- coding: utf-8 -*-
"""18.12.2026, решение Евгения: карта сайта по языкам и разделам, чтобы в Search Console было видно,
какой раздел Google берёт, а какой нет. Общая sait/sitemap.xml остаётся как есть (её правят сборки),
отсюда раскладываем её адреса по файлам sait/sitemap-<раздел>.xml.
Зовут: tools/kg_v2.py run_all (все сборки) и .github/workflows/llms.yml (раз в день, подстраховка)."""
import os, re
SAIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sait')
HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
RAZDELY = ('uslugi-ru', 'uslugi-ua', 'statyi-ru', 'statyi-ua', 'novosti-ru', 'novosti-ua', 'en', 'es', 'nl-de')


def razdel(put):
    if re.match(r'/en(/|$)', put): return 'en'
    if re.match(r'/es(/|$)', put): return 'es'
    if re.match(r'/(nl|de)/', put): return 'nl-de'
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


def novosti_google(segodnya=None):
    """24.12.2026: карта для Google Новостей: только новости за 2 последних дня, 4 языка. Google ходит в неё чаще, чем в общую."""
    import datetime, html
    den = segodnya or (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)).date(); out = []
    for u in re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(SAIT, 'sitemap.xml'), encoding='utf-8').read()):
        put = re.sub(r'^https?://[^/]+/', '', u); m = re.search(r'/(20\d\d-\d\d-\d\d)-', '/' + put)
        if not m or not 0 <= (den - datetime.date.fromisoformat(m.group(1))).days <= 2: continue
        p = os.path.join(SAIT, put + '.html')
        if not os.path.exists(p): continue
        t = open(p, encoding='utf-8').read()
        z = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S); l = re.search(r'<html lang="([a-z]{2})', t); d = re.search(r'"datePublished": ?"([^"]+)"', t)
        if not z or not l: continue
        zag = html.escape(html.unescape(re.sub(r'<[^>]+>', '', z.group(1)).strip()), quote=False)
        out.append(f'  <url><loc>{u}</loc><news:news><news:publication><news:name>Kalmykov Group</news:name><news:language>{l.group(1)}</news:language></news:publication>'
                   f'<news:publication_date>{d.group(1) if d else m.group(1)}</news:publication_date><news:title>{zag}</news:title></news:news></url>')
    new = HEAD.replace('0.9">', '0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">') + '\n'.join(out) + '\n</urlset>\n'
    p = os.path.join(SAIT, 'sitemap-news.xml')
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != new: open(p, 'w', encoding='utf-8').write(new)
    print('sitemap-news:', len(out)); return out


def odin_raz():
    """24.12.2026: адрес в карте один раз. Страницы NL и DE дописывались при каждой сборке, набралось по 35 повторов."""
    p = os.path.join(SAIT, 'sitemap.xml'); s = open(p, encoding='utf-8').read(); bylo = set(); snyato = 0
    def f(m):
        nonlocal snyato
        if m.group(2) in bylo: snyato += 1; return ''
        bylo.add(m.group(2)); return m.group(0)
    new = re.sub(r'(\n?[ \t]*)<url>\s*<loc>([^<]+)</loc>.*?</url>', f, s, flags=re.S)
    if snyato: open(p, 'w', encoding='utf-8').write(new); print('карта сайта: снято повторов', snyato)
    return snyato


def main():
    dopisat(); novosti_google()
    odin_raz()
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
