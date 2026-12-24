#!/usr/bin/env python3
"""Нидерландский и немецкий — 6 отдельных страниц под покупку (решение Евгения 24.12.2026 03:18), НЕ полные языковые версии сайта.
Почему: голландцы и немцы уже находили наши английские страницы («boottocht albufera valencia», «gepäckaufbewahrung valencia», «auto huren spanje geen creditcard»).
Кнопки ведут сразу к партнёру на том же языке. Меню, новости и списки не переводим, раздела /nl/ и /de/ нет.
Тексты — sait/nl/_src/*.md и sait/de/_src/*.md: title, description, date, updated, par (одна тема на двух языках), btn (ключ KNOPKI), foto (ключ tools/foto_temy.py).
Связь с EN/ES/RU/UA — таблица SVYAZ, метки hreflang ставит tools/hreflang_fix.py. Мерка 23.01.2027: показы и переходы по /nl/ и /de/."""
import json, re, sys
from pathlib import Path
from urllib.parse import quote
sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_temy
SITE = Path(__file__).resolve().parent.parent / 'sait'
BASE = 'https://kalmykovgroup.com'
SVYAZ = {'bagage': dict(en='luggage-storage-valencia'), 'albufera': dict(en='albufera-boat-trip-and-paella-from-valencia'), 'avto': dict(en='car-rental-spain-without-credit-card')}
UI = {
 'nl': dict(og='nl_NL', btn_l='Partnerlink. Boek je via deze knop, dan krijgen wij een kleine commissie. Jij betaalt niets extra', upd='Bijgewerkt', more='Ook handig in Valencia', en='Meer over Valencia, in het Engels',
            by='Gemaakt door Kalmykov Group in Valencia. De prijzen zijn gecontroleerd in december 2026 en kunnen veranderen', legal='Juridische informatie (Engels)'),
 'de': dict(og='de_DE', btn_l='Partnerlink. Wenn du über diesen Button buchst, bekommen wir eine kleine Provision. Für dich kostet es nichts extra', upd='Aktualisiert', more='Auch praktisch in Valencia', en='Mehr über Valencia, auf Englisch',
            by='Erstellt von Kalmykov Group in Valencia. Die Preise wurden im Dezember 2026 geprüft und können sich ändern', legal='Rechtliche Hinweise (Englisch)')}


def tp(lang, camp, p, url): return f'https://tp.media/r?campaign_id={camp}&marker=809770.{lang}&p={p}&trs=605856&u={quote(url, safe="")}'


def knopki(l):
    gyg = 'https://www.getyourguide.com/' + {'nl': 'nl-nl', 'de': 'de-de'}[l] + '/valencia-l49/-'
    nl = l == 'nl'
    return {
     'bagage': [('Bewaarpunt in Valencia kiezen' if nl else 'Aufbewahrungsstelle in Valencia wählen', 'Radical Storage',
                 tp(l, 209, 5867, 'https://radicalstorage.com/' + ('nl/bagageopslag' if nl else 'de/gepaeckaufbewahrung') + '/valencia'))],
     'boot': [('Boottocht op de Albufera boeken, vanaf € 5' if nl else 'Bootsfahrt auf der Albufera buchen, ab 5 €', 'GetYourGuide', tp(l, 108, 3965, gyg + 't965730/')),
              ('Vaart bij zonsondergang bekijken, vanaf € 7' if nl else 'Fahrt zum Sonnenuntergang ansehen, ab 7 €', 'GetYourGuide', tp(l, 108, 3965, gyg + 't983684/'))],
     'avto': [("Auto's zonder borg op Valencia Airport" if nl else 'Mietwagen ohne Kaution am Flughafen Valencia', 'DiscoverCars', f'https://www.discovercars.com/{l}/spain/valencia/vlc/no-deposit?a_aid=kalmykovgroup'),
              ('Alle luchthavens in Spanje vergelijken' if nl else 'Alle Flughäfen in Spanien vergleichen', 'DiscoverCars', f'https://www.discovercars.com/{l}/spain?a_aid=kalmykovgroup')]}


def load(l):
    r = []
    for p in sorted((SITE / l / '_src').glob('*.md')):
        h, b = p.read_text(encoding='utf-8').split('\n---\n', 1)
        a = {k.strip(): v.strip() for k, v in (x.split(':', 1) for x in h.splitlines() if ':' in x)}
        r.append(dict(a, slug=p.stem, body=b))
    return r


