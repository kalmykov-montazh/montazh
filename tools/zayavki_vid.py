#!/usr/bin/env python3
"""Все страницы с заявками в новом виде: фото и название слева, заявка в жёлтой рамке справа. Рисунок GPT, утверждён Евгением 29.12.2026.
Запускается последним шагом из tools/kg_v2.py run_all, повторный запуск ничего не портит.
Как устроено: сборщики (ua_pages, ipoteka_build, strahovka_intl) по-прежнему пишут страницу старым простым видом, а этот скрипт переодевает её.
ПРАВИТЬ ТЕКСТЫ РУССКОЙ СТРАНИЦЫ — в tools/zayavki_src/<папка>.html, потом python3 tools/intl_build.py. В sait/<папка>/index.html правка пропадёт.
Поля, id и программа формы переносятся как есть, поэтому приём заявок (sait/functions/p/*-zayavka.js) не меняется."""
import re, sys, json, html
from pathlib import Path
ROOT = Path(__file__).resolve().parent; SITE = ROOT.parent / 'sait'; SRC = ROOT / 'zayavki_src'
sys.path.insert(0, str(ROOT))
import shkoly_build as sb
sb.IC.update({
 'ok': '<circle cx="12" cy="12" r="9"/><path d="m7.800 12.300 2.900 2.900 5.600-6"/>', 'bank': '<path d="M3 9.500 12 4l9 5.500zM5 9.500V18M9.700 9.500V18M14.300 9.500V18M19 9.500V18M3 20.500h18"/>',
 'glob': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 2.700 4 5.700 4 9s-1 6.300-4 9c-3-2.700-4-5.700-4-9s1-6.300 4-9z"/>', 'home': '<path d="m3 11.500 9-7.500 9 7.500M5.500 9.500V20h13V9.500M10 20v-5.500h4V20"/>',
 'doc': '<path d="M6 3h8.500L19 7.500V21H6zM14 3v5h5M9 12.500h7M9 16.500h7"/>', 'car': '<path d="M4 17v2.500M20 17v2.500M3.500 17v-4.500l2-5.500c.2-.6.8-1 1.500-1h10c.7 0 1.300.4 1.500 1l2 5.500V17zM3.500 12h17"/><circle cx="7.300" cy="14.600" r=".9"/><circle cx="16.700" cy="14.600" r=".9"/>',
 'pin': '<path d="M12 21.500c4.500-4.700 7-8.200 7-11.500a7 7 0 1 0-14 0c0 3.300 2.500 6.800 7 11.500z"/><circle cx="12" cy="10" r="2.500"/>', 'euro': '<path d="M18 6.500A7 7 0 1 0 18 17.500M3.500 10.500H14M3.500 13.700H13"/>',
 'key': '<circle cx="7.500" cy="15.500" r="4"/><path d="M10.500 12.500 20 3M16 7l3 3M13 10l2 2"/>', 'tool': '<path d="M14.500 6.500a4.500 4.500 0 0 1 6-3.500l-3 3 .5 2 2 .5 3-3a4.500 4.500 0 0 1-6 6L8 20.500a2.500 2.500 0 0 1-3.500-3.500z"/>',
 'shield': '<path d="M12 3 4.500 5.500V11c0 5 3 8.300 7.500 10.500 4.500-2.200 7.500-5.500 7.500-10.500V5.500zM8.500 12l2.500 2.500 4.500-5"/>', 'heart': '<path d="M12 20.500C6 16 3 12.800 3 9a4.700 4.700 0 0 1 9-2 4.700 4.700 0 0 1 9 2c0 3.800-3 7-9 11.500z"/>',
})
# страница: фото, ширина и высота, значки фактов по порядку, две соседние услуги
P = {
 'ipoteka': ('/img/g/ipoteka.webp', 800, 543, ['ok', 'bank', 'users'], ('strahovka', 'yuristy')),
 'strahovka': ('/img/g/vrach.webp', 800, 543, [], ('yuristy', 'ipoteka')),
 'perevod-deneg': ('/img/g/perevod.webp', 800, 543, ['glob', 'home', 'doc'], ('ipoteka', 'yuristy')),
 'rastamozhka': ('/img/g/avto.webp', 800, 543, ['doc', 'car', 'glob'], ('avtotur', 'strahovka')),
 'avtotur': ('/avtotur/avtotur.jpg', 1280, 720, ['pin', 'car', 'users', 'doc'], ('rastamozhka', 'strahovka')),
 'perevodchik': ('/img/g/vrach.webp', 800, 543, ['heart', 'shield', 'bank', 'home', 'book'], ('diplom', 'shkoly')),
 'diplom': ('/img/g/diplom.webp', 1040, 517, ['doc', 'ok', 'pen', 'glob'], ('perevodchik', 'yuristy')),
 'oae': ('/img/g/dubai_den-t.webp', 900, 560, ['home', 'bank', 'euro'], ('ipoteka', 'perevod-deneg')),
 'zhile': ('/img/g/snyat.webp', 800, 543, ['pin', 'pin', 'key', 'euro'], ('ipoteka', 'upravlenie')),
 'upravlenie': ('/img/g/sdacha.webp', 800, 543, ['cal', 'key', 'doc'], ('strahovka', 'kondicionery')),
 'kondicionery': ('/img/g/kondicioner.webp', 1040, 517, ['tool', 'ok', 'cal', 'tool', 'shield'], ('mebel', 'upravlenie')),
 'mebel': ('/img/g/mebel.webp', 1040, 517, ['pen', 'tool', 'ok'], ('kondicionery', 'zhile')),
 'yuristy/zayavka': ('/img/g/yurist.webp', 800, 543, [], ('ipoteka', 'shkoly')),
}
INTL = {'ipoteka': ('en/mortgage', 'es/hipoteca'), 'strahovka': ('en/insurance', 'es/seguros')}
IMYA = {  # короткие названия для «Другие услуги»
 'ipoteka': ('Ипотека', 'Іпотека', 'Mortgage', 'Hipoteca'), 'strahovka': ('Страховка', 'Страхування', 'Insurance', 'Seguros'), 'yuristy': ('Юристы', 'Юристи', 'Lawyers', 'Abogados'), 'shkoly': ('Испанский', 'Іспанська', 'Spanish courses', 'Cursos de español'),
 'perevod-deneg': ('Перевод денег', 'Переказ грошей'), 'avtotur': ('Автотур', 'Автотур'), 'rastamozhka': ('Растаможка', 'Розмитнення'), 'perevodchik': ('Переводчик', 'Перекладач'), 'diplom': ('Диплом', 'Диплом'),
 'upravlenie': ('Управление квартирой', 'Управління квартирою'), 'kondicionery': ('Кондиционеры', 'Кондиціонери'), 'mebel': ('Мебель', 'Меблі'), 'zhile': ('Жильё', 'Житло')}
