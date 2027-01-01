#!/usr/bin/env python3
"""Новый вид всех остальных внутренних страниц: новости, статьи, юристы, магазины, поездки, специалисты, гайды, калькуляторы (рисунки GPT, утверждено Евгением 29.12.2026).
Идёт в конце tools/kg_v2.py run_all, после tools/kg_v3.py. Тексты, адреса и мета-теги не трогает: меняет шапку и подвал на такие же, как на главной,
а в новостях и статьях переставляет блоки: фото перед первым абзацем, первый абзац в жёлтой рамке, справа одна услуга по теме и «Читайте также», Telegram и помощь внизу.
Повторный запуск ничего не портит: шапка, подвал и карточка услуги каждый раз пишутся заново, перестановка делается один раз (метка <!--nv1-->).
Стили — sait/novyy.css, после правки поднять CSS_V."""
import os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent; SITE = ROOT.parent / 'sait'
sys.path.insert(0, str(ROOT))
CSS_V = '11'
HOME = {'ru': ('index.html', '/'), 'uk': ('ua.html', '/ua'), 'en': ('en/index.html', '/en/'), 'es': ('es/index.html', '/es/')}
MENU = {'ru': ('Меню', 'Закрыть'), 'uk': ('Меню', 'Закрити'), 'en': ('Menu', 'Close'), 'es': ('Menú', 'Cerrar')}
REL = {'ru': 'Читайте также', 'uk': 'Читайте також', 'en': 'Read next', 'es': 'Lee también'}
BTN = {'z': {'ru': 'Оставить заявку', 'uk': 'Залишити заявку', 'en': 'Send a request', 'es': 'Enviar solicitud'},
       'v': {'ru': 'Выбрать', 'uk': 'Вибрати', 'en': 'Choose', 'es': 'Elegir'}, 's': {'ru': 'Выбрать школу', 'uk': 'Обрати школу', 'en': 'Choose a school', 'es': 'Elegir escuela'},
       'n': {'ru': 'Написать агенту', 'uk': 'Написати агенту', 'en': 'Message the agent', 'es': 'Escribir a la agente'}}
