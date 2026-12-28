#!/usr/bin/env python3
# Каталог специалистов и партнёров (06.12.2026, дополнение дизайнера к редизайну).
# Источник — sait/_kg/specialisty.json. Скрипт:
#   1) собирает страницу sait/specialisty/index.html — все карточки, поиск, фильтр по направлениям,
#      разделы по категориям (раздел появляется, только когда в нём есть карточки);
#   2) пересобирает на главной строку «Все N специалистов» между <!--spec--> и <!--/spec--> и число на плитке (<!--nspec-->);
#   3) добавляет /specialisty/ в sitemap.xml и пересобирает украинскую главную.
# Запуск: python3 tools/specialisty_build.py
import json, re, html, datetime
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
DATA = json.loads((SITE / '_kg' / 'specialisty.json').read_text(encoding='utf-8'))
esc = lambda x: html.escape(x, quote=False)
attr = lambda x: html.escape(x, quote=True)


def card_cat(c, kat):
    chips = ''.join(f'<i>{esc(x)}</i>' for x in c.get('chips', [])[:4])
    search = ' '.join([c['title'], c['kicker'], c['text'], kat] + c.get('chips', [])).lower()
    logo = f'<img class="kc-logo" src="{attr(c["logo"])}" alt="" loading="lazy">' if c.get('logo') else ''
    if c.get('foto') and not logo:
        logo = f'<span class="kc-ph" style="background-image:url({attr(c["foto"])})" aria-hidden="true"></span>'
    if c.get('code'):
        act = (f'<span class="kc-code"><small>{esc(c["code_label"])}</small><b>{esc(c["code"])}</b></span>'
               f'<button type="button" class="kc-btn" data-copy="{attr(c["code"])}">{esc(c["button"])}</button><span class="kc-note">{esc(c["note"])}</span>')
        tag, end = '<div class="kc"', '</div>'
    else:
        act = f'<span class="kc-btn">{esc(c["button"])}</span>'
        tag, end = f'<a class="kc" href="{attr(c["href"].replace("src=main", "src=katalog"))}"', '</a>'
    return (f'{tag} data-k="{c["kategoriya"]}" data-s="{attr(search)}">{logo}<span class="kc-k">{esc(c["kicker"])}</span>'
            f'<b class="kc-t">{esc(c["title"])}</b><span class="kc-f">{esc(c["flag"])}</span><span class="kc-p">{esc(c["text"])}</span>'
            + (f'<span class="kc-c">{chips}</span>' if chips else '') + act + end)


CSS = '''
.kat-h{margin:4px 0 16px}.kat-h p{margin:6px 0 0;color:var(--text-2);max-width:80ch}
.kat-bar{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 18px;padding:10px 0;background:var(--bg)}
.kat-bar input{flex:1 1 260px;max-width:420px;height:44px;padding:0 14px;border-radius:11px;border:1px solid var(--btn-border);background:#fff;font:600 15px var(--font);color:var(--text)}
.kat-bar button{height:38px;padding:0 13px;border-radius:10px;border:1px solid var(--border);background:#fff;color:var(--navy);font:600 13.5px var(--font);cursor:pointer}
.kat-bar button.on{background:var(--navy);border-color:var(--navy);color:#fff}
.kat-sec{margin:0 0 22px}.kat-sec h2{margin:0 0 10px;font-size:20px;color:var(--navy)}
.kat-g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.kc{display:flex;flex-direction:column;gap:7px;padding:18px;border-radius:16px;background:#fff;border:1px solid var(--border);box-shadow:var(--sh-1);color:var(--text);text-decoration:none;transition:transform .2s,box-shadow .2s,border-color .2s}
a.kc:hover{transform:translateY(-2px);box-shadow:var(--sh-2);border-color:#D5DCE6}
.kc-logo{width:56px;height:56px;border-radius:12px;object-fit:cover}
.kc{position:relative}.kc-ph{position:absolute;top:14px;right:14px;width:64px;height:64px;border-radius:12px;background:#E9EEF5 center/cover;border:2px solid #fff;box-shadow:0 4px 12px rgba(16,31,59,.16)}
.kc:has(.kc-ph) .kc-k,.kc:has(.kc-ph) .kc-t,.kc:has(.kc-ph) .kc-f{margin-right:74px}
.kc-k{align-self:flex-start;padding:4px 9px;border-radius:7px;background:var(--gold-soft);color:var(--gold-ink);font:800 10.5px/1.1 var(--font);letter-spacing:.1em;text-transform:uppercase}
.kc-t{font-size:18px;line-height:1.25;color:var(--navy)}
.kc-f{font-size:14px;font-weight:700;color:var(--gold-ink);padding-left:10px;border-left:3px solid var(--gold);text-transform:lowercase}
.kc-f::first-letter{text-transform:uppercase}
.kc-p{font-size:13.5px;line-height:1.5;color:var(--text-2)}
.kc-c{display:flex;flex-wrap:wrap;gap:5px}.kc-c i{font-style:normal;padding:5px 9px;border-radius:7px;background:var(--bg);border:1px solid var(--border);font-size:12px;font-weight:600}
.kc-code{display:flex;justify-content:space-between;gap:10px;padding:10px 12px;border-radius:10px;border:1px dashed var(--gold);background:#FFFCF4;font-size:12px}
.kc-code b{font:800 14.5px ui-monospace,Menlo,monospace;color:var(--navy);letter-spacing:.06em}
.kc-note{font-size:11.5px;color:var(--muted);text-align:center}
.kc-btn{margin-top:auto;display:flex;align-items:center;justify-content:center;height:44px;border:0;border-radius:11px;background:var(--navy);color:#fff;font:700 14.5px var(--font);cursor:pointer}
a.kc:hover .kc-btn{background:var(--navy-2)}
.kat-empty{display:none;padding:30px;text-align:center;color:var(--muted)}
.kat-cta{margin-top:10px;padding:20px 22px;border-radius:16px;background:linear-gradient(160deg,var(--navy),var(--navy-d));color:#E9EEF7}
.kat-cta b{color:var(--gold)}.kat-cta a{color:#fff;font-weight:700}
@media (max-width:999px){.kat-g{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:699px){.kat-g{grid-template-columns:1fr}.kat-bar{margin:0 -14px 14px;padding:10px 14px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.kat-bar input{flex:0 0 220px}.kat-bar button{flex:none}}
'''