def url(l, a): return f'/{l}/{a["slug"]}'


def druguie(par):
    """Адреса той же темы на NL и DE — для ссылок из английской статьи."""
    return {l: url(l, a) for l in UI for a in load(l) if a.get('par') == par}


def stroka_en(slug):
    par = next((k for k, v in SVYAZ.items() if v['en'] == slug), None)
    d = druguie(par) if par else {}
    if len(d) < 2: return ''
    return f'<p style="font-size:15px">This guide in other languages: <a href="{d["nl"]}" lang="nl" hreflang="nl">Nederlands</a> · <a href="{d["de"]}" lang="de" hreflang="de">Deutsch</a></p>'


def page(l, a, items):
    import intl_build as ib
    from polezno_build import render, esc, faq_ld, after_first_p
    u = UI[l]; f = a['foto']; i = {'nl': 0, 'de': 1}[l]
    podp = {'muzey': ('Het wetenschapsmuseum in Valencia', 'Das Wissenschaftsmuseum in Valencia'), 'more': ('De Middellandse Zee bij Valencia', 'Das Mittelmeer bei Valencia'),
            'doroga': ('Een laan in Valencia op een zonnige dag', 'Eine Allee in Valencia an einem sonnigen Tag')}[f][i]
    img = f'/foto/tema/{f}.jpg'; canon = url(l, a); upd = a.get('updated', a['date'])
    alts = {**druguie(a['par']), 'en': '/en/guides/' + SVYAZ[a['par']]['en']}
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a['title'], "description": a['description'], "inLanguage": l, "image": [BASE + img],
           "datePublished": a['date'], "dateModified": upd, "author": {"@type": "Person", "name": "Ievgen Kalmykov"},
           "publisher": {"@type": "Organization", "name": "Kalmykov Group", "url": BASE}, "mainEntityOfPage": BASE + canon}]
    fq = faq_ld(a['body'])
    if fq: ld.append(fq)
    ib.UI.setdefault(l, dict(html_lang=l, og=u['og']))
    al = ''.join(f'<link rel="alternate" hreflang="{k}" href="{BASE}{v}">' for k, v in alts.items())
    head = ib.page_head(l, a['title'] + ' | Kalmykov Group', a['description'], canon, {}, al + f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n').replace(BASE + '/og.jpg', BASE + img, 1)
    kn = ''.join(f'<a href="{esc(h)}" target="_blank" rel="sponsored noopener" style="display:block;background:#101F3B;color:#fff;border-radius:12px;padding:13px 16px;margin:8px 0 0;font-weight:700;font-size:16px;text-decoration:none">{esc(t)} → <span style="font-weight:500;opacity:.8">{b}</span></a>' for t, b, h in knopki(l)[a['btn']])
    blok = f'<div class="usl" style="background:#FFF8DB;border:1px solid #E8D29A;border-radius:16px;padding:12px 16px 14px;margin:6px 0 20px">{kn}<p style="margin:8px 0 0;font-size:12.5px;color:#667085">{u["btn_l"]}</p></div>'
    fo = f'\n\n![{podp}]({img})\n\n'; p1, _, ost = a['body'].lstrip('\n').partition('\n\n')
    more = ''.join(f'<li><a href="{url(l, x)}"><b>{esc(x["title"])}</b></a></li>' for x in items if x['slug'] != a['slug'])
    return (head + f'<body class="v-c"><div class="wrap" style="max-width:800px;margin-left:auto;margin-right:auto"><section class="art"><p class="date">{u["upd"]}: {upd}</p><h1>{esc(a["title"])}</h1>'
            + after_first_p(render(p1 + fo + ost), blok) + blok + f'<p style="font-size:14px;color:#667085">{u["by"]}</p></section>'
            f'<section class="art"><h2 style="margin-top:0">{u["more"]}</h2><ul class="alist">{more}</ul><p><a href="{alts["en"]}" lang="en">{u["en"]}</a> · <a href="/en/legal">{u["legal"]}</a></p></section></div></body></html>\n')


def main():
    r = []
    for l in UI:
        items = load(l); keep = {a['slug'] for a in items}
        for f in (SITE / l).glob('*.html'):
            if f.stem not in keep: f.unlink()
        for a in items:
            (SITE / l / f'{a["slug"]}.html').write_text(page(l, a, items), encoding='utf-8'); r.append(url(l, a))
    print('nl_de:', len(r)); return r


if __name__ == '__main__': main()
