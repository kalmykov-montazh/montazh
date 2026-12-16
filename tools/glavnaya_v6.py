#!/usr/bin/env python3
"""Главная v6: песочно-золотой стиль, картинки GPT, сдержанно (5 правил 16.12.2026)."""
import re, sys
P = '/home/claude/montazh/sait/index.html'
h = open(P, encoding='utf-8').read()
if '<!--v6-->' in h:
    print('уже v6'); sys.exit()

# 1. фото школ и карточек партнёров -> наши картинки
rep = {
    '/shkoly/espanole/?src=main': 'shk1', '/shkoly/aip/?src=main': 'shk2', '/shkoly/euroace/?src=main': 'shk3',
    '/ipoteka/?src=main': 'ipoteka', '/perevod-deneg/?src=main': 'perevod',
    '/oae/?src=main': 'oae', '/rastamozhka/?src=main': 'avto',
}
for href, img in rep.items():
    i = h.find('href="%s"' % href)
    assert i > 0, href
    j = h.find('background-image:url(', i)
    k = h.find(')', j)
    h = h[:j] + 'background-image:url(/img/d/%s.webp' % img + h[k:]

# подобрать школу — фото сверху
h = h.replace('<a class="shkb" href="/shkoly/?src=main">', '<a class="shkb" href="/shkoly/?src=main"><span class="v6ph" style="background-image:url(/img/d/shkpod.webp)" aria-hidden="true"></span>', 1)

# 2. жильё — фото сверху у трёх карточек
h = h.replace('<a href="/upravlenie/?src=main-zhile"><b>', '<a href="/upravlenie/?src=main-zhile"><span class="v6ph" style="background-image:url(/img/d/upr.webp)" aria-hidden="true"></span><b>', 1)
h = h.replace('<a href="#razbor"><b>Разбор', '<a href="#razbor"><span class="v6ph" style="background-image:url(/img/d/razbor.webp)" aria-hidden="true"></span><b>Разбор', 1)
h = h.replace('data-open="dlg-match"><b>Снять', 'data-open="dlg-match"><span class="v6ph" style="background-image:url(/img/d/snyat.webp)" aria-hidden="true"></span><b>Снять', 1)

# 3. обложки гайдов -> картинки-книги
def cover(m):
    key = m.group(1)
    block = m.group(0)
    return re.sub(r'<div class="ngbk" aria-hidden="true">.*?</div></div>',
                  '<div class="ngbk v6bk" aria-hidden="true"><img src="/img/d/c-%s.webp" alt="" loading="lazy" width="448" height="560"></div>' % key,
                  block, count=1, flags=re.S)
h, n = re.subn(r'<a class="ngc[^"]*" href="https://t\.me/kalmykov_spain_bot\?start=buy-([a-z0-9]+)_site".*?</a>', cover, h, flags=re.S)
print('обложек гайдов:', n)

# бесплатные (чек-лист и шпаргалка)
for art, key in (('fm fm-a', 'chek'), ('fm fm-z', 'oshibki')):
    i = h.find('<article class="%s"' % art)
    j = h.find('<div class="fm-st"', i)
    k = h.find('<div class="fm-tx">', j)
    h = h[:j] + '<div class="fm-st v6fm" aria-hidden="true"><img src="/img/d/c-%s.webp" alt="" loading="lazy"></div>\n' % key + h[k:]

# 4. обо мне — золотая рамка, панорама под блоком
h = h.replace('<section class="about reveal" aria-labelledby="h-about">', '<section class="about reveal v6about" aria-labelledby="h-about">', 1)
i = h.find('class="about reveal v6about"')
j = h.find('</section>', i) + len('</section>')
h = h[:j] + '<div class="v6pano" aria-hidden="true"></div>' + h[j:]

# 5. золотые разделители перед крупными блоками
div = '<div class="v6div" aria-hidden="true"><i></i></div>'
for key in ('<section class="v4sec" aria-labelledby="h-v4s">', '<section class="v4trip"', '<section class="ng" aria-labelledby="h-ng">', '<section class="v4sec" aria-labelledby="h-v4z">'):
    i = h.find(key); assert i > 0, key
    h = h[:i] + div + h[i:]

