# -*- coding: utf-8 -*-
"""Главная v3 (решение Евгения 16.12.2026): перестановка блоков главной RU под деньги.

Порядок: шапка -> первый экран «Защита -> ВНЖ» + юристы -> специалисты (юристы, перевод денег,
ипотека, ОАЭ, растаможка, каталог) -> поездки (+ пример цены, ссылка на покупки) -> школы ->
бесплатные PDF -> гайды -> недвижимость компактно -> обо мне + FAQ -> новости -> разбор договора
тихо -> сотрудничество -> подвал.
С главной уходят (страницы остаются): витрина магазинов, видео, скрытый блок «Всё для жизни»,
карта перелётов, баннер прошедшего вебинара.

Запуск: python3 tools/glavnaya_v3.py  (из корня репозитория). Повторный запуск ничего не ломает:
если главная уже v3 (есть <!--v3hero-->), скрипт выходит.
"""
import re, sys, pathlib

P = pathlib.Path(__file__).resolve().parent.parent / 'sait' / 'index.html'
s = P.read_text(encoding='utf-8')
if '<!--v3hero-->' in s:
    print('уже v3'); sys.exit(0)


def cut(start, end, incl_end=True, src=None):
    """Вырезает кусок от start до end (включительно) и возвращает (кусок, остаток)."""
    t = s if src is None else src
    i = t.find(start)
    if i < 0:
        raise SystemExit('нет начала: ' + start[:60])
    j = t.find(end, i + len(start))
    if j < 0:
        raise SystemExit('нет конца: ' + end[:60])
    j = j + len(end) if incl_end else j
    return t[i:j], t[:i] + t[j:]


# 1. старый первый экран (обложка + профиль)
hero_old, s = cut('<div>\n    <div class="cover">', '</nav>\n    </div>\n  </div>')
# 2. баннер прошедшего вебинара
_, s = cut('<a class="kg-event" hidden data-until="2026-12-15', '</a>')
# 3. свои продукты: гайды + разбор + бесплатные PDF
own, s = cut('<!-- уровень 1: свои продукты', '</div><!--/fm--></div></div>')
gaidy, _ = cut('<!--nashi-gaidy', '<!--/nashi-gaidy-->', src=own)
razbor, _ = cut('<aside id="razbor"', '</aside>', src=own)
fm, _ = cut('<!--fm-->', '<!--/fm-->', src=own)
# 4. школы
shkoly, s = cut('<!--shkoly', '<!--/shkoly-->')
# 5. специалисты (юристы + ряд + каталог) — до начала поездок
i = s.find('<section class="pz pzup"')
j = s.find('<!--trip-->')
if i < 0 or j < 0 or j < i:
    raise SystemExit('не нашёл специалистов или поездки')
# начало блока специалистов — ближайший открывающий <div class="kg-block перед секцией
k = s.rfind('<div class="kg-block', 0, i)
if k < 0 or i - k > 300:
    k = i
spec = s[k:j]
s = s[:k] + s[j:]
# 6. поездки
trip, s = cut('<!--trip-->', '<!--/trip-->')
# 7. витрина магазинов -> уходит с главной
_, s = cut('<!--shop-->', '<!--/shop-->')
# 8. скрытый «Всё для жизни» остаётся на месте (скрыт стилем svc-hide, на него завязан скрипт)
# 9. видео
_, s = cut('<div class="kg-block"><section class="head" aria-labelledby="h-vid">', '</div></div>')
# 10. обо мне + FAQ
about, s = cut('<div class="kg-duo"><div class="kg-block"><section class="about', '</details>\n  </div></div></div>')
# 11. сотрудничество
partners, s = cut('<section class="partners"', '</section>')
# 12. новости + полезное
reads, s = cut('<div class="kg-reads">', '<!--/gaidy--></div>')
# 13. карта перелётов
_, s = cut('<!-- 03.12.2026: карта Aviasales пока внизу', '<footer>', incl_end=False)

# --- правки внутри блоков ---
# страховка рядом с юристами -> перевод денег (страховка остаётся в каталоге, спроса пока нет)
strah, spec = cut('<a class="sp hasph" href="/strahovka/?src=main">', '</a>', src=spec)
perevod = ('<a class="sp hasph" href="/perevod-deneg/?src=main"><span class="spph" style="background-image:url('
           'https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&amp;fit=crop&amp;w=240&amp;h=240&amp;q=70)" '
           'aria-hidden="true"></span><span class="spk">Перевод денег в Испанию</span><b class="spf">С ДОКУМЕНТАМИ ДЛЯ БАНКА</b>'
           '<b class="sph">Деньги из Украины на испанский счёт</b><span class="spp">Перевод накоплений и денег от продажи квартиры '
           'или машины. Помощь с документами о происхождении денег, чтобы испанский банк принял перевод</span><span class="spc">'
           '<i>Из Украины в Испанию</i><i>Деньги от продажи жилья</i><i>Документы для банка</i><i>Оплата инвойсов</i></span>'
           '<span class="spb">Оставить заявку →</span></a>')
