#!/usr/bin/env python3
# Каталог специалистов и партнёров (06.12.2026, дополнение дизайнера к редизайну).
# Источник — sait/_kg/specialisty.json. Скрипт:
#   1) собирает страницу sait/specialisty/index.html — все карточки, поиск, фильтр по направлениям,
#      разделы по категориям (раздел появляется, только когда в нём есть карточки);
#   2) пересобирает на главной ряд избранных карточек между <!--spec--> и <!--/spec--> —
#      только карточки с "glavnaya": true, в порядке списка (главная не растёт сама);
#   3) добавляет /specialisty/ в sitemap.xml и пересобирает украинскую главную.
# Запуск: python3 tools/specialisty_build.py
import json, re, html, datetime
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
DATA = json.loads((SITE / '_kg' / 'specialisty.json').read_text(encoding='utf-8'))
esc = lambda x: html.escape(x, quote=False)
attr = lambda x: html.escape(x, quote=True)


def card_main(c):
    """карточка на главной — та же разметка, что была вручную (классы .sp, скрипты кнопок работают)"""
    ph = f'<span class="spph" style="background-image:url({attr(c["foto"])})" aria-hidden="true"></span>' if c.get('foto') else ''
    head = ph + f'<span class="spk">{esc(c["kicker"])}</span><b class="spf">{esc(c["flag"])}</b>'
    cl = ' hasph' if c.get('foto') else ''
    if c.get('code'):
        return (f'<div class="sp spbank{cl}">' + head + f'<b class="sph" id="h-bonus">{esc(c["title"])}</b>'
                f'<span class="spp">{esc(c["text"])}</span><span class="spcode"><small>{esc(c["code_label"])}</small><b id="bbvacode">{esc(c["code"])}</b></span>'
                f'<button type="button" class="spb" id="copybbva">{esc(c["button"])}</button><span class="spn">{esc(c["note"])}</span></div>')
    chips = ''.join(f'<i>{esc(x)}</i>' for x in c.get('chips', []))
    return (f'<a class="sp{cl}" href="{attr(c["href"])}">' + head + f'<b class="sph">{esc(c["title"])}</b>'
            f'<span class="spp">{esc(c["text"])}</span><span class="spc">{chips}</span><span class="spb">{esc(c["button"])}</span></a>')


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


MCSS = """
.sp.hasph .spk,.sp.hasph .sph,.sp.hasph .spf{margin-right:90px}
.sp .spph{position:absolute;top:16px;right:16px;width:78px;height:78px;border-radius:14px;background:#E9EEF5 center/cover;border:2px solid #fff;box-shadow:0 6px 16px rgba(16,31,59,.18)}
.kgm{margin:18px 0 0;padding:18px 20px;border-radius:18px;background:linear-gradient(165deg,#FFFBF1,#F6EEDB);border:1.5px solid rgba(214,177,92,.55);box-shadow:0 8px 22px rgba(16,31,59,.08)}
.kgm-h b{display:block;font-size:19px;font-weight:800;color:var(--navy,#101F3B)}.kgm-h span{display:block;margin-top:3px;font-size:13.5px;color:var(--text-2,#4B5567)}
.kgm-bar{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.kgm-bar button{height:40px;padding:0 15px;border-radius:999px;border:1.5px solid var(--gold,#D6B15C);background:#fff;color:var(--navy,#101F3B);font:700 14px var(--font,inherit);cursor:pointer;transition:background .2s,color .2s,transform .2s}
.kgm-bar button:hover{transform:translateY(-1px);background:#FFF6DF}
.kgm-bar button.on{background:var(--navy,#101F3B);border-color:var(--navy,#101F3B);color:#fff}
.kgm-bar button i{font-style:normal;margin-left:6px;opacity:.6;font-weight:600}
.kgm-g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:16px}.kgm-g[hidden]{display:none}
@media (max-width:999px){.kgm-g{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:699px){.kgm{padding:14px}.kgm-g{grid-template-columns:1fr}.kgm-bar{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.kgm-bar button{flex:none}.sp .spph{width:64px;height:64px}.sp.hasph .spk,.sp.hasph .sph,.sp.hasph .spf{margin-right:74px}}
"""

MJS = """<script>(function(){var w=document.getElementById("kgm");if(!w)return;var g=w.querySelector(".kgm-g"),bs=w.querySelectorAll(".kgm-bar button"),cur="";
bs.forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.k;if(cur===k){cur="";g.hidden=true;bs.forEach(function(x){x.classList.remove("on")});return}
cur=k;bs.forEach(function(x){x.classList.toggle("on",x===b)});g.hidden=false;g.querySelectorAll(".kc").forEach(function(c){c.hidden=!(k==="all"||c.dataset.k===k)});
try{gtag("event","katalog_main",{k:k})}catch(e){}})});
g.querySelectorAll("[data-copy]").forEach(function(b){b.addEventListener("click",function(){try{navigator.clipboard.writeText(b.dataset.copy);var t=b.textContent;b.textContent="Скопировано";setTimeout(function(){b.textContent=t},1800)}catch(e){}})})})();</script>"""


def katm():
    """13.12.2026 (Евгений): каталог специалистов прямо на главной под избранными карточками —
    нажал направление, карточки раскрылись тут же; повторное нажатие сворачивает"""
    kats = [k for k in DATA['kategorii'] if any(c['kategoriya'] == k['id'] for c in DATA['karty'])]
    name = {k['id']: k['name'] for k in DATA['kategorii']}
    cnt = lambda k: sum(1 for c in DATA['karty'] if c['kategoriya'] == k)
    btns = f'<button type="button" data-k="all">Все<i>{len(DATA["karty"])}</i></button>' + ''.join(
        f'<button type="button" data-k="{k["id"]}">{esc(k["name"])}<i>{cnt(k["id"])}</i></button>' for k in kats)
    cards = ''.join(card_cat(c, name[c['kategoriya']]).replace('src=katalog', 'src=main-katalog') for c in DATA['karty'])
    return (f'<style>{CSS}{MCSS}</style><div class="kgm" id="kgm"><div class="kgm-h"><b>Все специалисты по направлениям</b>'
            f'<span>Выберите направление, и специалисты откроются прямо здесь</span></div><div class="kgm-bar">{btns}</div>'
            f'<div class="kgm-g" hidden>{cards}</div></div>{MJS}')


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
    fav = ''.join(card_main(c) for c in DATA['karty'] if c.get('glavnaya'))
    block = f'<!--spec--><div class="spg">{fav}</div>{katm()}<!--/spec-->'
    if '<!--spec-->' in s:
        s = re.sub(r'<!--spec-->.*?<!--/spec-->', lambda m: block, s, count=1, flags=re.S)
    else:
        s = re.sub(r'<div class="spg">.*?</div>(?=</section>)', lambda m: block, s, count=1, flags=re.S)
    p.write_text(s, encoding='utf-8')
    # карта сайта
    sm = SITE / 'sitemap.xml'; t = sm.read_text(encoding='utf-8')
    if '/specialisty/' not in t:
        t = t.replace('</urlset>', f'  <url><loc>https://kalmykovgroup.com/specialisty/</loc><lastmod>{datetime.date.today()}</lastmod></url>\n</urlset>')
        sm.write_text(t, encoding='utf-8')
    import ua_build; ua_build.build()
    print('специалистов в каталоге:', len(DATA['karty']), '· на главной:', sum(1 for c in DATA['karty'] if c.get('glavnaya')))


if __name__ == '__main__':
    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent)); main()
    try:  # 10.12.2026: единый вид v2 (tools/kg_v2.py)
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)
