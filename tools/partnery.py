#!/usr/bin/env python3
# Коды партнёрских сетей на всех страницах kalmykovgroup.com (решение Евгения 06.12.2026).
#   Awin Convert-a-Link (MasterTag, publisher 3169689) — обычные ссылки на магазины Awin сами становятся партнёрскими.
#   Skimlinks (publisher 314340X1803139) — то же для магазинов Skimlinks.
# Эти скрипты ставят cookie, поэтому грузятся ТОЛЬКО после «Принять» в плашке cookie (та же отметка kg_cookies, что у
# Google Analytics в tools/ga.py). Без согласия ссылки остаются обычными и работают.
# Запускается в конце tools/intl_build.py, можно вручную: python3 tools/partnery.py
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
SKIP = {'tg-test', 'montazh'}
MARK = '<!-- KG partnery 06.12.2026 -->'
URLS = [
    'https://www.dwin2.com/pub.3169689.min.js',
    'https://s.skimresources.com/js/314340X1803139.skimlinks.js',
]

SNIPPET = (MARK + "<script>(function(){var U=" + str(URLS).replace("'", '"') + ";"
           "function L(){if(window.kgPL)return;window.kgPL=1;U.forEach(function(u){var s=document.createElement('script');"
           "s.async=true;s.src=u;document.body.appendChild(s)})}"
           "var v=null;try{v=localStorage.getItem('kg_cookies')}catch(e){}if(v==='yes')L();"
           "document.addEventListener('click',function(e){var t=e.target;if(t&&t.closest&&t.closest('#kgck button[data-v=\"yes\"]'))setTimeout(L,0)})"
           "})()</script>")

# Текст плашки cookie: теперь упоминает и партнёрские ссылки (было только Google Analytics)
OLD_NEW = [
    ('Сайт использует cookie Google Analytics, чтобы понимать, откуда приходят посетители',
     'Сайт использует cookie Google Analytics и партнёрских ссылок, чтобы понимать, откуда приходят посетители'),
    ('Сайт використовує cookie Google Analytics, щоб розуміти, звідки приходять відвідувачі',
     'Сайт використовує cookie Google Analytics і партнерських посилань, щоб розуміти, звідки приходять відвідувачі'),
    ('We use Google Analytics cookies to understand where our visitors come from',
     'We use Google Analytics and affiliate-link cookies to understand where our visitors come from'),
    ('Usamos cookies de Google Analytics para saber de dónde vienen nuestros visitantes',
     'Usamos cookies de Google Analytics y de enlaces de afiliados para saber de dónde vienen nuestros visitantes'),
]


def add_all():
    n = 0
    for f in SITE.rglob('*.html'):
        if SKIP & set(f.relative_to(SITE).parts) or f.name.startswith('google'):
            continue
        s = f.read_text(encoding='utf-8', errors='ignore')
        s0 = s
        for a, b in OLD_NEW:
            s = s.replace(a, b)
        if MARK not in s and '</body>' in s:
            i = s.rindex('</body>')
            s = s[:i] + SNIPPET + s[i:]
            n += 1
        if s != s0:
            f.write_text(s, encoding='utf-8')
    return n


if __name__ == '__main__':
    print('партнёрские коды добавлены в страниц:', add_all())
