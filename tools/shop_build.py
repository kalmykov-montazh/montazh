#!/usr/bin/env python3
"""Блок «Покупки в Испании дешевле» на главной + каталог всех магазинов /pokupki/ (10.12.2026, решение Евгения).

- На главной показываем до 10 карточек (на телефоне 6); подборка меняется раз в неделю сама (kg-event.js, rotate),
  чтобы видеть, какие магазины лучше кликают. Клики считаются по /go/<ключ>?src=home.
- Под блоком кнопка «Все N магазинов» → /pokupki/ (все магазины с фото, по разделам).
- Картинки — живые фото (Unsplash), без эмодзи (правило Евгения 03.12 и 10.12.2026).
- Новый магазин: строка в SHOP (ключ /go/ из sait/functions/go/[key].js), запустить python3 tools/shop_build.py,
  потом python3 tools/ua_build.py. Перед этим ОБЯЗАТЕЛЬНО открыть ссылку в Chrome Евгения (правило 10.12.2026).
"""
import re, html
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
U = 'https://images.unsplash.com/%s?auto=format&fit=crop&w=%d&h=%d&q=70'

# (ключ /go/, раздел, заголовок, подпись, фото Unsplash)
SHOP = [
    ('tehnika', 'Техника', 'Телефоны и гаджеты Xiaomi, OPPO', 'Есть модели, которых нет в Испании · Gshopper', 'photo-1511707171634-5f897ff02aa9'),
    ('amazones', 'Amazon', 'Amazon Испании', 'Всё с доставкой, часто на следующий день', 'photo-1523474253046-8cd2748b5fd2'),
    ('odezhda', 'Одежда', 'Недорогая женская одежда', 'С доставкой по Испании · Newchic', 'photo-1445205170230-053b83016050'),
    ('alinovym', 'AliExpress', 'AliExpress: скидки на первый заказ', 'Для новых покупателей до −70%', 'photo-1607082348824-0a96f2a4b9da'),
    ('amazon', 'Для дома', 'Что купить в съёмную квартиру', 'Наша подборка на Amazon Испании', 'photo-1556228453-efd6c1ff04f6'),
    ('kosmetika', 'Красота', 'Натуральная косметика и наборы', 'Подарки с доставкой · Vixxar', 'photo-1596462502278-27bfdc403348'),
    ('petgood', 'Питомцы', 'Корм и всё для питомца', 'С доставкой по Испании · Petgood', 'photo-1548199973-03cce0bbc87b'),
    ('vpechatleniya', 'Подарки', 'Подарок-впечатление', 'Ужин, СПА, приключения · Repagalia', 'photo-1544161515-4ab6ce6db874'),
    ('vino', 'Подарки', 'Вино к праздникам', 'С доставкой по Испании · 8Wines', 'photo-1510812431401-41d2bd2722f3'),
    ('nordpass', 'Сервисы', 'Все пароли в одном месте', 'Банк, Cl@ve, налоговая · NordPass', 'photo-1614064641938-3bbee52942c7'),
    ('amazonofertas', 'Amazon', 'Скидки дня на Amazon', 'Товары со скидкой, меняются каждый день', 'photo-1607082349566-187342175e2f'),
    ('alisklad', 'AliExpress', 'AliExpress со склада в Испании', 'Быстрая доставка, без таможни', 'photo-1586528116311-ad8dd3c8310d'),
    ('alidom', 'AliExpress', 'AliExpress: дом и кухня', 'Мелочи для квартиры и сада', 'photo-1556911220-bff31c812dba'),
    ('alitech', 'AliExpress', 'AliExpress: электроника', 'Аксессуары к телефону, гаджеты', 'photo-1498049794561-7780e7231661'),
    ('alirasprodazha', 'AliExpress', 'AliExpress: распродажа', 'Скидки до −90% на подборку', 'photo-1607083206869-4c7672e72a8a'),
    ('aliavto', 'AliExpress', 'AliExpress: всё для машины', 'Держатели, видеорегистраторы, чехлы', 'photo-1503376780353-7e6692767b70'),
    ('v16', 'Для машины', 'Маячок V16 для машины', 'Обязателен в Испании с 2026 года · Amazon', 'photo-1494976388531-d1058494cdd8'),
    ('podarok', 'Подарки', 'Подарки вместо цветов', 'Наборы с доставкой · En Vez de Flores', 'photo-1513201099705-a9746e1e201f'),
    ('chay', 'Еда', 'Чай из Китая с доставкой', 'Магазин в Барселоне · Мой Чай', 'photo-1556679343-c7306c1976bc'),
    ('talkual', 'Еда', 'Фрукты и овощи с фермы', 'Коробки с доставкой · Talkual', 'photo-1610832958506-aa56368176cf'),
    ('petplan', 'Питомцы', 'Страховка для собаки или кошки', 'Лечение и обязательная ответственность · Petplan', 'photo-1450778869180-41d0601e046e'),
    ('englisharmy', 'Учёба', 'Английский онлайн', 'Уроки с преподавателем · English Army', 'photo-1503676260728-1c00da094a0b'),
]


PIN = {'amazones', 'alinovym'}   # всегда на виду (Евгений 10.12.2026: Amazon и AliExpress все знают)


def card(k, sec, t, sub, ph, src='home'):
    return ('<a href="/go/%s?src=%s" target="_blank" rel="sponsored noopener" data-k="%s"%s><span class="fire" style="background-image:url(%s)"></span>'
            '<span><b>%s</b><br>%s</span></a>' % (k, src, k, ' data-pin' if k in PIN else '', html.escape(U % (ph, 120, 120)), html.escape(t), html.escape(sub)))


def mag(n):
    m = 'магазин' if n % 10 == 1 and n % 100 != 11 else ('магазина' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'магазинов')
    return '%d %s' % (n, m)


