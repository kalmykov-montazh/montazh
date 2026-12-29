#!/usr/bin/env python3
# 16.12.2026 (Евгений: «на украинской версии всё должно быть, переводи»): украинские версии страниц партнёров и каталогов.
# Источник — русская страница <папка>/index.html, результат — <папка>/ua.html (адрес /<папка>/ua, как /ipoteka/ua и /yuristy/ua).
# Перевод — словарь sait/_i18n/ua.json (как у главной, tools/ua_build.translate). Значения <option> не переводятся (формы партнёров).
# Ссылки внутри ведут на украинские версии, где они есть; заявки с украинских страниц приходят с меткой ...ua в источнике.
# Запуск: python3 tools/ua_pages.py [--check] — --check печатает строки без перевода. Запускается из tools/intl_build.py.
import re, json, sys
from pathlib import Path
SITE = Path(__file__).resolve().parent.parent / 'sait'
sys.path.insert(0, str(Path(__file__).resolve().parent))

# страницы нового вида собирают украинскую версию сами (tools/shkoly_build.py)
NOVYE = ['shkoly', 'shkoly/aip', 'shkoly/espanole', 'shkoly/euroace']
PAGES = ['strahovka', 'poezdki', 'pokupki', 'specialisty',
         'oae', 'zhile', 'kondicionery', 'mebel', 'upravlenie', 'perevod-deneg', 'rastamozhka', 'perevodchik', 'diplom', 'avtotur', 'montazh']

def ua_url(path):
    """/shkoly/aip/ -> /shkoly/aip/ua, если украинская версия есть."""
    p = path.strip('/')
    if p == '': return '/ua'
    if p in PAGES + NOVYE or p in ('yuristy', 'ipoteka'): return f'/{p}/ua'
    if p == 'novosti': return '/novosti/ua/'
    if p.startswith('novosti/') and (SITE / 'novosti' / 'ua' / (p.split('/', 1)[1] + '.html')).exists(): return '/novosti/ua/' + p.split('/', 1)[1]
    if p.startswith('polezno/') and (SITE / 'polezno' / 'ua' / (p.split('/', 1)[1] + '.html')).exists(): return '/polezno/ua/' + p.split('/', 1)[1]
    return None

def relink(s):
    def fix(m):
        href = m.group(2); base, _, tail = href.partition('?'); base, _, anc = base.partition('#')
        u = ua_url(base) if base.startswith('/') and not base.startswith('//') else None
        if not u: return m.group(0)
        if base.rstrip('/') == '/yuristy/zayavka': return m.group(0)
        return m.group(1) + u + ('?' + tail if tail else '') + ('#' + anc if anc else '') + m.group(3)
    # переключатель языков (hreflang / lang) не трогаем
    s = re.sub(r'<a\b[^>]*>', lambda t: t.group(0) if ('hreflang=' in t.group(0) or ' lang="' in t.group(0)) else re.sub(r'(href=")(/[^"]*)(")', fix, t.group(0)), s)
    # заявки юристам — украинская форма
    s = re.sub(r'href="/yuristy/zayavka/\?([^"]*)"', lambda m: m.group(0) if 'lang=' in m.group(1) else f'href="/yuristy/zayavka/?{m.group(1)}&amp;lang=ua"', s)
    s = s.replace('href="/yuristy/zayavka/"', 'href="/yuristy/zayavka/?lang=ua"')
    return s

def build(check=False):
    import ua_build, kg_v2
    d = json.loads((SITE / '_i18n' / 'ua.json').read_text(encoding='utf-8'))
    miss_all = {}
    for p in PAGES:
        src = SITE / p / 'index.html'
        if not src.exists(): print('нет', src); continue
        s = kg_v2.strip(src.read_text(encoding='utf-8'))
        s, miss = ua_build.translate(s, d)
        if miss: miss_all[p] = list(dict.fromkeys(miss))
        url_ru = f'https://kalmykovgroup.com/{p}/'; url_ua = f'https://kalmykovgroup.com/{p}/ua'
        s = s.replace('<html lang="ru"', '<html lang="uk"', 1)
        s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url_ua}">', s, count=1)
        s = s.replace('content="ru_RU"', 'content="uk_UA"')
        s = re.sub(r'(<meta property="og:url" content=")[^"]*', r'\g<1>' + url_ua, s, count=1)
        alt = f'<link rel="alternate" hreflang="ru" href="{url_ru}"><link rel="alternate" hreflang="uk" href="{url_ua}">'
        s = s.replace('</head>', alt + '</head>', 1)
        s = relink(s)
        s = s.replace("(q.get('src')||'site')", "((q.get('src')||'site')+'ua')")
        (SITE / p / 'ua.html').write_text(s, encoding='utf-8')
        # у русской страницы — ссылка на украинскую версию (hreflang_fix свяжет все языки)
        r = src.read_text(encoding='utf-8')
        if f'hreflang="uk" href="{url_ua}"' not in r:
            r = r.replace('</head>', f'<link rel="alternate" hreflang="uk" href="{url_ua}">' + ('' if 'hreflang="ru"' in r else f'<link rel="alternate" hreflang="ru" href="{url_ru}">') + '</head>', 1)
            src.write_text(r, encoding='utf-8')
    # карта сайта: украинские версии
    sm = SITE / 'sitemap.xml'; t = sm.read_text(encoding='utf-8')
    for p in PAGES:
        u = f'https://kalmykovgroup.com/{p}/ua'
        if f'<loc>{u}</loc>' not in t: t = t.replace('</urlset>', f'<url><loc>{u}</loc></url>\n</urlset>')
    sm.write_text(t, encoding='utf-8')
    n = sum(len(v) for v in miss_all.values())
    if check:
        for k, v in miss_all.items():
            for x in v: print(k, '|', x)
    print('ua_pages: страниц', len(PAGES), ', строк без перевода', n)
    return miss_all

if __name__ == '__main__':
    build('--check' in sys.argv)
    # 22.12.2026: при отдельном запуске метки языков оставались двойными, а подписи русскими (15 страниц партнёров) — доводим до конца всегда
    import kg_v2, help_yurist; kg_v2.run_all(); help_yurist.run()