spec = spec.replace('<!--/lw-->', '<!--/lw-->' + perevod, 1)

# пример цены в поездках — перед подборкой «Жильё на первые недели»
cmp_card = ('<div class="v3cmp"><b>Пример цены. Проверено 13.12.2026</b><span>NH Valencia Center, 15–17 января 2027, '
            '2 ночи, 2 взрослых, без возврата. В поиске Kalmykov Group 206 €, на Booking без входа в аккаунт 226 €, '
            'с Genius 203 €. Цены меняются каждый день, поэтому проверяйте на свои даты</span></div>')
if '<div class="kgst">' in trip:
    trip = trip.replace('<div class="kgst">', cmp_card + '<div class="kgst">', 1)
else:
    trip = trip.replace('<!--/trip-->', cmp_card + '<!--/trip-->', 1)
shop_link = ('<a class="v3shop" href="/pokupki/?src=main"><b>Покупки в Испании дешевле</b>'
             '<span>Техника, Amazon, AliExpress, скидки дня и магазины по разделам</span><em>Смотреть →</em></a>')
trip = trip.replace('<!--/trip-->', shop_link + '<!--/trip-->', 1)

# разбор договора: цены 80 / от 150 и тихий вид
razbor = razbor.replace('<aside id="razbor" class="rz"', '<aside id="razbor" class="rz v3rz"', 1)
razbor = razbor.replace('<b>50&nbsp;€</b>', '<b>80&nbsp;€</b>').replace('<b>100&nbsp;€</b>', '<b>от&nbsp;150&nbsp;€</b>')
about = about.replace('Разбор договора письменно — 50 €', 'Разбор договора письменно — 80 €')
about = about.replace('Сопровождение переписки по договору — 50 €', 'Сопровождение переписки по договору — от 150 €')
about = re.sub(r'(Сопровождени[^<]{0,80}?)(?:от )?100 €', r'\1от 150 €', about)

hero = ('<!--v3hero--><section class="v3hero" aria-labelledby="h-v3"><div class="v3h-tx">'
        '<p class="v3h-k">Временная защита → ВНЖ</p>'
        '<h1 id="h-v3">Переходите с временной защиты на ВНЖ? Первая консультация с юристом бесплатно</h1>'
        '<p class="v3h-d">Юристы разберут вашу ситуацию и подскажут, какой ВНЖ подходит именно вам и какие документы '
        'собрать заранее. Говорят по-русски и по-украински</p>'
        '<div class="v3h-b"><a class="v3h-go" href="/yuristy/zayavka/?src=hero">Получить бесплатную консультацию</a>'
        '<a class="v3h-wa" href="/p/yuristy-wa?src=hero" target="_blank" rel="noopener">или написать в WhatsApp →</a></div>'
        '</div><div class="v3h-me"><img src="photo.jpeg" alt="Евгений Калмыков" width="52" height="52">'
        '<div><b>Евгений Калмыков</b><span>Основатель Kalmykov Group</span></div>'
        '<nav class="v3soc" aria-label="Каналы и соцсети">'
        '<a href="https://t.me/ispaniya_zakony" target="_blank" rel="noopener">Telegram</a>'
        '<a href="https://www.youtube.com/@StartSpainLife" target="_blank" rel="noopener">YouTube</a>'
        '<a href="https://www.instagram.com/kalmykov.rieltor.valencia" target="_blank" rel="noopener">Instagram</a>'
        '<a href="https://www.facebook.com/kalmykov.rieltor.valencia/" target="_blank" rel="noopener">Facebook</a>'
        '<a href="https://www.tiktok.com/@kalmykov_evgeniy" target="_blank" rel="noopener">TikTok</a></nav>'
        '<nav class="soc2 mini" id="soc2" style="display:none" aria-hidden="true"></nav></div></section><!--/v3hero-->')

realty = ('<div class="kg-block"><div class="v3re"><div><b>Снять или купить жильё в Валенсии</b>'
          '<span>Оставьте заявку, и мы передадим её агенту, с которым работаем</span></div>'
          '<button type="button" data-open="dlg-match">Оставить заявку</button></div></div>')

new_body = '\n'.join([
    hero,
    spec,
    trip,
    shkoly,
    '<div class="kg-block v3fm">' + fm + '</div>',
    '<div class="kg-block kg-own">' + gaidy + '</div>',
    realty,
    about,
    reads,
    '<div class="kg-block">' + razbor + '</div>',
    partners,
])

# вставляем новый порядок на место бывшего первого экрана: сразу после шапки
hdr_end = s.find('</header>')
if hdr_end < 0:
    raise SystemExit('нет шапки')
hdr_end += len('</header>')
s = s[:hdr_end] + '\n' + new_body + '\n' + s[hdr_end:]
P.write_text(s, encoding='utf-8')
print('ok, v3 собран')