# Какая услуга справа: слова в тексте → фото, кнопка, названия и адреса по языкам. Нет слов по теме — карточки нет (решение коллег 29.12.2026: случайную услугу не показываем)
USL = [
 ('svet', r'отключени\w* света|блэкаут|пауэрбанк|без света|відключенн\w* світла|павербанк|без світла|power (?:cut|outage)|blackout|apag[oó]n|corte de luz', '/img/g/m-svet.webp', 'v',
  {'ru': ('Зарядные станции и радио', '/polezno/chto-derzhat-doma-na-sluchay-otklyucheniya-sveta'), 'uk': ('Зарядні станції та радіо', '/polezno/ua/chto-derzhat-doma-na-sluchay-otklyucheniya-sveta'), 'en': ('Power stations and radios', '/en/guides/power-outage-emergency-kit-spain'), 'es': ('Estaciones de energía y radios', None)}),
 ('shkoly', r'испанск\w+ язык|учит\w* испанск|учить испанск|лагер\w* испанск|школ\w* испанск|табір іспанськ|вчити іспанськ|summer camp|campamento|фраз\w* для жизни|фраз\w* для життя|phrases|frases|испанск\w+ для|курс\w* испанск|школ\w* испанск|языков\w+ школ|\bdele\b|\bccse\b|студенческ|учебн\w+ виз|іспанськ\w+ мов|курс\w* іспанськ|мовн\w+ школ|студентськ|навчальн\w+ віз|spanish (?:course|school|language|class)|student visa|learn spanish|curso\w* de español|escuela\w* de español|visado de estudi', '/img/g/shk-aip.webp', 's',
  {'ru': ('Испанский в Валенсии', '/shkoly/?src=statya'), 'uk': ('Іспанська у Валенсії', '/shkoly/ua?src=statya'), 'en': ('Spanish courses in Valencia', '/en/schools/?src=statya'), 'es': ('Cursos de español en Valencia', '/es/escuelas/?src=statya')}),
 ('diplom', r'диплом|омологац|гомологац', '/img/g/diplom.webp', 'z', {'ru': ('Помощь с омологацией диплома', '/diplom/?src=statya'), 'uk': ('Допомога з омологацією диплома', '/diplom/ua?src=statya')}),
 ('strahovka', r'страхов|страхув|самокат|медицин|\bврач|больниц|поликлиник|аптек|лекарств|лікар|аптек|\bліки|затоп|наводнен|повін|собак|\bкош[ек]|insurance|health ?care|doctor|pharmac|hospital|scooter|seguro(?!s? social)|médic|farmacia|patinete', '/img/g/vrach.webp', 'n',
  {'ru': ('Страховка в Испании', '/strahovka/?src=statya'), 'uk': ('Страхування в Іспанії', '/strahovka/ua?src=statya'), 'en': ('Insurance in Spain', '/en/insurance/?src=statya'), 'es': ('Seguros en España', '/es/seguros/?src=statya')}),
 ('ipoteka', r'ипотек|іпотек|euribor|евribор|еврибор|купить квартир|покупк\w+ (?:жиль|квартир)|цен\w+ на (?:жиль|квартир)|купит\w* житл|купівл\w+ (?:житл|квартир)|ціни на (?:житл|квартир)|mortgage|buy(?:ing)? (?:a )?(?:home|house|flat|property)|hipoteca|compra\w* (?:de )?(?:vivienda|piso|una casa)', '/img/g/ipoteka.webp', 'z',
  {'ru': ('Ипотека в Испании', '/ipoteka/?src=statya'), 'uk': ('Іпотека в Іспанії', '/ipoteka/ua?src=statya'), 'en': ('Mortgage in Spain', '/en/mortgage/?src=statya'), 'es': ('Hipoteca en España', '/es/hipoteca/?src=statya')}),
 ('zhile', r'аренд\w* (?:квартир|жиль|комнат)|арендатор|арендодат|жильц|квартир|хозя[ие]|жиль[ёеяю]|оренд\w* (?:квартир|житл)|орендар|орендодав|\bжитл', '/img/g/snyat.webp', 'z', {'ru': ('Жильё в Валенсии и Гандии', '/zhile/?src=statya'), 'uk': ('Житло у Валенсії та Гандії', '/zhile/ua?src=statya')}),
 ('poezdki', r'железн\w+ дорог|электричк|транспорт\w* бастует|забастовк|куда поехать|рождеств\w* и нов|лодк|салют|залізн\w+ дорог|електричк|страйк|куди поїхати|різдв\w* (?:і|та|й) нов|човн|christmas lights|masclet|packing|maleta|new year.s eve|boat|day trips?|etias|\bees\b|travell?er|visitors|luces de navidad|nochevieja|barco|excursi|escapada|рейс|аэропорт|аеропорт|самол[её]т|літак|поезд(?!к)|потяг|забастовк\w* (?:на )?(?:транспорт|renfe|авиа|автобус)|renfe|ryanair|паром|пором|отел[ьеи]|готел|турист|маршрут|фальяс|esim|путешеств|подорож(?!ан|ав|ч|а[лє])|flight|airport|train|ferry|hotel|car (?:rental|hire)|strike|beach|itinerary|fallas|vuelo|aeropuerto|\btren|huelga|alquiler de coche|playa|ruta', '/img/g/poezdki_den-t.webp', 'v',
  {'ru': ('Отели, билеты и авто', '/poezdki/?src=statya'), 'uk': ('Готелі, квитки та авто', '/poezdki/ua?src=statya'), 'en': ('Hotels, flights and car hire', '/en/travel/?src=statya'), 'es': ('Hoteles, vuelos y coches', '/es/viajes/?src=statya')}),
 ('rastam', r'растамож|розмитн|автомобил|\bмашин|водител|\bitv\b|техосмотр|техогляд|\bдгт\b|\bdgt\b|водій|водіїв|водійськ|\bавто\b|автівк|бензин|радар', '/img/g/avto.webp', 'z', {'ru': ('Машина на испанских номерах', '/rastamozhka/?src=statya'), 'uk': ('Авто на іспанських номерах', '/rastamozhka/ua?src=statya')}),
 ('yurist', r'переезд в испани|переїзд до іспані|moving to spain|mudar\w* a españa|\bвнж\b|\bпмж\b|временн\w+ защит|тимчасов\w+ захист|\bnie\b|\btie\b|arraigo|гражданств|громадянств|прописк|автоном|аутоном|налог|податк|наследств|спадщин|пенси[яию]|пенсі|миграц|міграц|паспорт|иностранц|іноземц|residen|citizen|\btax|autónom|self-employed|ciudadan|impuest|herencia|extranjer|empadron', '/img/g/yurist.webp', 'z',
  {'ru': ('Консультация юриста', '/yuristy/zayavka/?src=statya'), 'uk': ('Консультація юриста', '/yuristy/zayavka/?lang=ua&src=statya'), 'en': ('Talk to a lawyer', '/yuristy/zayavka/?lang=en&src=statya'), 'es': ('Consulta con un abogado', '/yuristy/zayavka/?lang=es&src=statya')}),
 ('perevod', r'\bбанк(?:е|ов|ах|ам|ом|у|ами|ів)?\b|банковск|банківськ|перевод\w* денег|переказ\w* грош', '/img/g/perevod.webp', 'z', {'ru': ('Перевод денег в Испанию', '/perevod-deneg/?src=statya'), 'uk': ('Переказ грошей в Іспанію', '/perevod-deneg/ua?src=statya')}),
 ('magaz', r'скидк\w*(?! на (?:электрич|бензин|свет|дизел))|распродаж|подар(?:ок|к)|что дарят|що дарують|чёрн\w+ пятниц|одежд|техник[аиу]\b|знижк\w*(?! на (?:електрич|бензин|світло|дизел))|розпродаж|подарун|чорн\w+ п.ятниц|одяг|\bsales?\b|discount|gift|black friday|rebajas|descuent|regalo', '/img/g/p-shop.webp', 'v',
  {'ru': ('Магазины со скидками', '/pokupki/?src=statya'), 'uk': ('Магазини зі знижками', '/pokupki/ua?src=statya'), 'en': ('Online shops with discounts', '/en/shopping/?src=statya'), 'es': ('Tiendas online con descuentos', '/es/compras/?src=statya')}),
]
NAZAD = {'ru': 'На главную', 'uk': 'На головну', 'en': 'Home', 'es': 'Inicio'}
_shapka = {}


