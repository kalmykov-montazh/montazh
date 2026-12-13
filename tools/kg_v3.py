#!/usr/bin/env python3
"""Kalmykov Group — второй дизайнерский проход внутренних страниц (v3, 13.12.2026).

Работает ПОСЛЕ kg_v2.py (вызывается в конце kg_v2.run_all) и только переставляет разметку:
  1. /novosti/ — список новостей как у новостного издания: главная новость большой карточкой
     с фото, рядом ещё две, дальше сетка карточек с фото и компактный список старых;
     фильтр по темам (кнопки) — прямо на странице, без перезагрузки.
  2. /polezno/ — каталог статей: навигация по разделам, большие гайды отдельными
     «обложками», статьи — карточками в сетке.
  3. Статьи и новости: содержание с переходами к разделам (если разделов 4 и больше),
     блоки продажи своих гайдов — в редакционном виде (класс kga-prod, без эмодзи).
Тексты, заголовки, адреса, мета-теги, ссылки и JSON-LD не меняет. Повторный запуск ничего не ломает.
Стили — /kg-article.css (раздел v3).

Запуск: python3 tools/kg_v3.py
"""
import os, re, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIT = os.path.join(ROOT, 'sait')

DATE_PREFIX = re.compile(r'^\d{1,2} [а-яёіїєґ]+:\s*', re.I)


def _kg2():
    import kg_v2
    return kg_v2


def _read(rel):
    p = os.path.join(SAIT, rel)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else None


def _write(rel, s):
    open(os.path.join(SAIT, rel), 'w', encoding='utf-8').write(s)


# ---------------------------------------------------------------- 1. список новостей
NEWS_T = {'ru': {'all': 'Все', 'more': 'Ещё новости', 'flt': 'Темы новостей', 'none': 'В этой теме пока нет новостей'},
          'uk': {'all': 'Усі', 'more': 'Ще новини', 'flt': 'Теми новин', 'none': 'У цій темі поки немає новин'}}


def news_list(rel='novosti/index.html'):
    s = _read(rel)
    if not s or 'class="nw-wrap"' in s: return False
    m = re.search(r'<div class="list">(.*?)</div>', s, re.S)
    if not m: return False
    kg2 = _kg2()
    lang = 'uk' if 'lang="uk"' in s[:400] else 'ru'
    T = NEWS_T[lang]
    items = []
    for a in re.finditer(r'<a href="([^"]+)"><b>(.*?)</b><span>(.*?)</span></a>', m.group(1), re.S):
        href, title, date = a.group(1), a.group(2).strip(), a.group(3).strip()
        slug = href.rstrip('/').split('/')[-1]
        clean = DATE_PREFIX.sub('', H.unescape(title)).strip()
        clean = clean[:1].upper() + clean[1:]
        tp = kg2.topic_by_text(clean)
        label = kg2.UA_TOPIC[tp[0]][0] if lang == 'uk' else tp[1]
        items.append({'href': href, 'title': H.escape(clean), 'raw': title, 'date': date, 'img': kg2.img_of(slug), 't': tp[0], 'tl': label})
    if not items: return False

    def kick(it):
        return '<span class="nw-k"><i>%s</i><time>%s</time></span>' % (it['tl'], it['date'])

    def card(it, cls):
        img = ('<span class="nw-im"><img src="%s" alt="" loading="lazy"></span>' % it['img']) if it['img'] else '<span class="nw-im nw-noimg" aria-hidden="true"></span>'
        return '<a class="%s" data-t="%s" href="%s">%s<span class="nw-tx">%s<b>%s</b></span></a>' % (cls, it['t'], it['href'], img, kick(it), it['title'])

    with_img = [x for x in items if x['img']]
    lead = with_img[0] if with_img else items[0]
    rest = [x for x in items if x is not lead]
    side = [x for x in rest if x['img']][:2]
    rest = [x for x in rest if x not in side]
    grid = [x for x in rest if x['img']][:9]
    tail = [x for x in rest if x not in grid]

    topics = []
    for it in items:
        if (it['t'], it['tl']) not in topics: topics.append((it['t'], it['tl']))
    flt = ('<div class="nw-flt" role="group" aria-label="%s"><button type="button" class="on" data-t="">%s <i>%d</i></button>' % (T['flt'], T['all'], len(items))
           + ''.join('<button type="button" data-t="%s">%s <i>%d</i></button>' % (k, l, sum(1 for x in items if x['t'] == k)) for k, l in topics) + '</div>')
    lead_html = ('<a class="nw-lead" data-t="%s" href="%s"><span class="nw-im"><img src="%s" alt="" fetchpriority="high"></span>'
                 '<span class="nw-tx">%s<b>%s</b></span></a>') % (lead['t'], lead['href'], lead['img'], kick(lead), lead['title']) if lead['img'] else card(lead, 'nw-c')
    top = '<div class="nw-top">%s<div class="nw-side">%s</div></div>' % (lead_html, ''.join(card(x, 'nw-s') for x in side))
    grid_html = '<div class="nw-grid">%s</div>' % ''.join(card(x, 'nw-c') for x in grid) if grid else ''
    tail_html = ''
    if tail:
        rows = ''.join('<a class="nw-r" data-t="%s" href="%s">%s<span class="nw-tx">%s<b>%s</b></span></a>'
                       % (x['t'], x['href'], ('<span class="nw-th"><img src="%s" alt="" loading="lazy"></span>' % x['img']) if x['img'] else '<span class="nw-th nw-noimg" aria-hidden="true"></span>', kick(x), x['title']) for x in tail)
        tail_html = '<section class="nw-more"><h2>%s</h2><div class="nw-rows">%s</div></section>' % (T['more'], rows)
    js = ('<script>(function(){var w=document.querySelector(".nw-wrap");if(!w)return;var bs=w.querySelectorAll(".nw-flt button"),it=w.querySelectorAll("[data-t]:not(button)"),e=w.querySelector(".nw-none");'
          'bs.forEach(function(b){b.addEventListener("click",function(){var t=b.dataset.t,n=0;bs.forEach(function(x){x.classList.toggle("on",x===b)});'
          'it.forEach(function(a){var ok=!t||a.dataset.t===t;a.hidden=!ok;if(ok)n++});w.classList.toggle("nw-f",!!t);if(e)e.hidden=n>0})})})()</script>')
    new = ('<div class="nw-wrap">%s%s%s%s<p class="nw-none" hidden>%s</p></div>%s'
           % (flt, top, grid_html, tail_html, T['none'], js))
    s = s[:m.start()] + new + s[m.end():]
    s = s.replace('<body class="kgs', '<body class="kgs nwp', 1) if 'nwp' not in s[:s.find('>', s.find('<body')) + 1] else s
    _write(rel, s)
    return True


