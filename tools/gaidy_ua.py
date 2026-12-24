#!/usr/bin/env python3
"""22.12.2026: украинские версии 4 бесплатных гайдов (ловушки, 7 причин, штрафы, где жить) — раньше на украинском сайте они были только по-русски.
Русская страница sait/gaidy/<slug>.html + словарь sait/_i18n/gaidy-ua.json → sait/gaidy/<slug>-ua.html.
Поправили русский текст — перевести новую строку в словаре (скрипт печатает «нет перевода») и запустить ещё раз.
Потом PDF: python3 tools/shpargalki_pdf.py. Запуск: python3 tools/gaidy_ua.py"""
import re, json, html
from pathlib import Path
from urllib.parse import quote
SITE = Path(__file__).resolve().parent.parent / 'sait'
G = SITE / 'gaidy'
B = 'https://kalmykovgroup.com/gaidy/'
D = json.loads((SITE / '_i18n/gaidy-ua.json').read_text(encoding='utf-8'))
HEAD = {
 'lovushki-arendy-v-ispanii': ('lovushki', 'Оренда в Іспанії: 17 пасток і шахрайств — орендарям і власникам (2027)', '«Власник за кордоном, ключі після оплати», договір на 11 місяців, застава, яку не повертають, індексація IRAV. Зі змінами закону на листопад 2026'),
 'pochemu-slozhno-snyat-kvartiru-v-ispanii': ('otkazy', 'Як зняти квартиру в Іспанії: 7 причин відмов і гроші на вході (2027)', 'Дохід у 3 рази більший за оренду, перевірка страхової, застава і гарантія. Які документи зібрати заздалегідь і як підготуватися. Перевірено 24.12.2026'),
 'shtrafy-v-ispanii': ('shtrafy', 'Штрафи в Іспанії 2027: 15 найчастіших для приїжджих — суми і що робити', 'Телефон за кермом 200 €, готівка від 1000 € — 25 %, сміття у Валенсії до 3000 €, маячок V-16, самокат, українські номери. Як заплатити вдвічі менше. Перевірено 24.12.2026'),
 'gde-zhit-v-ispanii-klimat-i-arenda': ('klimat', 'Де жити в Іспанії: клімат і оренда по регіонах — зима, спека, ціни (2027)', 'Квартира 70 м² у Мадриді близько 1645 €, в Альмерії близько 660 €, а зима там тепліша. Де жити, якщо не терпите спеку або холод. Перевірено 24.12.2026'),
}
# Куда ведёт блок внизу гайда: сразу форма нужного специалиста, а не личка Евгения (правило 03.12.2026)
CTA = {'lovushki': ('/zhile/', 'Оставить заявку', 'Оставьте заявку, и агент по недвижимости свяжется с вами'), 'otkazy': ('/zhile/', 'Оставить заявку', 'Оставьте заявку, и агент по недвижимости свяжется с вами'),
       'shtrafy': ('/rastamozhka/', 'Оставить заявку', 'Оставьте заявку, и специалист посчитает растаможку для вашей машины'),
       'klimat': ('/specialisty/', 'Все специалисты', 'Юристы по ВНЖ, жильё, ипотека, растаможка: все проверенные специалисты на одной странице, у каждого своя форма заявки')}
CTA_UA = {'Оставить заявку': 'Залишити заявку', 'Все специалисты': 'Усі фахівці', 'Оставьте заявку, и агент по недвижимости свяжется с вами': 'Залиште заявку, і агент з нерухомості зв’яжеться з вами',
          'Оставьте заявку, и специалист посчитает растаможку для вашей машины': 'Залиште заявку, і фахівець порахує розмитнення для вашої машини',
          'Юристы по ВНЖ, жильё, ипотека, растаможка: все проверенные специалисты на одной странице, у каждого своя форма заявки': 'Юристи з ВНЖ, житло, іпотека, розмитнення: усі перевірені фахівці на одній сторінці, у кожного своя форма заявки'}
OTHER = {'/gaidy/vnzh-posle-vremennoy-zashchity': 'Тимчасовий захист в Іспанії → ВНЖ на 4 роки і ПМЖ', '/gaidy/shtrafy-v-ispanii': 'Штрафи в Іспанії для приїжджих', '/gaidy/lovushki-arendy-v-ispanii': '17 пасток оренди в Іспанії',
         '/gaidy/gde-zhit-v-ispanii-klimat-i-arenda': 'Де жити в Іспанії', '/gaidy/pochemu-slozhno-snyat-kvartiru-v-ispanii': 'Чому в Іспанії так складно зняти квартиру', '/gaidy/oshibki-perehod-s-zashchity-na-vnzh': 'Перехід із захисту на ВНЖ: 5 помилок'}
