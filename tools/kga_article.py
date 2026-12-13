#!/usr/bin/env python3
"""Редакционный вид v2 для страниц новостей (10.12.2026, пробная страница).

Переставляет уже готовую страницу новости в новый каркас: шапка как на главной, рубрика,
заголовок, строка автора, фото 16:9, Telegram-кнопки, текст, метки, блок автора, правая колонка,
«Читайте также». Тексты, ссылки, мета-теги, JSON-LD и скрипты не трогает.

Запуск: python3 tools/kga_article.py sait/novosti/<файл>.html  (настройки темы — в TOPICS)
"""
import re, sys, os, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIT = os.path.join(ROOT, 'sait')

WA_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5A9.4 9.4 0 0 0 3.9 16.6L2.5 21.5l5-1.3A9.4 9.4 0 1 0 12 2.5Zm5.5 13.3c-.2.6-1.3 1.2-1.8 1.3-.5 0-1 .2-3.3-.7a11.6 11.6 0 0 1-4.6-4.1c-.4-.5-1.1-1.5-1.1-2.9a3.1 3.1 0 0 1 1-2.3 1 1 0 0 1 .8-.4h.5c.2 0 .4 0 .6.5l.9 2c0 .2.1.4 0 .6l-.4.6-.4.5c-.1.2-.3.3-.1.6a8.7 8.7 0 0 0 1.6 2 7.9 7.9 0 0 0 2.3 1.4c.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.7-.1l1.9.9c.3.1.5.2.5.3a2.4 2.4 0 0 1-.2 1.4Z"/></svg>')

HEADER = ('<header class="kg-top"><a class="kg-logo" href="/"><img src="/favicon.svg" alt="" width="30" height="30"><span>Kalmykov <i>Group</i></span></a>'
          '<nav class="kg-nav" aria-label="Разделы"><a href="/#h-ng">Гайды</a><a href="/#h-shk">Языковые школы</a><a href="/#h-pz">Специалисты</a>'
          '<a href="/#h-trip">Поездки</a><a class="on" href="/novosti/">Новости</a><a href="/polezno/">Полезное</a></nav>'
          '<nav class="langsw" aria-label="Язык"><a class="on" href="/" lang="ru">RU</a><a href="/ua" lang="uk" hreflang="uk">UA</a>'
          '<a href="/en/" lang="en" hreflang="en">EN</a><a href="/es/" lang="es" hreflang="es">ES</a></nav>'
          '<a class="kg-topwa" href="https://wa.me/34624916605" target="_blank" rel="noopener">' + WA_SVG + '<span>WhatsApp</span></a></header>')

# Тема статьи: рубрика, метки, полезные ссылки справа, «Читайте также»
TOPICS = {
    'arenda': {
        'rubrika': 'Аренда и жильё',
        'tags': ['Аренда', 'Законы Испании', 'Договор аренды', 'Мадрид'],
        'links': [
            ('/polezno/arenda-kvartiry-v-ispanii-polnyy-gayd', 'Аренда квартиры в Испании: полный гайд', 'Цены, документы, договор, залог'),
            ('/gaidy/lovushki-arendy-v-ispanii', 'Ловушки аренды в Испании', 'Бесплатный гайд с PDF'),
            ('/yuristy/?src=statya', 'Проверенные юристы', 'ВНЖ, документы, жильё. Консультация на русском'),
        ],
        'rel': [
            '2026-11-23-s-dekabrya-hozyain-kotoryy-podnimet-arendu-zaplatit-bolshe-n',
            '2026-11-15-indeks-dlya-arendy-na-rekorde-a-podnyat-mozhno-maksimum-na-2',
            '2026-11-20-hozyaeva-airbnb-bolshe-ne-mogut-zastavlyat-gostey-myt-posudu',
        ],
    },
}


def title_of(slug):
    p = os.path.join(SAIT, 'novosti', slug + '.html')
    s = open(p, encoding='utf-8').read()
    t = re.search(r'<h1>(.*?)</h1>', s, re.S).group(1)
    t = re.sub(r'^\d{1,2} [а-яё]+:\s*', '', t)          # «23 ноября: …» → без даты
    return t[:1].upper() + t[1:]


def img_of(slug):
    for d in ('img-wide', 'img'):
        if os.path.exists(os.path.join(SAIT, 'novosti', d, slug + '.jpg')):
            return '/novosti/%s/%s.jpg' % (d, slug)
    return '/og.jpg'


