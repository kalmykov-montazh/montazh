# Редизайн главной (04.12.2026): из sait/index.html собирает черновик sait/redesign.html
# с новой дизайн-системой sait/kg.css и баннером события sait/kg-event.js.
# Живую главную не трогает. Все тексты, ссылки, формы и скрипты берутся из index.html как есть,
# меняются только стили и обёртки блоков. Запуск: python3 tools/redesign_preview.py
import re, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
src = (SITE / 'index.html').read_text(encoding='utf-8')
s = src
miss = []

def sub(pat, rep, flags=re.S, count=1, need=True):
    global s
    n = len(re.findall(pat, s, flags))
    if need and n == 0:
        miss.append(pat[:70])
    s = re.sub(pat, rep, s, count=count, flags=flags)

head, body = s.split('</head>', 1)
# 1. все старые слои стилей в <head> убираем, кроме самого первого (сброс отступов)
styles = list(re.finditer(r'<style[^>]*>.*?</style>', head, re.S))
for m in reversed(styles[1:]):
    head = head[:m.start()] + head[m.end():]
head = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Lobster[^>]*>\n?', '', head)
head = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Unbounded[^>]*>',
              '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
              '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap">\n'
              '<link rel="stylesheet" href="/kg.css?v=2">\n<meta name="robots" content="noindex">', head)
# 2. старые стили внутри <body> тоже убираем — всё в kg.css
body = re.sub(r'<style[^>]*>.*?</style>', '', body, flags=re.S)
s = head + '</head>' + body

# 3. эмодзи-значки (правило Евгения: на сайте эмодзи не ставим)
for a, b in [('📶 eSIM', 'eSIM'), ('<b>📶 ', '<b>'), ('<i>📋 Скопировать</i>', '<i>Скопировать</i>'),
             ('⚖️ Юридическая', 'Юридическая'), ('<h3>🗺 ', '<h3>'), ('🏠 Мои объекты', 'Мои объекты')]:
    s = s.replace(a, b)

# 4. праздничное оформление в постоянном дизайне не показываем
sub(r'<script>\s*\(function\(\)\{\s*/\* праздники v2.*?</script>', '')

# 5. баннер события сразу после профиля
EVENT = '''
  <a class="kg-event" hidden data-until="2026-12-15T23:59" href="https://prospainconsult.com/tax?utm_source=kalmykov-realty&amp;utm_term=webinar_15.12.2026_tax" target="_blank" rel="noopener" aria-label="Бесплатный эфир с адвокатом 15 декабря в 17:00 по Мадриду — зарегистрироваться">
    <span class="kg-ev-ic" aria-hidden="true"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M8 3v4M16 3v4M3 10h18M8 14h3"/></svg></span>
    <span class="kg-ev-tag">SPECIAL EVENT</span>
    <span class="kg-ev-tx"><b>Бесплатный эфир с адвокатом</b><span>Налоги и ВНЖ в Испании в 2027 году</span></span>
    <span class="kg-ev-when"><b>15 декабря · 17:00</b><span>по Мадриду</span></span>
    <span class="kg-btn kg-ev-btn">Зарегистрироваться <i>→</i></span>
  </a>
'''
sub(r'(\n<!-- чек-лист — наш продукт)', EVENT + r'\1')

# 6. карточка вебинара уходит из сетки (теперь это баннер), страхование — широкой карточкой в сетку
sub(r'<a class="sp web1512".*?</a>', '')
m = re.search(r'<div class="tw2">(<a class="sp" href="/strahovka/.*?</a>)</div>', s, re.S)
if m:
    ins = m.group(1).replace('<a class="sp"', '<a class="sp spwide"', 1)
    s = s[:m.start()] + s[m.end():]
    sub(r'(<a class="sp" href="/rastamozhka/\?src=main">.*?</a>)(</div></div>)', lambda x: x.group(1) + ins + x.group(2))
else:
    miss.append('tw2/strahovka')

# 7. шапки секций
sub(r'<h2 class="pzh" id="h-pz">Проверенные специалисты</h2>',
    '<div class="kg-sh"><div><p class="kg-eye">Партнёры</p><h2 class="pzh" id="h-pz">Проверенные специалисты</h2></div></div>')
