#!/usr/bin/env python3
# 06.12.2026, редизайн «Premium Corporate»: подключает sait/kg-pages.css ко всем русским и украинским
# внутренним страницам (новости, полезное, гайды, поездки, школы, партнёры, районы).
# Ссылка ставится последней в <head>, поэтому перекрывает старые inline-стили страницы.
# Запускается в конце tools/intl_build.py (как naverh.py), можно вручную: python3 tools/kg_pages.py
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
LINK = '<link rel="stylesheet" href="/kg-pages.css?v=1">'
SKIP_DIRS = {'otel', 'en', 'es', 'nl', 'de', 'tg-test', 'montazh', '_i18n', '_kg', 'functions'}
SKIP_ROOT = {'index.html', 'ua.html', 'redesign.html'}


def add(s):
    if 'kg-pages.css' in s or '/zayavki.css' in s or '</head>' not in s:
        return s
    return s.replace('</head>', LINK + '</head>', 1)


def add_all():
    n = 0
    for f in SITE.rglob('*.html'):
        rel = f.relative_to(SITE)
        if SKIP_DIRS & set(rel.parts[:-1]) or (len(rel.parts) == 1 and f.name in SKIP_ROOT):
            continue
        s = f.read_text(encoding='utf-8', errors='ignore')
        s2 = add(s)
        if s2 != s:
            f.write_text(s2, encoding='utf-8'); n += 1
    return n


if __name__ == '__main__':
    print('kg-pages.css подключён к страницам:', add_all())