# ---------------------------------------------------------------- 2. каталог «Полезное»
POL_T = {'ru': {'guides': 'Большие гайды с PDF', 'g': 'Гайд · PDF', 'nav': 'Разделы', 'read': 'Читать'},
         'uk': {'guides': 'Великі гайди з PDF', 'g': 'Гайд · PDF', 'nav': 'Розділи', 'read': 'Читати'}}


def polezno_list(rel='polezno/index.html'):
    s = _read(rel)
    if not s or 'class="pl-nav"' in s: return False
    lang = 'uk' if 'lang="uk"' in s[:400] else 'ru'
    T = POL_T[lang]
    blocks = list(re.finditer(r'<div class="card list"( id="([^"]*)")?><h2 style="margin-top:0">(.*?)</h2>(.*?)</div>', s, re.S))
    if not blocks: return False
    kg2 = _kg2()
    nav = []
    out = s
    for b in reversed(blocks):
        bid, title, body = b.group(2), b.group(3), b.group(4)
        links = re.findall(r'<a href="([^"]+)"><b>(.*?)</b>(?:<span>(.*?)</span>)?</a>', body, re.S)
        if not bid:  # большие гайды
            cards = ''.join('<a class="pl-g" href="%s"><span class="pl-cv" aria-hidden="true"><i>%s</i><em>%s</em><u>Kalmykov Group</u></span>'
                            '<span class="pl-gt"><b>%s</b><span>%s →</span></span></a>' % (h, T['g'], t, t, T['read']) for h, t, _ in links)
            new = '<section class="card pl-guides" id="gaidy-pdf"><h2>%s</h2><div class="pl-gg">%s</div></section>' % (title, cards)
            anchor = ('gaidy-pdf', title)
        else:
            tp = kg2.tinfo(kg2.POLEZNO_TOPIC.get(bid, 'zhizn'))[0]
            cards = ''.join('<a class="pl-a pl-%s" href="%s"><b>%s</b>%s<em>%s →</em></a>'
                            % (tp, h, t, ('<span>%s</span>' % d) if d else '', T['read']) for h, t, d in links)
            new = ('<section class="card pl-sec" id="%s"><h2>%s <i>%d</i></h2><div class="pl-grid">%s</div></section>'
                   % (bid, title, len(links), cards))
            anchor = (bid, title)
        nav.insert(0, (anchor[0], re.sub(r'<.*?>', '', anchor[1]), len(links)))
        out = out[:b.start()] + new + out[b.end():]
    navh = ('<nav class="pl-nav" aria-label="%s">' % T['nav']) + ''.join(
        '<a href="#%s">%s <i>%d</i></a>' % (H.escape(i, quote=True), t, n) for i, t, n in nav) + '</nav>'
    # навигация — сразу под шапкой страницы (первая карточка с h1)
    i = out.find('</p></div>', out.find('<h1>'))
    if i < 0: return False
    i += len('</p></div>')
    out = out[:i] + navh + out[i:]
    _write(rel, out)
    return True