def shapka(lang):
    """Меню и подвал берём с главной того же языка, чтобы не разъехались."""
    if lang not in _shapka:
        f, home = HOME[lang]; h = (SITE / f).read_text(encoding='utf-8')
        nav = re.search(r'<nav id="nav"[^>]*>(.*?)</nav>', h, re.S)[1].replace('href="#', f'href="{home}#')
        _shapka[lang] = (nav, re.search(r'<footer>(.*?)</footer>', h, re.S)[1])
    return _shapka[lang]


def razdel(rel):
    """Какой пункт меню подсветить (якорь главной)."""
    for r, a in ((r'novosti/|guides/20\d\d-|guias/20\d\d-', 'novosti'), (r'polezno/|gaidy/|guides/|guias/|kalkul|calcul|rayony|^de/|^nl/', 'gaidy'), (r'yurist|lawyers|abogados|zashchita', 'vnzh'), (r'poezdki|travel|viajes', 'poezdki'), (r'shopping|compras|pokupki', 'shops')):
        if re.search(r, rel): return a
    return ''


def usluga(s, rel, lang):
    """Одна услуга по теме статьи. Заголовок весит больше текста."""
    h1 = re.sub(r'<.*?>', '', (re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S) or ['', ''])[1]).lower()
    if re.search(r'погиб|умер|смерт|теракт|загину|помер|\bdied|death|killed|muert|falleci', h1): return ''   # в новости о беде услуги не предлагаем
    if re.search(r'выбор|голосу|лотере|гордо|парламент|конгресс|\bpp\b|\bvox\b|\bpsoe\b|корол[ья] |премьер|министр|прокурор|пучдемон|санчес|депутат|правительств|вибор|корол[ья] |прем.єр|міністр|уряд|пучдемон|election|to vote|elecciones|votar|congreso', h1) and (re.search(r'конгресс|конгрес|парламент|депутат|голос|голосу', h1) or not re.search(r'пенси|пенсі|внж|налог|подат', h1)): return ''   # политика: ничего не рекламируем
    h1 = re.sub(r'(?:аренд|оренд|прокат)\w* (?:авто|машин)\w*', 'отели', h1)
    m = re.search(r'<div class="kga-body">(.*?)<div class="kga-tags"|<article class="art">(.*?)(?:<div class="(?:book|trust)|</article>)', s, re.S)
    t = re.sub(r'<(script|style|nav).*?</\1>|<a class="kga-prod.*?</a>|<div class="usl".*?</div>', ' ', (m[1] or m[2] or '') if m else '', flags=re.S)
    t = re.sub(r'<.*?>', ' ', t).lower()
    best, bn = None, 2
    for u in USL:
        x = u[4].get(lang)
        if not x: continue
        a, b = len(re.findall(u[1], h1)), len(re.findall(u[1], t)); n = 6 * a + min(5, b)
        if not a and b < 5: continue   # слово мелькнуло в тексте пару раз — это ещё не тема
        if n > bn: best, bn = u, n
    if not best: return ''
    name, href = best[4][lang]
    if href and '/' + rel[:-5] == href: href = '/go/zaryad?src=st'   # сама статья о свете — сразу к станциям
    if not href: href = '/go/zaryad?src=st'
    sp = ' target="_blank" rel="sponsored noopener"' if href.startswith('/go/') else ''
    return f'<a class="nv-usl" data-u="{best[0]}" href="{href}"{sp}><img src="{best[2]}" alt="" width="800" height="543"><b>{name}</b><span>{BTN[best[3]][lang]}</span></a>'


