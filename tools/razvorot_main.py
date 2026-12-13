#!/usr/bin/env python3
# 13.12.2026 (Евгений): «Полезные сервисы для поездок» и «Покупки» — как специалисты: под блоком на главной
# полоса с направлениями, нажал — сервисы раскрываются прямо на главной, без перехода на отдельную страницу.
# 13.12.2026 04:04 (Евгений): на кнопках разделов фото не нужно — чистые овалы, как у специалистов; фото только на карточках.
# Источник — страницы /poezdki/ (разделы <section class="sec" id=…>) и /pokupki/ (карточки .it с меткой <i>).
# Ставит блоки между <!--razv-poezdki-->…<!--/razv-poezdki--> и <!--razv-pokupki-->…<!--/razv-pokupki-->
# (первый раз — вместо плашек «Все N сервисов/магазинов →»). Запускается сам из tools/ua_build.py,
# поэтому главная догоняет любые правки страниц поездок и покупок. Вручную: python3 tools/razvorot_main.py
import re, html
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
esc = lambda x: html.escape(x, quote=False)

CSS = """<style>
.rzv{margin:16px 0 4px;padding:16px 18px;border-radius:18px;background:linear-gradient(165deg,#FFFBF1,#F6EEDB);border:1.5px solid rgba(214,177,92,.55);box-shadow:0 8px 22px rgba(16,31,59,.08)}
.rzv-h b{display:block;font-size:18px;font-weight:800;color:var(--navy,#101F3B)}.rzv-h span{display:block;margin-top:3px;font-size:13.5px;color:var(--text-2,#4B5567)}
.rzv-bar{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.rzv-bar button{display:inline-flex;align-items:center;gap:7px;height:40px;padding:0 14px 0 5px;border-radius:999px;border:1.5px solid var(--gold,#D6B15C);background:#fff;color:var(--navy,#101F3B);font:700 14px var(--font,inherit);cursor:pointer;transition:background .2s,color .2s,transform .2s}
.rzv-bar button.np{padding-left:14px}
.rzv-bar button:hover{transform:translateY(-1px);background:#FFF6DF}
.rzv-bar button.on{background:var(--navy,#101F3B);border-color:var(--navy,#101F3B);color:#fff}
.rzv-bar button s{width:30px;height:30px;border-radius:50%;background:#E9EEF5 center/cover;flex:none}
.rzv-bar button i{font-style:normal;opacity:.6;font-weight:600}
.rzv-g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:14px}.rzv-g[hidden]{display:none}
.rzv-it{position:relative;display:flex;flex-direction:column;gap:5px;padding:14px 14px 14px 88px;min-height:92px;border-radius:14px;background:#fff;border:1px solid var(--border,#E3E8EF);color:var(--text,#16233a);text-decoration:none;transition:transform .2s,box-shadow .2s}
.rzv-it:hover{transform:translateY(-2px);box-shadow:0 8px 20px rgba(16,31,59,.12)}
.rzv-it u{position:absolute;left:12px;top:12px;width:64px;height:64px;border-radius:12px;background:#E9EEF5 center/cover;text-decoration:none}
.rzv-it b{font-size:15.5px;color:var(--navy,#101F3B);line-height:1.25}.rzv-it span{font-size:13px;line-height:1.45;color:var(--text-2,#4B5567)}
.rzv-it em{font-style:normal;font-weight:700;font-size:13px;color:var(--gold-ink,#8A6A1F);margin-top:auto}
.rzv-n{margin:10px 0 0;font-size:12px;color:var(--muted,#7A8494)}
@media (max-width:999px){.rzv-g{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:699px){.rzv{padding:14px}.rzv-g{grid-template-columns:1fr}.rzv-bar{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.rzv-bar button{flex:none}}
</style>"""

JS = """<script>(function(){document.querySelectorAll(".rzv").forEach(function(w){if(w.dataset.on)return;w.dataset.on=1;var g=w.querySelector(".rzv-g"),bs=w.querySelectorAll(".rzv-bar button"),cur="";
bs.forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.k;if(cur===k){cur="";g.hidden=true;bs.forEach(function(x){x.classList.remove("on")});return}
cur=k;bs.forEach(function(x){x.classList.toggle("on",x===b)});g.hidden=false;g.querySelectorAll(".rzv-it").forEach(function(c){c.hidden=!(k==="all"||c.dataset.k===k)});
try{gtag("event","razvorot_main",{blok:w.id,k:k})}catch(e){}})})})})();</script>"""