# ---------------------------------------------------------------- 3. статьи и новости
TOC_T = {'ru': 'Содержание', 'uk': 'Зміст'}


def _slug(t, used):
    base = re.sub(r'[^a-zа-яёіїєґ0-9]+', '-', re.sub(r'<.*?>', '', t).lower()).strip('-')[:48] or 'razdel'
    s, n = base, 2
    while s in used: s, n = '%s-%d' % (base, n), n + 1
    used.add(s)
    return s


PROD_TOP = re.compile(r'<a href="(/go/[a-z0-9]+\?src=st_top)" target="_blank" rel="noopener" style="[^"]*"><span style="font-size:26px">[^<]*</span>')
PROD_BOT = re.compile(r'(<a href="/go/[a-z0-9]+\?src=st" target="_blank" rel="noopener") style="[^"]*"><b style="[^"]*">(?:📘|📗|📕|🎬|📄|🎥)\s*')


def article_polish(rel):
    s = _read(rel)
    if not s or 'class="kgs kga' not in s or 'kga-body' not in s: return False
    o = s
    lang = 'uk' if 'lang="uk"' in s[:400] else 'ru'
    # блоки своих гайдов — редакционный вид, без эмодзи
    s = PROD_TOP.sub(lambda m: '<a class="kga-prod kga-prod-top" href="%s" target="_blank" rel="noopener"><span class="kga-mini" aria-hidden="true"></span>' % m.group(1), s)
    s = PROD_BOT.sub(lambda m: m.group(1).replace('<a ', '<a class="kga-prod kga-prod-card" ', 1) + '><b>', s)
    # содержание (пересобирается каждый раз — место и пункты всегда по текущему тексту)
    s = re.sub(r'<nav class="kga-toc".*?</nav>', '', s, count=1, flags=re.S)
    if True:
        b0 = s.find('<div class="kga-body">')
        if b0 > 0:
            b1 = s.find('<div class="kga-tags"', b0)
            body = s[b0:b1 if b1 > 0 else len(s)]
            hs = list(re.finditer(r'<h2( id="[^"]*")?>(.*?)</h2>', body, re.S))
            hs = [h for h in hs if 'Источники' not in h.group(2) and 'Джерела' not in h.group(2)]
            if len(hs) >= 4:
                used, items, nb = set(), [], body
                for h in reversed(hs):
                    sid = re.search(r'id="([^"]*)"', h.group(0))
                    sid = sid.group(1) if sid else _slug(h.group(2), used)
                    items.insert(0, (sid, re.sub(r'<.*?>', '', h.group(2)).strip()))
                    if not h.group(1):
                        nb = nb[:h.start()] + '<h2 id="%s">%s</h2>' % (sid, h.group(2)) + nb[h.end():]
                toc = ('<nav class="kga-toc" aria-label="%s"><details open><summary>%s <i>%d</i></summary><ol>%s</ol></details><script>(function(){var d=document.currentScript.previousElementSibling;if(d&&innerWidth<700&&d.querySelectorAll("li").length>6)d.open=false})()</script></nav>'
                       % (TOC_T[lang], TOC_T[lang], len(items), ''.join('<li><a href="#%s">%s</a></li>' % (i, H.escape(H.unescape(t))) for i, t in items)))
                # перед первым разделом (после лида, блока гайда и «Коротко»)
                h0 = nb.find('<h2 id="%s"' % items[0][0])
                nb = (nb[:h0] + toc + nb[h0:]) if h0 > 0 else nb.replace('<div class="kga-body">', '<div class="kga-body">' + toc, 1)
                s = s[:b0] + nb + s[b0 + len(body):]
    if s != o:
        _write(rel, s)
        return True
    return False


def polish_all():
    n = 0
    try:
        if news_list(): n += 1
    except Exception as e: print('kg_v3 новости:', e)
    try:
        if polezno_list(): n += 1
    except Exception as e: print('kg_v3 полезное:', e)
    for d in ('novosti', 'polezno', 'polezno/ua'):
        dp = os.path.join(SAIT, d)
        if not os.path.isdir(dp): continue
        for f in sorted(os.listdir(dp)):
            if not f.endswith('.html') or f == 'index.html': continue
            try:
                if article_polish(d + '/' + f): n += 1
            except Exception as e: print('kg_v3:', d, f, e)
    print('kg_v3: обновлено страниц', n)
    return n


if __name__ == '__main__':
    polish_all()
