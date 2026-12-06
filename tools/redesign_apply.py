# Редизайн главной v4 «Premium Corporate · Dense» (06.12.2026, мастер-задание Евгения).
# Один раз переводит живую sait/index.html на дизайн-систему sait/kg.css:
#  - убирает старые слои inline-стилей (всё оформление теперь в kg.css),
#  - добавляет компактную шапку (логотип, навигация, языки, WhatsApp) и текст Hero на панораме,
#  - расставляет блоки по коммерческому приоритету:
#      1) свои продукты и услуги (гайды, разбор договора, чек-лист),
#      2) приоритетные партнёры (языковые школы, юристы + страхование, остальные специалисты),
#      3) сервисы для поездок (подборка до 10, поиск, весь каталог), видео, обо мне, FAQ, новости,
#  - карточку вебинара превращает в баннер kg-event (сам исчезает после даты по Мадриду).
# Тексты, ссылки, формы, скрипты, маршрутизация заявок не меняются.
# Защита от повторного запуска: если kg.css уже подключён — ничего не делает.
# После запуска: python3 tools/ua_build.py (украинская = копия русской + перевод).
import re, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
f = SITE / 'index.html'
src = f.read_text(encoding='utf-8')
if '/kg.css' in src:
    print('Уже на kg.css — пропускаю'); sys.exit(0)
s = src
miss = []

def sub(pat, rep, flags=re.S, count=1, need=True):
    global s
    n = len(re.findall(pat, s, flags))
    if need and n == 0:
        miss.append(pat[:80])
    s = re.sub(pat, rep, s, count=count, flags=flags)

def cut(pat):
    """вырезать блок и вернуть его"""
    global s
    m = re.search(pat, s, re.S)
    if not m:
        miss.append('cut ' + pat[:70]); return ''
    s = s[:m.start()] + s[m.end():]
    return m.group(0)

head, body = s.split('</head>', 1)
# 1. старые стили в <head> убираем, кроме первого (сброс отступов)
styles = list(re.finditer(r'<style[^>]*>.*?</style>', head, re.S))
for m in reversed(styles[1:]):
    head = head[:m.start()] + head[m.end():]
head = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Lobster[^>]*>\n?', '', head)
head = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Unbounded[^>]*>',
              '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap">\n'
              '<link rel="stylesheet" href="/kg.css?v=4">', head)
if '/kg.css' not in head:
    miss.append('kg.css link')
head = head.replace('<meta name="theme-color" content="#0a0a0d">', '<meta name="theme-color" content="#101F3B">')
# 2. старые стили в <body> — тоже в kg.css
body = re.sub(r'<style[^>]*>.*?</style>', '', body, flags=re.S)
s = head + '</head>' + body

# 3. эмодзи-значки убираем (правило Евгения 03.12.2026)
for a, b in [('📶 eSIM', 'eSIM'), ('<b>📶 ', '<b>'), ('<i>📋 Скопировать</i>', '<i>Скопировать</i>'),
             ('⚖️ Юридическая', 'Юридическая'), ('<h3>🗺 ', '<h3>'), ('🏠 Мои объекты', 'Мои объекты'),
             ('📚 Наши гайды', 'Наши гайды'), ('🎓 Учёба', 'Учёба'), ('<span>🧳</span>', '<span></span>')]:
    s = s.replace(a, b)

