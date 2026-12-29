#!/usr/bin/env python3
"""Картинка поста «один отель, две цены»: живое фото города + две бирки Muse + цены. 29.12.2026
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
def birka(png, name, cena, cn, cc, shir, ugol):
    b = Image.open(os.path.join(H, png)).convert('RGBA'); k = shir / b.width; b = b.resize((shir, round(b.height * k)), Image.LANCZOS)
    d = ImageDraw.Draw(b); cx = b.width * .497; mx = b.width * .80
    d.text((cx, b.height * .49), name, font=fit(d, name, round(shir * .115), 600, mx), fill=cn, anchor='mm')
    d.text((cx, b.height * .72), cena, font=fit(d, cena, round(shir * .30), 800, mx), fill=cc, anchor='mm')
    return b.rotate(ugol, Image.BICUBIC, expand=True)
# наборы бирок: (файл, цвет имени, цвет цены) для Booking и для нас. Набор по умолчанию «yarkie» (Евгений 29.12.2026: «цвета поярче»)
NABORY = {'yarkie': (('birka_krasnaya.png', '#FFF3C4', '#FFFFFF'), ('birka_zheltaya.png', '#3A2E00', '#101F3B')),
          'spokoynye': (('birka_sinyaya.png', '#EBD9A6', '#FFFFFF'), ('birka_kremovaya.png', '#5A4A22', '#101F3B'))}
def main(foto, out, c1, c2, z1, z2, nabor='yarkie'):
    n1, n2 = NABORY[nabor]
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(foto)).convert('RGB'), (S, S), Image.LANCZOS).convert('RGBA')
    for b, xy in ((birka(n1[0], 'Booking', c1, n1[1], n1[2], 455, 4), (40, 150)),
                  (birka(n2[0], 'kalmykovgroup.com', c2, n2[1], n2[2], 500, -4), (520, 196))):
        sh = Image.new('RGBA', b.size, (0, 0, 0, 0)); sh.putalpha(b.getchannel('A').point(lambda v: v * .55)); L = Image.new('RGBA', im.size, (0, 0, 0, 0))
        L.paste(sh, (xy[0] + 10, xy[1] + 20)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(b, xy)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); d.rectangle((0, 868, S, S), fill=(16, 31, 59, 235)); d.rectangle((0, 868, S, 873), fill='#D6B15C')
    d.text((S / 2, 940), z1, font=fit(d, z1, 54, 700, 1000), fill='white', anchor='mm'); d.text((S / 2, 1015), z2, font=fit(d, z2, 40, 500, 1000), fill='#F3E7C8', anchor='mm')
    im.alpha_composite(L); im.convert('RGB').save(out, quality=94)
if __name__ == '__main__': main(*sys.argv[1:8])