SPL = re.compile(r'(</?(?:h1|h2|p|div|ul|ol|li|table|tr|td|th|article|iframe)\b[^>]*>|<b class="t">|</b>\n|<a class="go[^>]*>|</a>(?=</div>|<a class="go)|</b>(?=[А-ЯІЇЄ]))')


def cta(s, key):
    path, btn, txt = CTA[key]
    m = re.search(r'<div class="cta2"><b>(.*?)</b>.*?</div></div>', s, re.S)
    return s[:m.start()] + f'<div class="cta2"><b>{m.group(1)}</b>{txt}<div class="btns"><a class="go" href="{path}?src=gaid{key}">{btn}</a></div></div>' + s[m.end():]


def main():
    miss = []
    for slug, (key, title, desc) in HEAD.items():
        p = G / (slug + '.html'); s = cta(p.read_text(encoding='utf-8'), key)
        alt = f'<link rel="alternate" hreflang="ru" href="{B}{slug}"><link rel="alternate" hreflang="uk" href="{B}{slug}-ua"><link rel="alternate" hreflang="x-default" href="{B}{slug}">'
        if 'hreflang="uk"' not in s: s = s.replace('<meta property="og:title"', alt + '<meta property="og:title"', 1)
        p.write_text(s, encoding='utf-8')
        i, j = s.index('<article'), s.index('</article>') + 10
        def tr(x):
            c = x.strip()
            if not c or SPL.fullmatch(x) or not re.search('[А-Яа-я]', c): return x
            if c.startswith('Бот пришлёт файл'):
                return x.replace(c, f'Бот надішле файл одразу і збереже його у вас у чаті. <a href="/go/{key}ua" style="color:#64707b">Завантажити без Telegram</a>')
            t = D.get(c) or CTA_UA.get(c)
            if not t: miss.append((slug, c[:90])); return x
            return x.replace(c, t)
        art = ''.join(tr(x) for x in SPL.split(s[i:j]))
        art = art.replace(f'?start={key}_site', f'?start={key}ua_site').replace('title="Видео"', 'title="Відео"')
        path = CTA[key][0]; art = art.replace(f'href="{path}?src=gaid{key}"', f'href="{path}ua?src=gaid{key}ua"')
        tail = s[j:]
        tail = tail.replace('Другие гайды', 'Інші гайди')
        def more(m):
            h = m.group(1); return f'<a href="{h}-ua">→ {OTHER.get(h, m.group(2))}</a>'
        tail = re.sub(r'<a href="(/gaidy/[a-z0-9-]+?)">→ (.*?)</a>', more, tail)
        tail = tail.replace('aria-label="Наверх"', 'aria-label="Нагору"').replace('</svg>Наверх', '</svg>Нагору')
        h = s[:i]
        h = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', h)
        h = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + desc, h)
        h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, h)
        h = h.replace(f'<link rel="canonical" href="{B}{slug}">', f'<link rel="canonical" href="{B}{slug}-ua">').replace(f'og:url" content="{B}{slug}"', f'og:url" content="{B}{slug}-ua"')
        h = h.replace(f'/img/og/gaid-{key}.jpg', f'/img/og/gaid-{key}-ua.jpg')  # 24.12.2026: своя картинка для ссылки на украинском
        h = h.replace('<html lang="ru"', '<html lang="uk"', 1).replace('<a class="back" href="/">', '<a class="back" href="/ua">')
        # шапка — с готовой украинской страницы, кнопки языков — на эту же статью
        hd = re.search(r'<header class="kg-top">.*?</header>', (G / 'vnzh-posle-vremennoy-zashchity-ua.html').read_text(encoding='utf-8'), re.S).group(0).replace('vnzh-posle-vremennoy-zashchity', slug)
        h = re.sub(r'<header class="kg-top">.*?</header>', lambda m: hd, h, flags=re.S)
        (G / (slug + '-ua.html')).write_text(h + art + tail, encoding='utf-8')
    print('gaidy_ua: страниц', len(HEAD), '· нет перевода:', miss or 'всё переведено')
    # карта сайта
    sm = SITE / 'sitemap.xml'; t = sm.read_text(encoding='utf-8')
    for slug in HEAD:
        u = f'<loc>{B}{slug}-ua</loc>'
        if u not in t: t = t.replace('</urlset>', f'<url>{u}<lastmod>2026-12-22</lastmod></url>\n</urlset>')
    sm.write_text(t, encoding='utf-8')


if __name__ == '__main__':
    main()
    import kg_v2; kg_v2.run_all()