# 4. шапка: логотип, навигация, языки, WhatsApp; языки уходят из панорамы в шапку
lang = cut(r'<nav class="langsw".*?</nav>')
WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5A9.4 9.4 0 0 0 3.9 16.6L2.5 21.5l5-1.3A9.4 9.4 0 1 0 12 2.5Zm5.5 13.3c-.2.6-1.3 1.2-1.8 1.3-.5 0-1 .2-3.3-.7a11.6 11.6 0 0 1-4.6-4.1c-.4-.5-1.1-1.5-1.1-2.9a3.1 3.1 0 0 1 1-2.3 1 1 0 0 1 .8-.4h.5c.2 0 .4 0 .6.5l.9 2c0 .2.1.4 0 .6l-.4.6-.4.5c-.1.2-.3.3-.1.6a8.7 8.7 0 0 0 1.6 2 7.9 7.9 0 0 0 2.3 1.4c.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.7-.1l1.9.9c.3.1.5.2.5.3a2.4 2.4 0 0 1-.2 1.4Z"/></svg>'
TOP = ('<header class="kg-top"><a class="kg-logo" href="/"><img src="/favicon.svg" alt="" width="30" height="30"><span>Kalmykov <i>Group</i></span></a>'
       '<nav class="kg-nav" aria-label="Разделы"><a href="#h-ng">Гайды</a><a href="#razbor">Консультации</a><a href="#h-shk">Языковые школы</a>'
       '<a href="#h-pz">Специалисты</a><a href="#h-trip">Поездки</a><a href="/novosti/">Новости</a><a href="/polezno/">Полезное</a></nav>'
       + lang +
       '<a class="kg-topwa" href="https://wa.me/34624916605" target="_blank" rel="noopener">' + WA + '<span>WhatsApp</span></a></header>\n')
sub(r'(<div class="wrap">\n)', lambda m: m.group(1) + TOP)

# 5. Hero: текст на панораме
HERO = ('<div class="kg-hero"><p class="kg-hero-k">Kalmykov Group</p>'
        '<p class="kg-hero-t">Всё для жизни в Испании&nbsp;— в одном месте</p>'
        '<p class="kg-hero-d">Гайды и разбор договоров от нас, языковые школы, проверенные юристы и специалисты, сервисы для поездок</p>'
        '<div class="kg-hero-b"><a class="kg-btn kg-gold" href="#h-ng">Наши гайды</a><a class="kg-btn kg-ghost" href="#h-pz">Проверенные специалисты</a></div></div>')
sub(r'(<img src="cover\.jpg"[^>]*>)(</div>)', lambda m: m.group(1) + HERO + m.group(2))

# 6. вебинар: карточка из сетки → компактный баннер под профилем (kg-event.js убирает его после даты)
web = cut(r'<a class="sp web1512".*?</a>')
href = (re.search(r'href="([^"]+)"', web) or [None, '/go/vebinar'])[1]
EVENT = ('\n  <a class="kg-event" hidden data-until="2026-12-15T23:59" href="' + href + '" target="_blank" rel="noopener" aria-label="Бесплатный эфир с адвокатом 15 декабря в 17:00 по Мадриду — зарегистрироваться">'
         '<span class="kg-ev-ic" aria-hidden="true"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M8 3v4M16 3v4M3 10h18M8 14h3"/></svg></span>'
         '<span class="kg-ev-tag">Бесплатный эфир</span>'
         '<span class="kg-ev-tx"><b>Эфир с адвокатом: налоги и ВНЖ в Испании в 2027 году</b><span>Когда Испания берёт налог с доходов по всему миру. Для тех, кто уже живёт здесь, и кто только едет</span></span>'
         '<span class="kg-ev-when"><b>15 декабря · 17:00</b><span>по Мадриду</span></span>'
         '<span class="kg-btn kg-ev-btn">Зарегистрироваться <i>→</i></span></a>\n')

# 7. уровень 1: гайды → разбор договора + чек-лист
ng = cut(r'<!--nashi-gaidy.*?<!--/nashi-gaidy-->')
ng = ng.replace('<h2 id="h-ng">Наши гайды</h2><p class="ngs">',
                '<div class="kg-sh"><div><p class="kg-eye">Продукты Kalmykov Group</p><h2 id="h-ng">Наши гайды</h2><p class="ngs">', 1)