def lid(p):
    """Первый абзац: в рамку идут первые 1–2 предложения, остальное остаётся обычным абзацем. Слова не меняются."""
    if len(re.sub(r'<.*?>', '', p)) <= 230: return f'<p class="nv-lead">{p}</p>'
    cut = 0
    for m in re.finditer(r'[.!?](?=\s+[«"A-ZА-ЯЁІЇЄҐ¿¡0-9<])', p):
        a = p[:m.end()]
        if a.count('<') != a.count('>') or len(re.findall(r'<(?!/|br)', a)) != a.count('</'): continue
        if re.search(r'\b(?:ст|г|р|ул|см|art|núm|Sr|Dr|C)\.$', a): continue
        n = len(re.sub(r'<.*?>', '', a))
        if n > 230 and cut: break
        cut = m.end()
        if n >= 110: break
    rest = p[cut:].strip()
    return f'<p class="nv-lead">{p[:cut]}</p>\n<p>{rest}</p>' if cut and rest else f'<p class="nv-lead">{p}</p>'


def foto_iz(url):
    """Фото страницы сайта для «Читайте также»."""
    f = SITE / (url.split('?')[0].split('#')[0].strip('/') + '.html')
    if not f.exists(): f = SITE / url.split('?')[0].split('#')[0].strip('/') / 'index.html'
    if not f.exists(): return ''
    h = f.read_text(encoding='utf-8')
    m = re.search(r'<figure class="(?:foto|kga-hero|nv-foto)[^>]*>\s*<img src="(/[^"]+)"', h) or re.search(r'property="og:image" content="https://kalmykovgroup\.com(/[^"]+)"', h)
    return m[1] if m and not re.match(r'/og[-.]', m[1]) else ''