DR = {'ru': 'Другие услуги', 'ua': 'Інші послуги', 'en': 'Other services', 'es': 'Otros servicios'}
FOTO = {'yuristy': '/img/g/yurist.webp', 'shkoly': '/img/g/shk-aip.webp'}
L4 = ('ru', 'ua', 'en', 'es'); ANCH = {'ipoteka': 'dengi', 'perevod-deneg': 'dengi', 'zhile': 'zhile', 'upravlenie': 'zhile', 'oae': 'dubai', 'yuristy/zayavka': 'vnzh'}


def files(p):
    f = {'ru': f'{p}/index.html', 'ua': f'{p}/ua.html'}
    if p in INTL: f['en'], f['es'] = (x + '/index.html' for x in INTL[p])
    return {k: v for k, v in f.items() if (SITE / v).exists()}


def urls(p):
    if p == 'yuristy/zayavka': return {'ru': '/yuristy/zayavka/', **{l: f'/yuristy/zayavka/?lang={l}' for l in ('ua', 'en', 'es')}}
    u = {'ru': f'/{p}/', 'ua': f'/{p}/ua'}
    if p in INTL: u['en'], u['es'] = (f'/{x}/' for x in INTL[p])
    return u


def usl(k, lang):
    if k == 'yuristy': return {'ru': '/yuristy/zayavka/', 'ua': '/yuristy/zayavka/?lang=ua', 'en': '/yuristy/zayavka/?lang=en', 'es': '/yuristy/zayavka/?lang=es'}[lang]
    if k == 'shkoly': return sb.URL[lang]('')
    return urls(k).get(lang)


