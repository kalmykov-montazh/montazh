#!/usr/bin/env python3
"""Окошко сайта для лонга (11.12.2026): вертикальная карточка 500 px — значок KG и адрес сайта, скрин, текст, жёлтая плашка.
python card.py скрин.png "Текст" out.png [crop: x0,y0,x1,y1 в долях]"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
R = os.environ.get('REPO', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
img, text, out = sys.argv[1:4]; crop = [float(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
F9 = f'{R}/hf/pustaya2/fonts/montserrat-900.ttf'; F8 = f'{R}/hf/pustaya2/fonts/montserrat-800.ttf'
W = 500; PAD = 30; IN = 20; GOLD = (201, 162, 75, 255); YEL = (255, 204, 0, 255)
f_t = ImageFont.truetype(F9, 31); f_s = ImageFont.truetype(F8, 25); f_p = ImageFont.truetype(F9, 26)
tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
def wrap(s, f, w):
    L, c = [], ''
    for x in s.split():
        if c and tmp.textlength(c + ' ' + x, font=f) > w: L.append(c); c = x
        else: c = (c + ' ' + x).strip()
    return L + [c]
lines = wrap(text.replace(' €', ' €'), f_t, W - 2 * IN)
sc = Image.open(img).convert('RGBA')
if crop: sc = sc.crop((int(crop[0] * sc.width), int(crop[1] * sc.height), int(crop[2] * sc.width), int(crop[3] * sc.height)))
iw = W - 2 * IN; ih = 190
r = min(iw / sc.width, ih / sc.height); sc = sc.resize((int(sc.width * r), int(sc.height * r)), Image.LANCZOS)
pad_ = Image.new('RGBA', (iw, ih), (238, 241, 246, 255)); pad_.alpha_composite(sc, ((iw - sc.width) // 2, (ih - sc.height) // 2)); sc = pad_   # скрин целиком
H = IN + 44 + 12 + ih + 18 + len(lines) * 38 + 14 + 48 + IN
card = Image.new('RGBA', (W + 2 * PAD, H + 2 * PAD), (0, 0, 0, 0))
sh = Image.new('RGBA', card.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((PAD, PAD + 14, PAD + W, PAD + H + 14), 28, fill=(0, 0, 0, 150))
card = Image.alpha_composite(card, sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(card)
d.rounded_rectangle((PAD, PAD, PAD + W, PAD + H), 28, fill=GOLD); d.rounded_rectangle((PAD + 4, PAD + 4, PAD + W - 4, PAD + H - 4), 25, fill=(13, 15, 22, 255))
x0, y = PAD + IN, PAD + IN
kg = Image.open(f'{R}/hf/kg.png').convert('RGBA').resize((44, 44), Image.LANCZOS); card.paste(kg, (x0, y), kg)
d.text((x0 + 56, y + 8), 'kalmykovgroup.com', font=f_s, fill=GOLD); y += 44 + 12
m = Image.new('L', (iw, ih), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, iw - 1, ih - 1), 16, fill=255)
bgi = Image.new('RGBA', (iw, ih), (238, 241, 246, 255)); bgi.alpha_composite(sc); card.paste(bgi, (x0, y), m); y += ih + 18
for ln in lines: d.text((x0, y), ln, font=f_t, fill=(255, 255, 255, 255)); y += 38
y += 14; pt = 'Ссылка в описании'; pw = int(tmp.textlength(pt, font=f_p)) + 40
d.rounded_rectangle((x0, y, x0 + pw, y + 50), 25, fill=YEL); d.text((x0 + 20, y + 9), pt, font=f_p, fill=(15, 15, 15, 255))
card.save(out); print(out, card.size)