def ryady(items, lang):
    return (f'<section class="nv-rel" aria-label="{REL[lang]}"><h2>{REL[lang]}</h2>' + ''.join(f'<a href="{u}"><img src="{i}" alt="" loading="lazy" width="200" height="150"><b>{t}</b></a>' for u, i, t in items) + '</section>') if items else ''


_pol = {}


def polezno_ryadom(rel, lang):
    """Для статьи «Полезного» — три статьи того же раздела, а не новости."""
    d = 'polezno/ua' if lang == 'uk' else 'polezno'
    if d not in _pol:
        _pol[d] = []
        for f in sorted((SITE / d).glob('*.html')):
            if f.name in ('index.html', 'ua.html'): continue
            h = f.read_text(encoding='utf-8'); k = re.search(r'<p class="kga-kick">.*?</i>(.*?)</p>', h, re.S); t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
            i = foto_iz(f'/{d}/{f.stem}')
            if t and i: _pol[d].append((re.sub(r'<.*?>', '', k[1]) if k else '', f'/{d}/{f.stem}', i, re.sub(r'<.*?>', '', t[1]).strip()))
    me = '/' + rel[:-5]; a = _pol[d]; k0 = next((x[0] for x in a if x[1] == me), None); n = next((i for i, x in enumerate(a) if x[1] == me), 0)
    a = a[n + 1:] + a[:n]; my = foto_iz(me); out = []
    for ok in (lambda x: x[0] == k0 and x[2] not in vid, lambda x: x[2] not in vid, lambda x: True):
        for x in a:
            vid = {my} | {y[2] for y in out}
            if len(out) < 3 and x not in out and ok(x): out.append(x)
    return [x[1:] for x in out[:3]]


def ryad_ua(s, rel):
    """29.12.2026: часть новостей на украинский не переводится (правило новостей), их в «Читайте також» заменяем на свежие украинские."""
    m = re.search(r'<section class="nv-rel".*?</section>', s, re.S)
    if not m or '/ua/' not in '/' + rel: return s
    rows = re.findall(r'<a href="([^"]+)"><img src="([^"]+)"[^>]*><b>(.*?)</b></a>', m[0], re.S); ok = [r for r in rows if '/ua/' in r[0] or r[0].endswith('/ua')]
    if len(ok) == len(rows): return s
    est = {r[0] for r in ok} | {'/' + rel[:-5]}
    for f in sorted((SITE / 'novosti' / 'ua').glob('20*.html'), reverse=True):
        u = f'/novosti/ua/{f.stem}'
        if len(ok) >= 3: break
        h = f.read_text(encoding='utf-8'); t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S); i = foto_iz(u)
        if u not in est and t and i: ok.append((u, i, re.sub(r'<.*?>', '', t[1]).strip())); est.add(u)
    return s.replace(m[0], ryady(ok[:3], 'uk'), 1)


def hero(fig):
    fig = re.sub(r'<figure class="foto"[^>]*>', '<figure class="nv-foto">', fig)
    fig = re.sub(r'(<img [^>]*?)\s*style="[^"]*"', r'\1', fig).replace(' loading="lazy"', ' fetchpriority="high"')
    return re.sub(r'<figcaption[^>]*>', '<figcaption>', fig)