sub(r'<div class="trip-h"><h2 id="h-trip">(.*?)</h2>',
    r'<div class="trip-h"><div><p class="kg-eye">Путешествия и сервисы по миру</p><h2 id="h-trip">\1</h2></div>')

# 8. видео: шапка + сетка одним блоком
sub(r'<section class="head" aria-labelledby="h-vid"><h2 id="h-vid">(.*?)</section>\s*(<div class="vgrid">.*?</div>)',
    r'<div class="kg-block"><section class="head" aria-labelledby="h-vid"><p class="kg-eye">YouTube</p><h2 id="h-vid">\1</section>\n  \2</div>')

# 9. «Сохранить контакт» — под «Коротко обо мне»
m = re.search(r'\s*<a class="savec".*?</a>', s, re.S)
if m:
    savec = m.group(0).strip(); s = s[:m.start()] + s[m.end():]
    sub(r'(<section class="about reveal".*?</section>)', lambda x: '<div class="kg-block">' + x.group(1) + '\n  ' + savec + '</div>')
else:
    miss.append('savec')

# 10. FAQ: заголовок слева, вопросы справа
sub(r'<section class="head" aria-labelledby="h-faq"><h2 id="h-faq">Частые вопросы</h2></section>\s*(<div class="faq reveal">.*?</div>)',
    r'<div class="kg-faqwrap"><section class="head" aria-labelledby="h-faq"><p class="kg-eye">Вопросы</p><h2 id="h-faq">Частые вопросы</h2></section>\n  \1</div>')

# 11. новости и полезное — рядом
sub(r'(<!--novosti-->.*?<!--/gaidy-->)', r'<div class="kg-reads">\1</div>')

# 12. карта + приложение одним блоком
sub(r'(<div class="mapdown".*?</div></div></div>)(<a class="avapp".*?</a>)', r'<div class="kg-block">\1\2</div>')

# 13. футер
FOOT = '''<footer><div class="kg-foot">
  <div><b class="kg-brand">Kalmykov <i>Group</i></b><p>Валенсия, Испания</p><a class="kg-wa" href="https://wa.me/34624916605" target="_blank" rel="noopener">WhatsApp</a><a href="https://t.me/Kalmykov_broker" target="_blank" rel="noopener">Telegram</a></div>
  <div><b>Специалисты</b><a href="/yuristy/">Юристы</a><a href="/ipoteka/">Ипотека</a><a href="/strahovka/">Страхование</a><a href="/rastamozhka/">Растаможка и авто</a><a href="/montazh/">Монтаж роликов</a></div>
  <div><b>Материалы</b><a href="/novosti/">Новости Испании</a><a href="/polezno/">Полезное о жизни в Испании</a><a href="/gaidy/">Гайды с PDF</a><a href="/poezdki/">Сервисы для поездки</a></div>
  <div><b>Каналы</b><a href="https://t.me/+Ow5lAwMxPdQ1MjVk" target="_blank" rel="noopener">Новости в Telegram</a><a href="https://t.me/+_gxh2mNrs7c3NmRk" target="_blank" rel="noopener">Экономика и цены</a><a href="https://t.me/kalmykov_realty" target="_blank" rel="noopener">Квартиры в Валенсии</a><a href="https://www.youtube.com/@StartSpainLife/videos" target="_blank" rel="noopener">YouTube</a></div>
</div><div class="kg-legal"><span>© 2026 Kalmykov Group</span><span class="legal"><a href="aviso-legal.html">Aviso legal</a> · <a href="privacidad.html">Privacidad</a> · <a href="cookies.html">Cookies</a></span></div></footer>'''
sub(r'<footer>.*?</footer>', FOOT)

# 14. скрипт баннера
sub(r'</body>', '<script src="/kg-event.js?v=1" defer></script>\n</body>')

(SITE / 'redesign.html').write_text(s, encoding='utf-8')
print('OK', len(src), '->', len(s))
if miss:
    print('НЕ НАЙДЕНО:', *miss, sep='\n  '); sys.exit(1)