def div(s, i):
    """Кусок <div …>…</div> целиком, начиная с позиции i."""
    n = 0
    for m in re.finditer(r'<(/?)div\b[^>]*>', s[i:]):
        n += -1 if m[1] else 1
        if n == 0: return s[i:i + m.end()]
    raise ValueError('div не закрыт')


def telo(s, p, lang):
    ph, w, h, zn, sos = P[p]; x = sb.T[lang]
    i = s.index('<div class="w">'); W = div(s, i); W = W[len('<div class="w">'):-6]
    back = re.search(r'<a class="back".*?</a>', W, re.S)[0].replace('class="back"', 'class="back nz"')
    cards = []; j = 0
    while True:
        m = re.search(r'<div class="card', W[j:])
        if not m: break
        c = div(W, j + m.start()); cards.append(c); j += m.start() + len(c)
    inn = lambda c: c[c.index('>') + 1:-6].strip()
    first = re.sub(r'<img class="foto"[^>]*>', '', inn(cards[0]))
    fi = next((k for k, c in enumerate(cards) if '<form' in c), None)
    pts = re.search(r'<ul class="pts">(.*?)</ul>', first, re.S)
    fk = ''
    if pts:
        li = re.findall(r'<li>(.*?)</li>', pts[1], re.S); first = first.replace(pts[0], '')
        fk = '<ul class="fk">' + ''.join(f'<li>{sb.ico(zn[k] if k < len(zn) else "ok")}<span>{t}</span></li>' for k, t in enumerate(li)) + '</ul>'
    first = re.sub(r'⚖️ ', '', first)
    if fi is not None:
        zf = inn(cards[fi]); mid = [inn(c) for k, c in enumerate(cards) if k not in (0, fi)]
        zf = zf.replace('class="send"', 'class="send go"').replace('class="ph"', 'class="tf"'); bar = x['bar']
        if '<h2' not in zf: zf = f'<h2 data-t="zag">{ZAG[lang]}</h2>' + zf
    else:   # страховка: формы нет, человек пишет агенту в мессенджер
        mb = re.findall(r'<div class="mb">.*?</div>', first, re.S); h1 = re.search(r'<h1>.*?</h1>', first, re.S)[0]; lead = re.search(r'<p class="lead">.*?</p>', first, re.S)[0]
        note = re.findall(r'<p class="muted">.*?</p>', first, re.S); ty = re.search(r'<h2>(.*?)</h2>\s*<ul class="types">(.*?)</ul>', first, re.S)
        zf = f'<h2>{NAP[lang][0]}</h2><p class="tz">{NAP[lang][1]}</p>' + mb[0] + ''.join(n for n in note[:-1])
        mid = [f'<h2>{ty[1]}</h2><ul class="hs tyl">' + ''.join(f'<li>{sb.ico("shield")}<span>{t}</span></li>' for t in re.findall(r'<li>(.*?)</li>', ty[2], re.S)) + '</ul>' + (note[-1] if note else '')]
        first = h1 + lead; bar = NAP[lang][0]
    ob = fk + ''.join(f'<div class="tx">{c}</div>' for c in mid)
    dr = ''
    for k in sos:
        u = usl(k, lang)
        if u: q = P.get(k); f = FOTO.get(k) or q[0]; dr += f'<a href="{u}"><img src="{f}" alt="" width="800" height="543" loading="lazy"><b>{IMYA[k][L4.index(lang)]}</b></a>'
    if dr: dr = f'<section class="dr"><h2 data-t="dr">{DR[lang]}</h2><div>{dr}</div></section>'
    js = ''.join(m for m in re.findall(r'<script>.*?</script>', s[s.index('<body'):], re.S) if "$('frm')" in m)
    wf = '<script src="/waform.js" defer></script>' if '/waform.js' in s else ''
    fkl = ('' if fk else ' bezf') + ('' if mid else ' mf')
    return (f'{back}\n<div class="od{fkl}"><div class="oa"><img src="{ph}" alt="" width="{w}" height="{h}" fetchpriority="high">{first}</div>\n<section class="zf" id="zayavka">{zf}</section>\n<div class="ob">{ob}</div></div>\n{dr}\n<a class="zb" id="zb" href="#zayavka">{bar}</a>\n{js}{wf}\n'
            '<script>(function(){var z=document.getElementById("zb"),f=document.getElementById("zayavka");if("IntersectionObserver" in window)new IntersectionObserver(function(a){z.classList.toggle("on",!a[0].isIntersecting)}).observe(f);var d=document.getElementById("dn");if(d)new MutationObserver(function(){if(d.offsetParent)f.scrollIntoView({block:"start"})}).observe(d,{attributes:true});var q=new URLSearchParams(location.search).get("src");if(q)document.querySelectorAll(".dr a").forEach(function(a){var u=new URL(a.href);u.searchParams.set("src",q);a.href=u.pathname+u.search})})()</script>')