def statya_ru(s, rel, lang):
    b0 = s.index('<div class="kga-body">') + len('<div class="kga-body">'); b1 = s.index('<div class="kga-tags"', b0); body = s[b0:b1]
    ph = ''
    if '<figure class="kga-hero">' not in s:
        h2 = body.find('<h2'); m = re.search(r'<figure class="foto".*?</figure>', body, re.S)
        if m and (h2 < 0 or m.start() < h2): ph = hero(m[0]); body = body.replace(m[0], '', 1)
    m = re.match(r'((?:\s|<!--.*?-->|<div class="yt[^>]*>(?:(?!<div).)*?</div>)*)<p>(.*?)</p>', body, re.S)
    if m: body = m[1] + lid(m[2]) + body[m.end():]
    if 'kga-todo' not in body: body = re.sub(r'(<h2[^>]*>(?:Что делать|Що робити)</h2>\s*<(ol|ul)>.*?</\2>)', r'<div class="kga-todo">\1</div>', body, count=1, flags=re.S)
    s = s[:b0 - len('<div class="kga-body">')] + ph + '<div class="kga-body">' + body + s[b1:]
    # Telegram — после текста
    m = re.search(r'<div class="kga-tg">.*?</div>', s, re.S)
    if m: s = s.replace(m[0], '', 1).replace('</article>', m[0] + '</article>', 1)
    # правая колонка: услуга по теме и «Читайте также», остальное под статью
    a0 = s.index('<aside class="side">'); a1 = s.index('</aside>', a0); side = s[a0 + len('<aside class="side">'):a1]
    side = re.sub(r'<div class="card svc">.*?</div>\s*', '', side, flags=re.S)
    r = re.search(r'<section class="kga-rel".*?</section>\s*', s, re.S); it = []
    if r:
        it = re.findall(r'<a href="([^"]+)"><img src="([^"]+)"[^>]*><span>.*?</span><b>(.*?)</b></a>', r[0], re.S); s = s.replace(r[0], '', 1); a1 = s.index('</aside>', a0)
    if rel.startswith('polezno/'): it = polezno_ryadom(rel, lang) or it
    end = a1 + len('</aside>'); e2 = s.index('</div>', end) + 6
    return s[:a0] + '<aside class="side nv-side"><!--nvu--><!--/nvu-->' + ryady(it[:3], lang) + '</aside></div>\n<div class="nv-niz">' + side.strip() + '</div>' + s[e2:]


def statya_en(s, rel, lang):
    a0 = s.index('<article class="art">'); a1 = s.index('</article>', a0) + 10; art = s[a0:a1]
    h = re.search(r'</h1>', art).end(); rest = art[h:]
    h2 = rest.find('<h2'); m = re.search(r'<figure class="foto".*?</figure>', rest, re.S); ph = ''
    if m and (h2 < 0 or m.start() < h2): ph = hero(m[0]); rest = rest.replace(m[0], '', 1)
    m = re.match(r'((?:\s|<p (?:data-glavnaya )?style="[^"]*">(?:(?!</p>).)*</p>)*)<p>(.*?)</p>', rest, re.S)
    if m: rest = m[1] + lid(m[2]) + rest[m.end():]
    me = '/' + rel[:-5]; it = []; seen = {me}
    for u, t in re.findall(r'<li><a href="(/[^"]+)"><b>(.*?)</b>', s[a1:], re.S):
        if u in seen: continue
        seen.add(u); f = foto_iz(u)
        if f: it.append((u, f, t))
    # разные фото рядом друг с другом
    out = []; ph_ = {(re.search(r'src="([^"]+)"', ph) or ['', ''])[1]}
    for x in it:
        if x[1] not in ph_: out.append(x); ph_.add(x[1])
    out = (out + [x for x in it if x not in out])[:3]
    return s[:a0] + '<div class="nv-lay">' + art[:h] + ph + rest + '<aside class="nv-side"><!--nvu--><!--/nvu-->' + ryady(out, lang) + '</aside></div>' + s[a1:]


JS = ('<script>(function(){var b=document.getElementById("nvb"),n=document.querySelector(".kg-nav");if(!b)return;function m(o){b.classList.toggle("x",o);b.setAttribute("aria-expanded",o);b.lastChild.textContent=o?b.dataset.c:b.dataset.o}'
      'b.onclick=function(){m(n.classList.toggle("op"))};n.addEventListener("click",function(e){if(e.target.closest("a")){n.classList.remove("op");m(false)}});if(innerWidth<700)document.querySelectorAll(".kga-toc details").forEach(function(d){d.open=false})})()</script>')