ng = ng.replace('</p><div class="ngw">', '</p></div></div><div class="ngw">', 1)
if 'kg-eye' not in ng: miss.append('ng header')
toprow = cut(r'<div class="toprow">.*?</aside></div>')
m = re.match(r'(<div class="toprow">)(<section class="checklist.*?</section>)(<aside id="razbor".*?</aside>)(</div>)', toprow, re.S)
if m:
    toprow = m.group(1) + m.group(3) + m.group(2) + m.group(4)   # платный разбор слева, бесплатный чек-лист справа
else:
    miss.append('toprow order')
sub(r'\n<!-- чек-лист — наш продукт, первым блоком -->\n\s*', lambda _m: EVENT + '\n<!-- уровень 1: свои продукты и услуги Kalmykov Group -->\n<div class="kg-block kg-own">' + ng + '\n' + toprow + '</div>\n')

# 8. уровень 2: языковые школы — у каждой своя кнопка и своя страница с формой
sub(r'<h2 id="h-shk">(.*?)</h2><p class="shks">(.*?)</p>',
    r'<div class="kg-sh"><div><p class="kg-eye">Партнёры · обучение</p><h2 id="h-shk">\1</h2><p class="shks">\2</p></div></div>')
for slug, name in [('aip', 'AIP'), ('espanole', 'Españolé'), ('euroace', 'Euroace')]:
    sub(r'(<a class="shkc" href="/shkoly/' + slug + r'/\?src=main">.*?</i>)(</a>)', lambda m, n=name: m.group(1) + '<em>Заявка в ' + n + ' →</em>' + m.group(2))
sub(r'<a class="shkb" href="/shkoly/\?src=main">Подобрать школу →</a>',
    '<a class="shkb" href="/shkoly/?src=main">Подобрать школу →<small>Не знаете, какая подойдёт — сравните три школы на одной странице</small></a>')

# 9. специалисты: юристы (2 колонки) + страхование (3-я) в одном ряду, остальные — гибкой сеткой
sub(r'<h2 class="pzh" id="h-pz">Проверенные специалисты</h2>',
    '<div class="kg-sh"><div><p class="kg-eye">Партнёры</p><h2 class="pzh" id="h-pz">Проверенные специалисты</h2></div></div>')
ins = cut(r'<a class="sp" href="/strahovka/\?src=main">.*?</a>')
s = s.replace('<div class="tw2"></div>', '', 1)
lw = cut(r'<!--lw-->.*?<!--/lw-->')
ip = cut(r'<a class="sp" href="/ipoteka/\?src=main">.*?</a>')
mo = cut(r'<a class="sp" href="/montazh/\?src=main">.*?</a>')
bb = cut(r'<div class="sp spbank">.*?</div>(?=<a class="sp" href="/rastamozhka/)')
ra = cut(r'<a class="sp" href="/rastamozhka/\?src=main">.*?</a>')
sub(r'<div class="tw"><div class="spg"></div></div>',
    lambda _m: '<div class="pzrow">' + lw + ins + '</div><div class="spg">' + ip + ra + bb + mo + '</div>')

# 10. уровень 3: поездки — заголовок по заданию, подборка до 10 карточек выше поиска, число сервисов считается само
sub(r'<div class="trip-h"><h2 id="h-trip">.*?</h2><a class="allsv" href="/poezdki/">Все сервисы<span class="arr">➜</span></a></div>',
    '<div class="trip-h"><div><p class="kg-eye">Путешествия</p><h2 id="h-trip">Полезные сервисы для поездок</h2>'
    '<p class="lead">Билеты, отели, машины, трансферы, eSIM и экскурсии. Цена как на сайте самого сервиса</p></div>'
    '<a class="allsv" href="/poezdki/"><span>Все <span data-svc-count>20</span> сервисов</span><span class="arr">➜</span></a></div>')
hub = cut(r'<div class="hub" id="hub">.*?</section>\n</div></div>')
sub(r'<div class="promo" id="promo">', '<div class="promo" id="promo" data-max="10" data-max-m="6">')
sub(r'(<div class="promo" id="promo" data-max="10" data-max-m="6">.*?</div>)(<a class="trip-all")', lambda m: m.group(1) + hub + m.group(2))
sub(r'<span>Все 20 сервисов для поездки →<small>', '<span><b>Все <span data-svc-count>20</span> сервисов для поездки →</b><small>')

