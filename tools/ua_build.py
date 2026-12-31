#!/usr/bin/env python3
# Украинская версия главной (sait/ua.html) = копия русской (sait/index.html) + перевод из sait/_i18n/ua.json.
# Решение Евгения 22.11.2026: украинская должна выглядеть как русская. Дизайн меняем только в index.html,
# потом запускаем этот скрипт. Новые русские тексты без перевода остаются по-русски — добавить их в ua.json.
# Запускается сам в конце tools/novosti_build.py и tools/polezno_build.py.
# python3 tools/ua_build.py [--check]  — --check печатает русские строки без перевода
import re, json, sys

from pathlib import Path
SITE = Path(__file__).resolve().parent.parent / 'sait'
CYR = re.compile('[а-яА-ЯёЁ]')

def translate(s, d):
    miss = []
    def tr(x):
        if x in d: return d[x]
        if CYR.search(x): miss.append(x)
        return x
    out, pos = [], 0
    # теги, скрипты, стили, комментарии, текст
    for m in re.finditer(r'<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->|<[^>]+>', s, re.S):
        txt = s[pos:m.start()]
        if txt.strip():
            core = txt.strip(); txt = txt.replace(core, tr(core), 1)
        out.append(txt)
        tag = m.group(0)
        if tag.startswith('<script'):
            def q(mm):
                body = mm.group(2)
                return mm.group(1) + (d.get(body, body)) + mm.group(3) if CYR.search(body) else mm.group(0)
            tag = re.sub(r'(")((?:[^"\\\n]|\\.)*)(")', q, tag)
            tag = re.sub(r"(')((?:[^'\\\n]|\\.)*)(')", q, tag)
            tag = re.sub(r'(`)([^`]*)(`)', q, tag)
        elif tag.startswith('<') and not tag.startswith(('<!--', '<style')):
            # 16.12.2026: value у <option> не переводим — форма юристов принимает русские значения
            attrs = 'placeholder|title|aria-label|alt|content|data-tip' + ('' if tag.startswith('<option') else '|value')
            tag = re.sub(r'(\s(?:' + attrs + r')=")([^"]*)(")',
                         lambda mm: mm.group(1) + tr(mm.group(2)) + mm.group(3), tag)
        out.append(tag); pos = m.end()
    out.append(s[pos:])
    return ''.join(out), miss