JS = '''<script>(function(){var q=document.getElementById("kq"),bs=document.querySelectorAll(".kat-bar button"),cur="all";
function run(){var t=(q.value||"").trim().toLowerCase(),n=0;document.querySelectorAll(".kc").forEach(function(c){var ok=(cur==="all"||c.dataset.k===cur)&&(!t||(c.dataset.s+" "+c.textContent.toLowerCase()).indexOf(t)>-1);c.hidden=!ok;if(ok)n++});
document.querySelectorAll(".kat-sec").forEach(function(s){s.hidden=!s.querySelector(".kc:not([hidden])")});document.getElementById("kempty").style.display=n?"none":"block"}
q.addEventListener("input",run);bs.forEach(function(b){b.addEventListener("click",function(){bs.forEach(function(x){x.classList.remove("on")});b.classList.add("on");cur=b.dataset.k;run()})});
document.querySelectorAll("[data-copy]").forEach(function(b){b.addEventListener("click",function(){try{navigator.clipboard.writeText(b.dataset.copy);var t=b.textContent;b.textContent="Скопировано";setTimeout(function(){b.textContent=t},1800)}catch(e){}})});
var m=location.hash.match(/^#k-(\\w+)/);if(m){var b=document.querySelector('.kat-bar button[data-k="'+m[1]+'"]');if(b)b.click()}})();</script>'''


KOROTKO = {'dengi': 'Деньги', 'drugoe': 'Другое'}   # на главной кнопки короче, чем в каталоге
PORYADOK = ['yuristy', 'obuchenie', 'dengi', 'avto', 'nedvizhimost', 'dom', 'strahovanie', 'drugoe']


def skolko(n): return 'специалист' if n % 10 == 1 and n % 100 != 11 else 'специалиста' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'специалистов'


def katm():
    """29.12.2026: каталог на новой главной — строка «Все 19 специалистов» с направлениями; нажал направление,
    карточки раскрылись тут же, повторное нажатие сворачивает. Оформление — sait/glavnaya.css, скрипт — в index.html"""
    kats = sorted((k for k in DATA['kategorii'] if any(c['kategoriya'] == k['id'] for c in DATA['karty'])),
                  key=lambda k: PORYADOK.index(k['id']) if k['id'] in PORYADOK else 99)
    n = len(DATA['karty'])
    btns = ''.join(f'<button type="button" data-kat="{k["id"]}"><span>{esc(KOROTKO.get(k["id"], k["name"]))}</span> <i>{sum(1 for c in DATA["karty"] if c["kategoriya"] == k["id"])}</i></button>' for k in kats)
    cards = ''
    for k in kats:
        for c in (x for x in DATA['karty'] if x['kategoriya'] == k['id']):
            im = (f'<img class="lg0" src="{attr(c["logo"])}" alt="" loading="lazy">' if c.get('logo') else
                  f'<img src="{attr(c["foto"])}" alt="" loading="lazy">' if c.get('foto') else '')
            tx = f'<i>{esc(c["flag"])}</i><b>{esc(c["title"])}</b><small>{esc(c["text"])}</small>'
            if c.get('code'):
                cards += f'<div class="c" data-kat="{k["id"]}">{im}<span class="cx">{tx}<button type="button" class="kcode" data-copy="{attr(c["code"])}">{esc(c["button"])}</button></span></div>'
            else:
                href = c['href'].replace('src=main', 'src=main-katalog').replace('src=katalog', 'src=main-katalog')
                cards += f'<a class="c" data-kat="{k["id"]}" href="{attr(href)}">{im}<span class="cx">{tx}<em>{esc(c["button"])}</em></span></a>'
    return (f'<div class="all" id="vse"><b id="h-help"><span>Все</span> {n} <span>{skolko(n)}</span></b><div>{btns}</div></div>'
            f'<div class="kgm-g" id="kgm" hidden>{cards}</div>')