def apply(path, topic):
    T = TOPICS[topic]
    s = open(path, encoding='utf-8').read()
    if 'class="kga"' in s:
        print('уже в новом виде:', path); return
    slug = os.path.basename(path)[:-5]

    # 1. стили: шрифт Manrope + слой kg-article.css последним
    s = s.replace('<link rel="stylesheet" href="/kg-pages.css?v=1">',
                  '<link rel="stylesheet" href="/kg-pages.css?v=1">'
                  '<link rel="preconnect" href="https://fonts.googleapis.com">'
                  '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap">'
                  '<link rel="stylesheet" href="/kg-article.css?v=1">', 1)

    # 2. body + шапка
    s = s.replace('<body><div class="w">', '<body class="kga">' + HEADER + '<div class="w">', 1)

    # 3. статья
    a0 = s.index('<article class="card">'); a1 = s.index('</article>', a0)
    art = s[a0 + len('<article class="card">'):a1]
    img = re.search(r'<img [^>]*>', art).group(0)
    h1 = re.search(r'<h1>.*?</h1>', art, re.S).group(0)
    date = re.search(r'<p class="date">(.*?)</p>', art, re.S).group(1)
    tg = re.findall(r'<a class="btn navy"[^>]*>.*?</a>', art, re.S)
    body_start = art.index('</a>\n<p>') + len('</a>\n') if '</a>\n<p>' in art else art.index('<p>', art.index('</h1>'))
    body = art[body_start:]
    # «Что делать» — в мягкую подложку
    body = re.sub(r'(<h2>Что делать</h2>\s*<ol>.*?</ol>)', r'<div class="kga-todo">\1</div>', body, flags=re.S)

    d_txt, _, rest = date.partition(' · ')
    m = re.match(r'(\d{1,2}) ([а-яё]+) (\d{4})', d_txt)
    mon = ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря']
    iso = '%s-%02d-%02d' % (m.group(3), mon.index(m.group(2)) + 1, int(m.group(1))) if m else ''
    wide = img_of(slug)
    hero = re.sub(r'src="[^"]*"', 'src="%s"' % wide, img)
    hero = re.sub(r'\sstyle="[^"]*"', '', hero).replace('alt=""', 'alt="%s"' % H.escape(re.sub('<.*?>', '', h1), quote=True))
    hero = hero.replace('loading="lazy"', 'fetchpriority="high"')

    new_art = (
        '<p class="kga-kick"><a href="/novosti/">Новости Испании</a><i></i><span>%s</span></p>' % T['rubrika']
        + h1
        + '<p class="date kga-meta"><img src="/photo.jpeg" alt="" width="28" height="28"><b>Евгений Калмыков</b><span class="sep"></span>'
          '<time datetime="%s">%s</time><span class="sep"></span><span>%s</span></p>' % (iso, d_txt, H.escape(rest.replace('Евгений Калмыков, ', '') or 'Валенсия'))
        + '<figure class="kga-hero">' + hero + '</figure>'
        + '<div class="kga-tg">' + ''.join(tg) + '</div>'
        + '<div class="kga-body">' + body + '</div>'
        + '<div class="kga-tags" aria-label="Темы">' + ''.join('<span>%s</span>' % t for t in T['tags']) + '</div>'
        + '<div class="kga-author"><img src="/photo.jpeg" alt="Евгений Калмыков" width="64" height="64" loading="lazy"><div><b>Евгений Калмыков</b>'
          '<p>Живу в Валенсии и каждый день простыми словами разбираю новости Испании. Основатель <a href="/">Kalmykov Group</a>, '
          'где собраны проверенные сервисы для переезда, жизни и путешествий</p></div></div>'
    )
    s = s[:a0] + '<article class="card">' + new_art + s[a1:]

    # 4. правая колонка: после «Нужна помощь» — полезное по теме
    links = ''.join('<a href="%s">%s<small>%s</small></a>' % (u, t, sub) for u, t, sub in T['links'])
    links = re.sub(r'<a href="([^"]*)">([^<]*)<small>([^<]*)</small></a>', r'<a href="\1"><span>\2<small>\3</small></span></a>', links)
    s = s.replace('</aside>', '<div class="card kga-links"><p class="k">По теме статьи</p>' + links + '</div>\n</aside>', 1)

    # 5. «Читайте также» под статьёй
    cards = ''.join('<a href="/novosti/%s"><img src="%s" alt="" loading="lazy"><span>%s</span><b>%s</b></a>'
                    % (r, img_of(r), T['rubrika'], title_of(r)) for r in T['rel'])
    rel = ('<section class="kga-rel" aria-label="Читайте также"><h2>Читайте также<a href="/novosti/">Все новости</a></h2>'
           '<div class="kga-grid">' + cards + '</div></section>\n')
    s = s.replace('</aside></div>\n<p class="note">', '</aside></div>\n' + rel + '<p class="note">', 1)

    # 6. назад
    s = s.replace('<a class="back" href="/novosti/">← Все новости Испании</a>', '<a class="back" href="/novosti/">← Все новости Испании</a>', 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('готово:', path)


if __name__ == '__main__':
    apply(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'arenda')