def build(check=False):
    try:  # 13.12.2026: раскрывающиеся сервисы и магазины на главной догоняют страницы /poezdki/ и /pokupki/
        import razvorot_main; razvorot_main.run()
    except Exception as e: print('razvorot:', e)
    d = json.loads((SITE / '_i18n' / 'ua.json').read_text(encoding='utf-8'))
    t = SITE / '_i18n' / 'ua-titles.json'   # 26.11.2026: заголовки новостей и статей (пишут novosti_build / polezno_build)
    if t.exists(): d = {**json.loads(t.read_text(encoding='utf-8')), **d}
    s = (SITE / 'index.html').read_text(encoding='utf-8')
    s, miss = translate(s, d)
    try:  # 16.12.2026: ссылки на украинские версии страниц партнёров (tools/ua_pages.py)
        import ua_pages; s = ua_pages.relink(s)
    except Exception as e: print('ua_pages.relink:', e)
    fix = [
        ('<html lang="ru"', '<html lang="uk"'),
        ('<link rel="canonical" href="https://kalmykovgroup.com/">', '<link rel="canonical" href="https://kalmykovgroup.com/ua">'),
        ('hreflang="uk" href="https://kalmykovgroup.com/ua.html"', 'hreflang="uk" href="https://kalmykovgroup.com/ua"'),
        ('href="/manifest.webmanifest"', 'href="/manifest-ua.webmanifest"'), ('href="/prilozhenie/', 'href="/prilozhenie/ua'),   # 30.12.2026: значок на телефон
        ('content="ru_RU"', 'content="uk_UA"'),
        ('content="https://kalmykovgroup.com/og.jpg"', 'content="https://kalmykovgroup.com/og-ua.jpg"'),   # 28.12.2026: картинка ссылки на своём языке
        ('<meta property="og:url" content="https://kalmykovgroup.com/">', '<meta property="og:url" content="https://kalmykovgroup.com/ua">'),
        ('/go/chek"', '/go/chekua"'), ('start=chek_site', 'start=chekua_site'), ('start=oshibki_main', 'start=oshibkiua_main'),  # 13.12.2026 кнопка шпаргалки в бот
        ('chek-list-arenda.pdf', 'chek-list-arenda-ua.pdf'),
        ('href="/yuristy/"', 'href="/yuristy/ua"'),
        ("src:'mainforma',lang:'ru'", "src:'mainforma',lang:'ua'"),   # 16.12.2026: юристы видят «Язык клиента: UA»   # 16.12.2026: украинская страница юристов есть — ведём на неё
        ('href="/yuristy/zayavka/?src=main-katalog"', 'href="/yuristy/zayavka/?src=main-katalog&amp;lang=ua"'),
        ('href="/yuristy/zayavka/?src=razbor"', 'href="/yuristy/zayavka/?src=razbor&amp;lang=ua"'),
        ('href="/gaidy/oshibki-perehod-s-zashchity-na-vnzh?src=glavnaya"', 'href="/gaidy/oshibki-perehod-s-zashchity-na-vnzh-ua?src=glavnaya"'),  # 13.12.2026 шпаргалка ошибок UA
        ('/gaidy/img/oshibki-thumb.jpg', '/gaidy/img/oshibki-thumb-ua.jpg'),
        ('/gaidy/img/oshibki-sheet.jpg', '/gaidy/img/oshibki-sheet-ua.jpg'), ('/gaidy/img/chek-thumb.jpg', '/gaidy/img/chek-thumb-ua.jpg'),
        ('href="/ipoteka/?src=main"', 'href="/ipoteka/ua?src=main"'), ('"/ipoteka/"]', '"/ipoteka/ua"]'),  # 03.12.2026: форма ипотеки на украинском
    ]
    for a, b in fix: s = s.replace(a, b)
    s = re.sub(r'(start=(?:buy-[a-z0-9]+|hotel))_site"', r'\1_siteua"', s)   # 29.12.2026: с украинской страницы бот отвечает и продаёт на украинском
    s = s.replace('href="/go/razbor?src=home"', 'href="/go/razbor?src=home&amp;lang=uk"')
    import yuristy_build; s = yuristy_build.insert(s, 'ua').replace('⚖️ ', '')   # 26.11.2026: блок юристов на украинском (06.12: без эмодзи)
    # переключатель языков: активный — UA
    s = re.sub(r'(<nav class="langsw"[^>]*>)(.*?)(</nav>)', lambda m: m.group(1) + re.sub(r' class="on"', '', m.group(2)).replace('href="ua.html"', 'class="on" href="ua.html"', 1).replace('href="/ua"', 'class="on" href="/ua"', 1) + m.group(3), s, flags=re.S)
    # 24.12.2026: у обложек гайдов есть украинские версии: файл sait/img/d/c-<ключ>-ua.webp лежит рядом — ставим его сам
    s = re.sub(r'/img/d/(c-[a-z0-9]+(?:-t)?)\.webp', lambda m: f'/img/d/{m.group(1)}-ua.webp' if (SITE / 'img/d' / (m.group(1) + '-ua.webp')).exists() else m.group(0), s)
    # 24.12.2026: ссылки от корня сайта, иначе по адресу /ua/ (с чертой на конце) они вели в /ua/… и давали ошибку
    s = re.sub(r'(href|src)="(aviso-legal\.html|cookies\.html|index\.html|kalmykov\.vcf|privacidad\.html|photo\.jpeg|otzyvy/)', r'\1="/\2', s)
    import ssylki_yazyk; s = ssylki_yazyk.pravka(s, 'uk')   # 31.12.2026: украинские метки и ссылки сразу, даже если скрипт запустили отдельно
    (SITE / 'ua.html').write_text(s, encoding='utf-8')
    miss = list(dict.fromkeys(miss))
    if check:
        for x in miss: print('БЕЗ ПЕРЕВОДА:', x[:120])
    return miss

if __name__ == '__main__':
    m = build('--check' in sys.argv)
    print('ua.html готов, строк без перевода:', len(m))