def nazad(s, lang):
    """Слева вверху на каждой странице выход на главную (просьба Евгения 29.12.2026), рядом остаётся «Все новости» или «Все статьи»."""
    s = re.sub(r'<!--nvh-->.*?<!--/nvh-->', '', s, flags=re.S)
    home = HOME[lang][1]; i = s.index('</header>') + 9; b = s[i:i + 2000]; new = f'<a class="back nvh" href="{home}">← {NAZAD[lang]}</a>'
    m = re.search(r'<a (?:class="back"|href="[^"]*")[^>]*>←.*?</a>', b, re.S)
    if m:
        a = m[0]; u = re.search(r'href="([^"]*)"', a)[1]
        a2 = re.sub(r'>←.*?</a>', f'>← {NAZAD[lang]}</a>', a, flags=re.S).replace('href="index.html"', 'href="/"') if u in ('/', '/ua', '/en/', '/es/', 'index.html') else '<!--nvh-->' + new + '<!--/nvh-->' + a
        b = b[:m.start()] + a2 + b[m.end():]
    else:
        m = re.search(r'<div class="(?:wrap|w)"[^>]*>', b)
        if m: b = b[:m.end()] + '<!--nvh-->' + new + '<!--/nvh-->' + b[m.end():]
    return s[:i] + b + s[i + 2000:]


def odet(rel):
    fp = SITE / rel; s0 = s = fp.read_text(encoding='utf-8')
    if '<!--kg-v2-->' not in s or '/zayavki.css' in s or '<header class="kg-top">' not in s: return False
    import kg_v2
    l0 = kg_v2.lang_of(rel, s); lang = l0 if l0 in HOME else 'en'
    if rel in ('aviso-legal.html', 'privacidad.html', 'cookies.html'): lang = 'ru'   # испанский текст закона, но приходят сюда из русского и украинского подвала
    nav, foot = shapka(lang); a = razdel(rel); home = HOME[lang][1]
    if a: nav = nav.replace(f'<a href="{home}#{a}"', f'<a class="on" href="{home}#{a}"', 1)
    css = '<!--nvc--><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap"><link rel="stylesheet" href="/novyy.css?v=%s"><!--/nvc-->' % CSS_V
    s = re.sub(r'<!--nvc-->.*?<!--/nvc-->', '', s, flags=re.S).replace('</head>', css + '</head>', 1)
    s = re.sub(r'<body class="kgs(?! nv)', '<body class="kgs nv', s, count=1) if 'class="kgs kga' not in s else re.sub(r'<body class="kgs kga(?! nv)', '<body class="kgs kga nv', s, count=1)
    # шапка
    h = re.search(r'<header class="kg-top">.*?</header>', s, re.S)[0]; ls = re.search(r'<nav class="langsw"[^>]*>.*?</nav>', h, re.S)[0]; o, c = MENU[lang]
    ly = dict((m[1], m[0]) for m in re.finditer(r'<a [^>]*lang="(\w+)"[^>]*>\w+</a>', ls)); alt = dict(re.findall(r'<link rel="alternate" hreflang="(\w+)" href="https://kalmykovgroup\.com([^"]+)"', s[:s.index('</head>')]))
    if set(HOME) - set(ly):   # не хватает языка — ведём на перевод, а если его нет, на главную
        ls = ls[:ls.index('>') + 1] + ''.join(ly.get(x) or f'<a href="{alt.get(x, HOME[x][1])}" lang="{x}">{t}</a>' for x, t in (('ru', 'RU'), ('uk', 'UA'), ('en', 'EN'), ('es', 'ES'))) + '</nav>'
    s = s.replace(h, f'<header class="kg-top"><a class="kg-logo" href="{home}"><u>K<s>G</s></u><span>Kalmykov <i>Group</i></span></a><nav class="kg-nav" aria-label="{o}">{nav}</nav>{ls}<button type="button" id="nvb" aria-expanded="false" data-o="{o}" data-c="{c}"><i></i><span>{o}</span></button></header>', 1)
    s = nazad(s, lang)
    if lang == 'ru' and l0 == 'es': s = s.replace('<a class="on" href="/es/" lang="es">', '<a href="/es/" lang="es">', 1).replace('<a href="/" lang="ru">', '<a class="on" href="/" lang="ru">', 1)
    # новости и статьи: один раз переставить
    if '<!--nv1-->' not in s:
        n = None
        if 'class="kga-body"' in s and '<aside class="side">' in s: n = statya_ru(s, rel, lang)
        elif '<article class="art">' in s and '<h1' in s[s.index('<article class="art">'):] and ('/guides/' in '/' + rel or '/guias/' in '/' + rel or rel[:3] in ('de/', 'nl/')) and not rel.endswith('index.html'): n = statya_en(s, rel, lang)
        if n: s = n.replace('<!--kg-v2-->', '<!--kg-v2--><!--nv1-->', 1)
    s = re.sub(r'<!--nvu-->.*?<!--/nvu-->', lambda m: '<!--nvu-->' + usluga(s, rel, lang) + '<!--/nvu-->', s, count=1, flags=re.S)
    if lang == 'uk': s = ryad_ua(s, rel)
    # подвал
    s = re.sub(r'<!--nvf-->.*?<!--/nvf-->', '', s, flags=re.S)
    f = f'<!--nvf--><footer class="nv-foot">{foot}</footer>{JS}<!--/nvf-->'
    k = [x for x in (s.rfind('<style>\n#naverh'), s.rfind('<button id="naverh"'), s.rfind('<!-- GA4 26.11.2026 --><div id="kgck"'), s.rfind('</body>')) if x > s.index('</header>')]
    i = min(k); s = s[:i] + f + s[i:]
    s = bez_emodzi(s)
    if s == s0: return False
    fp.write_text(s, encoding='utf-8'); return True