css = r'''<!--v6--><style id="v6">
/* 16.12.2026 песочно-золотой стиль: сдержанно, фото маленькие, золото по чуть-чуть */
body,.kg-page,main{background:#F6F2E9!important}
:root{--bg:#F6F2E9;--border:#E4D9C6;--btn-border:#E0D3BB;--text:#1E2A3A;--text-2:#5A5F68}
h1,h2,h3{color:#1E2A3A}
.kg-eye{color:#9A7A33!important}
/* кнопки: тёмно-синие заливки -> золото */
.spb,.kg-btn:not(.kg-btn-2),a.rzgo,.lwform,.fm-b,.ngk,.carf button,.shkc em{background:#D6B15C!important;color:#1E2A3A!important;border-color:#D6B15C!important}
.spb:hover,.kg-btn:not(.kg-btn-2):hover,.fm-b:hover,.ngk:hover{background:#C79E45!important}
/* фото сверху карточки, невысокая полоска */
.v6ph,.sp.hasph .spph,.shkc .shkph{position:static!important;display:block!important;width:auto!important;height:120px!important;margin:-16px -16px 12px!important;border-radius:0!important;border:0!important;box-shadow:none!important;background:#EFE6D6 center/cover no-repeat!important}
.sp.hasph{overflow:hidden;padding-top:16px}
.sp.hasph .spph{margin:-16px -18px 12px!important}
.shkph-on b,.shkph-on>span:not(.shkph){margin-right:0!important}
.shkc{padding:16px!important;background:#fff!important;border:1px solid #E4D9C6!important;border-radius:16px!important}
.shkc .shkph{margin:-16px -16px 12px!important}
.shkb{overflow:hidden;background:#FBF3DF!important;border:1px solid rgba(214,177,92,.55)!important;color:#1E2A3A!important}
.shkb .v6ph{margin:-16px -16px 12px!important;height:100px!important}
.v4zh a,.v4zh button{overflow:hidden;border-color:#E4D9C6!important}
.v4zh .v6ph{margin:-16px -16px 10px!important;height:110px!important}
.sp,.v4zh a,.v4zh button,.shkc,.ngc{box-shadow:0 1px 2px rgba(60,45,20,.04),0 8px 24px rgba(60,45,20,.06)!important}
/* гайды: настоящие книжки, без лишнего */
.ng{position:relative}
.ng::before{content:"";position:absolute;inset:-10px calc(50% - 50vw);background:url(/img/d/uzor.webp) center/560px repeat;opacity:.18;z-index:-1;pointer-events:none}
.v6bk{background:transparent!important;display:flex;align-items:center;justify-content:center;padding:6px 0!important}
.v6bk img{display:block;width:auto;height:180px;max-width:100%;object-fit:contain;filter:drop-shadow(0 10px 14px rgba(60,40,15,.18))}
.v6fm{background:transparent!important;display:flex;align-items:center;justify-content:center}
.v6fm img{height:100%;width:auto;max-height:170px;object-fit:contain}
.ngt{background:#F3E7C8!important;color:#7A5C1E!important}
.ngp{color:#1E2A3A!important}
/* разделитель */
.v6div{display:flex;align-items:center;justify-content:center;margin:34px auto 6px;max-width:560px}
.v6div::before,.v6div::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,transparent,#D6B15C)}
.v6div::after{background:linear-gradient(90deg,#D6B15C,transparent)}
.v6div i{width:9px;height:9px;margin:0 12px;transform:rotate(45deg);border:1.5px solid #D6B15C;background:#F6F2E9}
/* обо мне: фото в золотой рамке + панорама */
.v6about{background:#fff!important;border:1px solid #E4D9C6!important;border-radius:20px!important}
.v6about img{border:3px solid #D6B15C!important;padding:4px;background:#fff;box-shadow:0 8px 22px rgba(60,40,15,.15)!important}
.v6pano{height:170px;margin:14px 0 4px;border-radius:18px;background:url(/img/d/panorama.webp) center 60%/cover;box-shadow:0 8px 24px rgba(60,40,15,.12)}
/* подвал песочный */
footer{background:#EFE6D6!important;color:#5A5F68!important;border-top:1px solid #E4D9C6}
footer a{color:#1E2A3A!important}
footer h2,footer h3,footer b,footer strong{color:#1E2A3A!important}
footer svg{color:#9A7A33}
@media(max-width:700px){
 .v6ph,.sp.hasph .spph,.shkc .shkph{height:96px!important}
 .v4zh .v6ph{height:90px!important}
 .v6bk img{height:150px}
 .v6pano{height:110px}
 .v6div{margin:24px auto 4px}
}
</style>'''
h = h.replace('</head>', css + '\n</head>', 1)
open(P, 'w', encoding='utf-8').write(h)
print('ok')