def item(href, rel, ph, name, txt, k):
    rel = f' target="_blank" rel="{rel}"' if rel else ''
    return (f'<a class="rzv-it" data-k="{k}" href="{href}"{rel}><u style="background-image:url({ph})" aria-hidden="true"></u>'
            f'<b>{name}</b><span>{txt}</span><em>Перейти →</em></a>')


def block(bid, title, sub, cats, items, note):
    total = len(items)
    btns = f'<button type="button" class="np" data-k="all">Все <i>{total}</i></button>' + ''.join(
        f'<button type="button" class="np" data-k="{k}">{esc(n)} <i>{c}</i></button>' for k, n, ph, c in cats)
    return (f'<div class="rzv" id="{bid}"><div class="rzv-h"><b>{title}</b><span>{sub}</span></div>'
            f'<div class="rzv-bar">{btns}</div><div class="rzv-g" hidden>{"".join(items)}</div></div>')


def poezdki():
    s = (SITE / 'poezdki' / 'index.html').read_text(encoding='utf-8')
    cats, items = [], []
    for m in re.finditer(r'<section class="sec" id="([^"]+)">(.*?)</section>', s, re.S):
        k, body = m.group(1), m.group(2)
        ph = re.search(r'background-image:url\(([^)]+)\)', body)
        ph = ph.group(1).replace('w=900&h=300', 'w=160&h=160').replace('w=900&amp;h=300', 'w=160&amp;h=160') if ph else ''
        name = re.search(r'<h2><span>([^<]+)</span></h2>', body).group(1)
        its = re.findall(r'<a class="it" href="([^"]+)"(?: target="_blank")?(?: rel="([^"]*)")?[^>]*><b>(.*?)</b><span>(.*?)</span>', body, re.S)
        for href, rel, b, t in its:
            items.append(item(href.replace('src=katalog-poezdki', 'src=main-razv'), rel or 'sponsored noopener', ph, b, t, k))
        if its:
            cats.append((k, name.replace(' (eSIM)', '').split(' — ')[0], ph, len(its)))
    return block('rzv-poezdki', 'Все сервисы для поездки по разделам', 'Выберите раздел, и сервисы откроются прямо здесь', cats, items, '')


def pokupki():
    s = (SITE / 'pokupki' / 'index.html').read_text(encoding='utf-8')
    order, cats, items = [], {}, []
    for href, rel, ph, i, b, t in re.findall(
            r'<a class="it" href="([^"]+)"(?: target="_blank")?(?: rel="([^"]*)")?[^>]*><span class="ph" style="background-image:url\(([^)]+)\)"></span><i>([^<]+)</i><b>(.*?)</b><span>(.*?)</span></a>', s, re.S):
        if i not in cats:
            cats[i] = ['c%d' % len(order), ph, 0]; order.append(i)
        cats[i][2] += 1
        items.append(item(href.replace('src=katalog-pokupki', 'src=main-razv'), rel or 'sponsored noopener', ph, b, t, cats[i][0]))
    cl = [(cats[i][0], i, cats[i][1], cats[i][2]) for i in order]
    return block('rzv-pokupki', 'Все магазины по разделам', 'Выберите раздел, и магазины откроются прямо здесь', cl, items, '')


def run():
    p = SITE / 'index.html'; s = p.read_text(encoding='utf-8')
    for key, fn, link in (('poezdki', poezdki, '/poezdki/'), ('pokupki', pokupki, '/pokupki/')):
        b = f'<!--razv-{key}-->' + (CSS if key == 'poezdki' else '') + fn() + (JS if key == 'pokupki' else '') + f'<!--/razv-{key}-->'
        if f'<!--razv-{key}-->' in s:
            s = re.sub(rf'<!--razv-{key}-->.*?<!--/razv-{key}-->', lambda m: b, s, count=1, flags=re.S)
        else:
            s, n = re.subn(rf'<a class="trip-all" href="{link}">.*?</a>', lambda m: b, s, count=1, flags=re.S)
            if not n: print('razvorot: нет места для', key)
            s = re.sub(rf'<a class="allsv" href="{link}">.*?</a>', '', s, count=1, flags=re.S)
    p.write_text(s, encoding='utf-8')


if __name__ == '__main__':
    run(); print('razvorot: готово')