# 29.12.2026: эмодзи-значков на сайте нет (правило Евгения 03.12.2026). Снимаем их в начале подписей, флаги в телефонах и текст не трогаем
_EMO = re.compile(r'(>\s*)(?:(?![\U0001F1E6-\U0001F1FF])[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50](?<![✓✔✗✕➜➔❯]))\uFE0F?\s+(?=[^\s<])')
def bez_emodzi(s):
    i = s.index('<body'); k = re.split(r'(<(?:script|style)\b.*?</(?:script|style)>)', s[i:], flags=re.S)
    return s[:i] + ''.join(x if j % 2 else re.sub(r'<i>[\u2600-\u27BF\U0001F300-\U0001FAFF]\uFE0F?</i>', '', _EMO.sub(r'\1', x)) for j, x in enumerate(k))


def ubrat(s):
    """Для сборщиков, которые берут готовую страницу как образец: снять новую обёртку."""
    s = re.sub(r'<!--nvc-->.*?<!--/nvc-->|<!--nvk-->.*?<!--/nvk-->|<!--nvf-->.*?<!--/nvf-->', '', s, flags=re.S)
    return s.replace('<body class="kgs nv', '<body class="kgs', 1).replace('<body class="kgs kga nv', '<body class="kgs kga', 1)


def run_all():
    import kg_v2; n = 0; _shapka.clear(); _pol.clear()
    for rel in kg_v2.all_pages():
        try: n += odet(rel)
        except Exception as e: print('ОШИБКА novyy_vid', rel, repr(e))
    print('novyy_vid: страниц в новом виде обновлено', n)
    return n


if __name__ == '__main__':
    if len(sys.argv) > 1:
        for x in sys.argv[1:]: print(x, odet(x))
    else: run_all()