# 11. видео
sub(r'<section class="head" aria-labelledby="h-vid"><h2 id="h-vid">(.*?)</section>\s*(<div class="vgrid">.*?</div>)',
    r'<div class="kg-block"><section class="head" aria-labelledby="h-vid"><p class="kg-eye">YouTube</p><h2 id="h-vid">\1</section>\n  \2</div>')

# 12. «Коротко обо мне» + «Сохранить контакт» слева, FAQ справа
savec = cut(r'\s*<a class="savec".*?</a>').strip()
about = cut(r'<section class="about reveal".*?</section>')
faq = cut(r'<section class="head" aria-labelledby="h-faq"><h2 id="h-faq">Частые вопросы</h2></section>\s*<div class="faq reveal">.*?</div>')
faq = faq.replace('<section class="head" aria-labelledby="h-faq">', '<div class="kg-faqwrap"><section class="head" aria-labelledby="h-faq">', 1) + '</div>'
sub(r'(\n\s*<section class="reviews")', lambda m: '\n  <div class="kg-duo"><div class="kg-block">' + about + '\n  ' + savec + '</div>' + faq + '</div>' + m.group(1))

# 13. новости и полезное — рядом; карта + приложение одним блоком
sub(r'(<!--novosti-->.*?<!--/gaidy-->)', r'<div class="kg-reads">\1</div>')
sub(r'(<div class="mapdown".*?</div></div></div>)(<a class="avapp".*?</a>)', r'<div class="kg-block">\1\2</div>')

# 14. футер
FOOT = '''<footer><div class="kg-foot">
  <div><b class="kg-brand">Kalmykov <i>Group</i></b><p>Валенсия, Испания</p><a class="kg-wa" href="https://wa.me/34624916605" target="_blank" rel="noopener">WhatsApp</a><a href="https://t.me/Kalmykov_broker" target="_blank" rel="noopener">Telegram</a></div>
  <div><b>Наши продукты</b><a href="/#h-ng">Гайды</a><a href="/#razbor">Разбор договора</a><a href="https://t.me/kalmykov_spain_bot?start=chek_site" target="_blank" rel="noopener">Чек-лист бесплатно</a><a href="/gaidy/">Гайды с PDF</a></div>
  <div><b>Партнёры</b><a href="/shkoly/">Языковые школы</a><a href="/yuristy/">Юристы</a><a href="/strahovka/">Страхование</a><a href="/ipoteka/">Ипотека</a><a href="/rastamozhka/">Растаможка и авто</a><a href="/montazh/">Монтаж роликов</a></div>
  <div><b>Материалы</b><a href="/novosti/">Новости Испании</a><a href="/polezno/">Полезное о жизни в Испании</a><a href="/poezdki/">Сервисы для поездки</a><a href="https://t.me/+Ow5lAwMxPdQ1MjVk" target="_blank" rel="noopener">Новости в Telegram</a><a href="https://www.youtube.com/@StartSpainLife/videos" target="_blank" rel="noopener">YouTube</a></div>
</div><div class="kg-legal"><span>© 2026 Kalmykov Group · Валенсия, Испания</span><span class="legal"><a href="aviso-legal.html">Aviso legal</a> · <a href="privacidad.html">Privacidad</a> · <a href="cookies.html">Cookies</a></span></div></footer>'''
sub(r'<footer>.*?</footer>', lambda _m: FOOT)

# 15. скрипт баннера событий, лимита подборки и счётчика сервисов
sub(r'</body>', '<script src="/kg-event.js?v=2" defer></script>\n</body>')

if miss:
    print('НЕ НАЙДЕНО (index.html не изменён):', *miss, sep='\n  '); sys.exit(1)
f.write_text(s, encoding='utf-8')
print('OK', len(src), '->', len(s))