ZAG = {'ru': 'Заявка юристу', 'ua': 'Заявка юристу', 'en': 'Contact a lawyer', 'es': 'Solicitud al abogado'}
DG = {'ua': 'Інша країна', 'en': 'Other country', 'es': 'Otro país'}
NAP = {'ru': ('Написать страховому агенту', 'Анна ответит на ваши вопросы и посчитает стоимость полиса'), 'ua': ('Написати страховому агенту', 'Анна відповість на ваші запитання і порахує вартість поліса'),
       'en': ('Message the insurance agent', 'Ana will answer your questions and work out the price of your policy'), 'es': ('Escribir a la agente de seguros', 'Ana responderá a tus preguntas y calculará el precio de tu póliza')}


def yaz_zayavki():
    """/yuristy/zayavka/ одна на 4 языка (?lang=): шапку, подвал и подписи меняем на язык человека."""
    d = {}
    for l in ('ua', 'en', 'es'):
        f, home = sb.HOME[l]; h = (SITE / f).read_text(encoding='utf-8')
        nav = re.search(r'<nav id="nav"[^>]*>(.*?)</nav>', h, re.S)[1].replace('href="#', f'href="{home}#')
        d[l] = dict(nav=nav, foot=re.search(r'<footer>(.*?)</footer>', h, re.S)[1], home=home, bar=sb.T[l]['bar'], zag=ZAG[l], dr=DR[l], mo=sb.T[l]['mo'],
                    dg=DG[l], us=[[usl(k, l), IMYA[k][L4.index(l)]] for k in P['yuristy/zayavka'][4]])
    return ('<script>(function(){var D=' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + ',l=new URLSearchParams(location.search).get("lang"),d=D[l],$=function(i){return document.getElementById(i)},s=new URLSearchParams(location.search).get("src");'
            'document.querySelectorAll(".langsw a").forEach(function(a){var c=a.textContent.toLowerCase();a.classList.toggle("on",c===(d?l:"ru"));a.href="/yuristy/zayavka/?lang="+c+(s?"&src="+encodeURIComponent(s):"")});if(!d)return;'
            '$("nav").innerHTML=d.nav;document.querySelector("footer").innerHTML=d.foot;document.querySelector(".lg").href=d.home;$("zb").textContent=d.bar;$("mb").lastChild.textContent=d.mo;document.querySelector("[data-t=zag]").textContent=d.zag;document.querySelector("[data-t=dr]").textContent=d.dr;'
            'document.querySelectorAll(".dr a").forEach(function(a,i){a.href=d.us[i][0];a.lastChild.textContent=d.us[i][1]});document.querySelectorAll("#cc option").forEach(function(o){if(/Друг/.test(o.textContent)){if(!o.hasAttribute("value"))o.value=o.textContent;o.textContent=d.dg}})})()</script>')