def page():
    kats = [k for k in DATA['kategorii'] if any(c['kategoriya'] == k['id'] for c in DATA['karty'])]
    name = {k['id']: k['name'] for k in DATA['kategorii']}
    # пока карточек мало — одна общая сетка без подзаголовков (фильтр всё равно работает);
    # с 12 карточек — разделы по направлениям, отдельный раздел только при 3+ карточках, остальное в «Другие»
    if len(DATA['karty']) < 12:
        secs = ('<section class="kat-sec"><div class="kat-g">'
                + ''.join(card_cat(c, name[k['id']]) for k in kats for c in DATA['karty'] if c['kategoriya'] == k['id'])
                + '</div></section>')
    else:
        big = [k for k in kats if sum(c['kategoriya'] == k['id'] for c in DATA['karty']) >= 3]
        rest = [c for c in DATA['karty'] if c['kategoriya'] not in {k['id'] for k in big}]
        secs = ''.join(
            f'<section class="kat-sec" id="k-{k["id"]}"><h2>{esc(k["name"])}</h2><div class="kat-g">'
            + ''.join(card_cat(c, k['name']) for c in DATA['karty'] if c['kategoriya'] == k['id']) + '</div></section>'
            for k in big)
        if rest:
            secs += ('<section class="kat-sec"><h2>Другие специалисты</h2><div class="kat-g">'
                     + ''.join(card_cat(c, name[c['kategoriya']]) for c in rest) + '</div></section>')
    btns = '<button type="button" class="on" data-k="all">Все</button>' + ''.join(
        f'<button type="button" data-k="{k["id"]}">{esc(k["name"])}</button>' for k in kats)
    n = len(DATA['karty'])
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Проверенные специалисты в Испании — каталог Kalmykov Group</title>
<meta name="description" content="Проверенные специалисты и партнёры Kalmykov Group в Испании: юристы, языковые школы Валенсии, ипотека, страхование, растаможка авто и другие услуги">
<link rel="canonical" href="https://kalmykovgroup.com/specialisty/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#101F3B">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap">
<style>*{{box-sizing:border-box}}body{{margin:0}}{CSS}</style>
<script src="/pwa.js?v=5" defer></script>
<link rel="stylesheet" href="/kg-pages.css?v=1"></head>
<body class="kgp-trip"><div class="w"><a class="back" href="/">← На главную</a>
<div class="kat-h"><h1>Проверенные специалисты</h1><p>Люди и компании, с которыми мы работаем напрямую. Выберите направление или найдите по слову. У каждого партнёра своя форма заявки, обращение уходит прямо к нему</p></div>
<div class="kat-bar"><input id="kq" type="search" placeholder="Поиск: ВНЖ, ипотека, школа, авто…" aria-label="Поиск по специалистам">{btns}</div>
{secs}
<p class="kat-empty" id="kempty">Ничего не нашлось. Напишите в WhatsApp, подскажем нужного специалиста</p>
<div class="kat-cta"><b>Не нашли нужного специалиста?</b> Напишите в <a href="https://wa.me/34624916605" target="_blank" rel="noopener">WhatsApp</a>, подскажем, к кому обратиться. Специалистов в каталоге: <span>{n}</span></div>
</div>{JS}</body></html>
'''


def main():
    (SITE / 'specialisty').mkdir(exist_ok=True)
    (SITE / 'specialisty' / 'index.html').write_text(page(), encoding='utf-8')
    # ряд избранных на главной
    p = SITE / 'index.html'; s = p.read_text(encoding='utf-8')
    if '<!--spec-->' not in s: raise SystemExit('на главной нет метки <!--spec-->')
    s = re.sub(r'<!--spec-->.*?<!--/spec-->', lambda m: f'<!--spec-->{katm()}<!--/spec-->', s, count=1, flags=re.S)
    s = re.sub(r'<!--nspec-->.*?<!--/nspec-->', f'<!--nspec-->{len(DATA["karty"])}<!--/nspec-->', s)
    p.write_text(s, encoding='utf-8')
    # карта сайта
    sm = SITE / 'sitemap.xml'; t = sm.read_text(encoding='utf-8')
    if '/specialisty/' not in t:
        t = t.replace('</urlset>', f'  <url><loc>https://kalmykovgroup.com/specialisty/</loc><lastmod>{datetime.date.today()}</lastmod></url>\n</urlset>')
        sm.write_text(t, encoding='utf-8')
    import ua_build; ua_build.build()
    print('специалистов в каталоге:', len(DATA['karty']))


if __name__ == '__main__':
    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent)); main()
    # 29.12.2026: сборка каталога теряла счётчики, согласие на cookies и кнопку «Наверх» — возвращаем сразу, не ждём intl_build
    import beacon, naverh, ga; beacon.add_all(); naverh.add_all(); ga.add_all()
    try:  # 10.12.2026: единый вид v2 (tools/kg_v2.py)
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)