def home_block():
    n = len(SHOP)
    cards = '\n'.join(card(*s) for s in SHOP)
    return ('<!--shop--><section class="trip" aria-labelledby="h-shop" style="margin-top:16px"><div class="trip-h"><div><p class="kg-eye">Покупки</p>'
            '<h2 id="h-shop">Покупки в Испании дешевле</h2><p class="lead">Техника, одежда, подарки и всё для дома. Магазины, которыми удобно пользоваться в Испании</p></div>'
            '<a class="allsv" href="/pokupki/"><span>Все %s</span><span class="arr">➜</span></a></div>'
            '<div class="promo" id="shop" data-max="10" data-max-m="6" data-rotate="week">\n%s\n</div>'
            '<a class="trip-all" href="/pokupki/"><span></span><span><b>Все %s и сервисов →</b><small>Техника, одежда, AliExpress, подарки, питомцы, всё для дома и машины</small></span></a>'
            '<p class="trip-n">Реклама. Партнёрские ссылки — для вас цена как на сайте магазина</p></section><!--/shop-->' % (mag(n), cards, mag(n)))


def catalog_page():
    secs = []
    for s in SHOP:
        if s[1] not in secs: secs.append(s[1])
    nav = ''.join('<a href="#s%d">%s</a>' % (i, html.escape(x)) for i, x in enumerate(secs))
    body = ''
    for i, x in enumerate(secs):
        items = ''.join(
            '<a class="it" href="/go/%s?src=katalog-pokupki" target="_blank" rel="sponsored noopener"><span class="ph" style="background-image:url(%s)"></span><b>%s</b><span>%s</span></a>'
            % (k, html.escape(U % (ph, 480, 270)), html.escape(t), html.escape(sub)) for k, sec, t, sub, ph in SHOP if sec == x)
        body += '<section class="shs" id="s%d"><h2>%s</h2><div class="shg">%s</div></section>' % (i, html.escape(x), items)
    n = len(SHOP)
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Покупки в Испании дешевле — {mag(n)} и сервисов | Kalmykov Group</title>
<meta name="description" content="Магазины, которыми удобно пользоваться в Испании: техника, одежда, AliExpress со склада в Испании, подарки, питомцы, всё для дома и машины. Подборка Kalmykov Group">
<link rel="canonical" href="https://kalmykovgroup.com/pokupki/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#101F3B">
<link rel="stylesheet" href="/kg-pages.css?v=1">
<style>
.w{{max-width:1240px;margin:0 auto}} .hero h1{{margin:0 0 6px}}
.shs{{margin:0 0 22px;scroll-margin-top:70px}} .shs h2{{margin:0 0 12px;font-size:20px}}
.shg{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}}
.shg .it{{display:flex;flex-direction:column;background:#fff;border:1px solid #E3E8EF;border-radius:14px;overflow:hidden;text-decoration:none;color:#5D6B80;box-shadow:0 1px 2px rgba(16,31,59,.04),0 8px 24px rgba(16,31,59,.05);transition:transform .2s,box-shadow .2s}}
.shg .it:hover{{transform:translateY(-2px);box-shadow:0 2px 6px rgba(16,31,59,.06),0 16px 36px rgba(16,31,59,.10)}}
.shg .ph{{display:block;aspect-ratio:16/9;background:#E8ECF2 center/cover no-repeat}}
.shg b{{display:block;padding:12px 14px 2px;color:#101F3B;font-size:16px;line-height:1.35}}
.shg .it>span:last-child{{display:block;padding:0 14px 14px;font-size:14px;line-height:1.45}}
.note{{font-size:12.5px;color:#718096;margin-top:18px}}
</style></head>
<body><div class="w"><a class="back" href="/">← На главную</a>
<div class="hero"><h1>Покупки в Испании дешевле</h1><p>{mag(n)} и сервисов, которыми удобно пользоваться в Испании. Все ссылки проверены, цена как на сайте самого магазина</p></div>
<nav class="kgp-nav">{nav}</nav>
{body}
<p class="note">Реклама. Партнёрские ссылки — для вас цена как на сайте магазина, а мы получаем небольшой процент</p>
</div></body></html>
'''


def main():
    p = SITE / 'index.html'
    s = p.read_text(encoding='utf-8')
    s2 = re.sub(r'<!--shop-->.*?<!--/shop-->', lambda m: home_block(), s, count=1, flags=re.S)
    if s2 == s and '<!--shop-->' not in s: raise SystemExit('нет метки <!--shop--> на главной')
    p.write_text(s2, encoding='utf-8')
    d = SITE / 'pokupki'; d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(catalog_page(), encoding='utf-8')
    sm = SITE / 'sitemap.xml'; t = sm.read_text(encoding='utf-8')
    if '/pokupki/' not in t:
        t = t.replace('</urlset>', '<url><loc>https://kalmykovgroup.com/pokupki/</loc></url>\n</urlset>'); sm.write_text(t, encoding='utf-8')
    # украинские подписи с числом магазинов — сами под текущее число (для tools/ua_build.py)
    import json
    n = len(SHOP); uj = SITE / '_i18n' / 'ua.json'; d = json.loads(uj.read_text(encoding='utf-8'))
    um = 'магазин' if n % 10 == 1 and n % 100 != 11 else ('магазини' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'магазинів')
    d['Все ' + mag(n)] = 'Усі %d %s' % (n, um)
    d['Все %s и сервисов →' % mag(n)] = 'Усі %d %s та сервіси →' % (n, um)
    uj.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    print('покупки: %d магазинов, главная и /pokupki/ обновлены' % len(SHOP))


if __name__ == '__main__':
    main()
    try:  # единый вид страниц (шапка, стиль) — tools/kg_v2.py
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)
