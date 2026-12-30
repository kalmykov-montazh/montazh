#!/usr/bin/env python3
"""Все картинки поста сразу (решение 29.12.2026 03:40, пост во все соцсети):
python3 kartinka.py vse фото.jpg папка/2027-01-05 dannye.json [yarkie | spokoynye]
  → <начало>_kv.jpg 1:1 (Facebook, Threads, X, Bluesky, LinkedIn, YouTube, Google), _ig.jpg 4:5, _tt1.jpg _tt2.jpg _tt3.jpg 9:16, _tg.jpg 16:9 (Telegram)
  dannye.json: booking, nasha, zag, podpis, stroki (4 строки «что входит»), proverka («29 декабря»)
Одна картинка поста «один отель, две цены»: живое фото города + две бирки Muse + цены. 29.12.2026
python3 kartinka.py фото.jpg выход.jpg "119 €" "95 €" "Один и тот же номер в Валенсии" "1 ночь, 14–15 февраля, двое, без завтрака" [yarkie | spokoynye]
"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); S = 1080
MONT = next(iter(glob.glob('/usr/share/fonts/**/Montserrat[[]wght[]].ttf', recursive=True)), None)
def font(sz, w):
    f = ImageFont.truetype(MONT, sz); f.set_variation_by_axes([w]); return f
def fit(d, t, sz, w, mx):
    while d.textlength(t, font=font(sz, w)) > mx: sz -= 2
    return font(sz, w)
def zoloto(size):
    g = Image.new('RGB', (1, 100)); st = [(0, (255, 236, 170)), (45, (226, 183, 84)), (55, (201, 152, 52)), (100, (247, 218, 138))]
    for y in range(100):
        a = max(i for i in range(4) if st[i][0] <= y); b = min(a + 1, 3); k = (y - st[a][0]) / max(1, st[b][0] - st[a][0])
        g.putpixel((0, y), tuple(round(p + (q - p) * k) for p, q in zip(st[a][1], st[b][1])))
    return g.resize(size)
def tablichka(w, adres='kalmykovgroup.com'):
    """Наша фирменная табличка: чёрная, золотая рамка, значок KG и kalmykovgroup.com золотом (решение Евгения 29.12.2026 03:27)"""
    K = 3; W = w * K; h = round(W * .205); t = Image.new('RGBA', (W, h), (0, 0, 0, 0)); r = round(h * .24); o = round(h * .07)
    m = Image.new('L', (W, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W - 1, h - 1), r, fill=255); t.paste(zoloto((W, h)), (0, 0), m)
    ImageDraw.Draw(t).rounded_rectangle((o, o, W - 1 - o, h - 1 - o), r - o, fill='#0a0a0d')
    s = round(h * .70); ik = Image.open(os.path.join(H, '..', '..', 'sait', 'icon-512.png')).convert('RGBA').resize((s, s), Image.LANCZOS); x = round(h * .17); t.alpha_composite(ik, (x, (h - s) // 2))
    x0 = x + s + round(h * .13); m = Image.new('L', (W, h), 0); d = ImageDraw.Draw(m); d.text((x0, h * .5), adres, font=fit(d, adres, round(h * .5), 800, W - x0 - round(h * .2)), fill=255, anchor='lm')
    t.paste(zoloto((W, h)), (0, 0), m); return t.resize((w, round(h / K)), Image.LANCZOS)
def tablichka2(w, h=0):
    """Табличка НА БИРКЕ: адрес в 2 строки, KALMYKOV белым и GROUP.COM золотом, чтобы читался в сетке Instagram не хуже слова Booking (Евгений 30.12.2026 03:26)"""
    K = 3; W = round(w * K); h = round(h * K) if h else round(W * .46); t = Image.new('RGBA', (W, h), (0, 0, 0, 0)); r = round(h * .14); o = round(h * .03)
    m = Image.new('L', (W, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W - 1, h - 1), r, fill=255); t.paste(zoloto((W, h)), (0, 0), m)
    d = ImageDraw.Draw(t); d.rounded_rectangle((o, o, W - 1 - o, h - 1 - o), r - o, fill='#0a0a0d')
    d.text((W / 2, h * .30), 'KALMYKOV', font=fit(d, 'KALMYKOV', round(h * .42), 800, W * .90), fill='white', anchor='mm')
    m = Image.new('L', (W, h), 0); ImageDraw.Draw(m).text((W / 2, h * .71), 'GROUP.COM', font=fit(d, 'GROUP.COM', round(h * .42), 800, W * .90), fill=255, anchor='mm')
    t.paste(zoloto((W, h)), (0, 0), m); return t.resize((round(W / K), round(h / K)), Image.LANCZOS)
def birka(png, name, cena, cn, cc, shir, ugol):
    b = Image.open(os.path.join(H, png)).convert('RGBA'); k = shir / b.width; b = b.resize((shir, round(b.height * k)), Image.LANCZOS)
    d = ImageDraw.Draw(b); cx = b.width * .497; mx = b.width * .80
    if name == 'kalmykovgroup.com':
        t = tablichka2(shir * .86); b.alpha_composite(t, (round(cx - t.width / 2), round(b.height * .485 - t.height / 2)))
        d.text((cx, b.height * .80), cena, font=fit(d, cena, round(shir * .27), 800, mx), fill=cc, anchor='mm'); return b.rotate(ugol, Image.BICUBIC, expand=True)
    else: d.text((cx, b.height * .49), name, font=fit(d, name, round(shir * .14), 800, mx), fill=cn, anchor='mm')
    d.text((cx, b.height * .735), cena, font=fit(d, cena, round(shir * .30), 800, mx), fill=cc, anchor='mm')
    return b.rotate(ugol, Image.BICUBIC, expand=True)
# наборы бирок: (файл, цвет имени, цвет цены) для Booking и для нас. Набор по умолчанию «yarkie» (Евгений 29.12.2026: «цвета поярче»)
NABORY = {'yarkie': (('birka_krasnaya.png', '#FFF3C4', '#FFFFFF'), ('birka_zheltaya.png', '#3A2E00', '#101F3B')),
          'spokoynye': (('birka_sinyaya.png', '#EBD9A6', '#FFFFFF'), ('birka_kremovaya.png', '#5A4A22', '#101F3B'))}
def fon(foto, W, H, temno=0):
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(foto)).convert('RGB'), (W, H), Image.LANCZOS).convert('RGBA')
    if temno: im = im.filter(ImageFilter.GaussianBlur(7)); im.alpha_composite(Image.new('RGBA', (W, H), (10, 18, 38, temno)))
    return im
def birki(im, c1, c2, nabor, x, y, k=1.0):
    n1, n2 = NABORY[nabor]
    for b, xy in ((birka(n1[0], 'Booking', c1, n1[1], n1[2], round(455 * k), 4), (x + 40 * k, y)),
                  (birka(n2[0], 'kalmykovgroup.com', c2, n2[1], n2[2], round(500 * k), -4), (x + 520 * k, y + 46 * k))):
        xy = (round(xy[0]), round(xy[1])); sh = Image.new('RGBA', b.size, (0, 0, 0, 0)); sh.putalpha(b.getchannel('A').point(lambda v: v * .55)); L = Image.new('RGBA', im.size, (0, 0, 0, 0))
        L.paste(sh, (xy[0] + 10, xy[1] + 20)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(b, xy)
def polosa(im, y, h, z1, z2, r1=54, r2=40, adres=''):
    """Тёмная полоса: заголовок, условия и, где ссылка не нажимается, адрес страницы с отелями"""
    W = im.width; L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle((0, y, W, y + h), fill=(16, 31, 59, 235)); d.rectangle((0, y, W, y + 5), fill='#D6B15C')
    if y + h < im.height: d.rectangle((0, y + h - 5, W, y + h), fill='#D6B15C')
    d.text((W / 2, y + r1 * 1.33), z1, font=fit(d, z1, r1, 700, W - 80), fill='white', anchor='mm'); d.text((W / 2, y + r1 * 1.33 + r2 * 1.88), z2, font=fit(d, z2, r2, 500, W - 80), fill='#F3E7C8', anchor='mm')
    im.alpha_composite(L)
    if adres: t = tablichka(round(W * .66), adres); im.alpha_composite(t, ((W - t.width) // 2, round(y + r1 * 1.33 + r2 * 1.88 + r2 * .95)))
def save(im, out): im.convert('RGB').save(out, quality=93)
def main(foto, out, c1, c2, z1, z2, nabor='yarkie'):
    im = fon(foto, S, S); birki(im, c1, c2, nabor, 0, 150); polosa(im, 868, 212, z1, z2); save(im, out)
def list_tt(foto, zag, stroki, out, adres='', nomera=False):
    """Листы 2 и 3 для TikTok: крупный заголовок и белая карточка. Верх 250 и низ 420 точек пустые, их закрывает TikTok"""
    W, H = 1080, 1920; im = fon(foto, W, H, 150); L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((W / 2, 350), zag, font=fit(d, zag, 82, 800, 940), fill='white', anchor='mm')
    ry = [];  y = 500
    for t in stroki:
        f = font(47, 700); sl, cur = [], ''
        for w in t.split():
            if d.textlength((cur + ' ' + w).strip(), font=f) > (720 if nomera else 800): sl.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        sl.append(cur); ry.append((y, sl)); y += 58 * len(sl) + 56
    d.rounded_rectangle((70, 440, W - 70, y - 6), 40, fill='#FFFCF7', outline='#D6B15C', width=6)
    for n, (yy, sl) in enumerate(ry, 1):
        x = 130
        if nomera: d.ellipse((116, yy - 4, 180, yy + 60), fill='#FFD21F'); d.text((148, yy + 28), str(n), font=font(38, 800), fill='#101F3B', anchor='mm'); x = 210
        for k, l in enumerate(sl): d.text((x, yy + 58 * k), l, font=font(47, 700), fill='#101F3B')
    im.alpha_composite(L)
    if adres: t = tablichka(860, adres); im.alpha_composite(t, ((W - t.width) // 2, min(y + 30, 1330)))
    save(im, out)
def vse(foto, nach, dan, nabor='yarkie'):
    import json
    D = json.load(open(dan, encoding='utf-8')); c1, c2, z1, z2 = f"{D['booking']} €", f"{D['nasha']} €", D['zag'], D['podpis']; A = 'kalmykovgroup.com/otel'
    main(foto, nach + '_kv.jpg', c1, c2, z1, z2, nabor)
    im = fon(foto, 1080, 1350); birki(im, c1, c2, nabor, 0, 215); polosa(im, 1000, 350, z1, z2, adres=A); save(im, nach + '_ig.jpg')
    im = fon(foto, 1080, 1920); birki(im, c1, c2, nabor, 0, 390); polosa(im, 1130, 345, z1, z2, adres=A); save(im, nach + '_tt1.jpg')
    list_tt(foto, 'Что входит в цену', D['stroki'], nach + '_tt2.jpg')
    list_tt(foto, 'Как сверить самому', ['Откройте этот отель на двух сайтах', 'Поставьте одинаковые даты и 2 гостей', f"Сравните цену за 1 ночь. Мои цены на {D['proverka']}, они могут измениться"], nach + '_tt3.jpg', A, True)
    im = fon(foto, 1280, 720); birki(im, c1, c2, nabor, 230, 8, .78); polosa(im, 578, 142, z1, z2, 42, 30); save(im, nach + '_tg.jpg')
if __name__ == '__main__': vse(*sys.argv[2:6]) if sys.argv[1] == 'vse' else main(*sys.argv[1:8])