def odet(p, lang, f):
    fp = SITE / f; s = fp.read_text(encoding='utf-8')
    if '/zayavki.css' in s:
        if lang != 'ru':   # чужие языки каждый раз пишут сборщики; раз не переписали, страница уже новая, только номер стилей
            o = re.sub(r'/zayavki\.css\?v=\w+', f'/zayavki.css?v={sb.CSS_V}', s)
            if o != s: fp.write_text(o, encoding='utf-8')
            return o != s
        s = (SRC / (p.replace('/', '_') + '.html')).read_text(encoding='utf-8')
    elif lang == 'ru':
        import kg_v2; s = kg_v2.strip(s); SRC.mkdir(exist_ok=True); (SRC / (p.replace('/', '_') + '.html')).write_text(s, encoding='utf-8')
    s = s.replace('⚖️ ', '')
    head = s[:s.index('<body')]; g = lambda r: (re.search(r, head, re.S) or [None, ''])[1]
    u = urls(p); u4 = {**{l: sb.HOME[l][1] for l in L4}, **u}
    t = html.unescape(g(r'<title>(.*?)</title>')).strip(); d = html.unescape(g(r'<meta name="description" content="([^"]*)"'))
    o = sb.ramka(lang, u4, t, d, telo(s, p, lang), g(r'<meta property="og:image" content="([^"]*)"') or None)
    o = o.replace(' class="on" href="' + sb.HOME[lang][1] + '#shkoly"', ' href="' + sb.HOME[lang][1] + '#shkoly"', 1)
    if p in ANCH: o = o.replace(f'href="{sb.HOME[lang][1]}#{ANCH[p]}"', f'class="on" href="{sb.HOME[lang][1]}#{ANCH[p]}"', 1)
    # версии страницы: только настоящие переводы
    real = {l: x for l, x in u.items() if l in files(p)}
    o = re.sub(r'(<link rel="alternate" hreflang="[^>]*>)+', (''.join(f'<link rel="alternate" hreflang="{sb.HL[l]}" href="{sb.BASE}{x}">' for l, x in real.items()) + f'<link rel="alternate" hreflang="x-default" href="{sb.BASE}{real.get("en", real["ru"])}">') if len(real) > 1 else '', o, count=1)
    if 'noindex' in head: o = o.replace('<link rel="canonical"', '<meta name="robots" content="noindex,follow">\n<link rel="canonical"', 1)
    if p == 'yuristy/zayavka': o = o.replace('<!-- GA4 26.11.2026 --><div id="kgck"', yaz_zayavki() + '<!-- GA4 26.11.2026 --><div id="kgck"', 1)
    if lang == 'ru': o = o.replace('<body class="vnu">', f'<body class="vnu">\n<!--iz:{p.replace("/", "_")} править в tools/zayavki_src, см. tools/zayavki_vid.py-->', 1)
    if '<script src="/waform.js" defer></script>' in s and '/waform.js' not in o: o = o.replace('</body>', '<script src="/waform.js" defer></script></body>', 1)
    if o != fp.read_text(encoding='utf-8'): fp.write_text(o, encoding='utf-8'); return True
    return False


def run_all():
    n = 0
    for p in P:
        for lang, f in files(p).items(): n += odet(p, lang, f)
    print('страницы заявок в новом виде, обновлено:', n)
    return n


if __name__ == '__main__': run_all()
