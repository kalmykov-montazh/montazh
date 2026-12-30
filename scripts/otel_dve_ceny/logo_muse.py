#!/usr/bin/env python3
"""29.12.2026 (Евгений 03:45): картинки для TikTok и Instagram целиком рисует Мус, от Claude только логотип.
Мус оставляет пустые чёрные таблички, программа сама их находит и кладёт логотип с адресом, с тем же наклоном.
python3 logo_muse.py вход.png выход.jpg [ширина высота]   (TikTok 1080 1920, Instagram 1080 1350)
Высокая табличка на жёлтой бирке → адрес в 2 строки, KALMYKOV / GROUP.COM; широкая внизу → kalmykovgroup.com/otel в одну.
30.12.2026: узкую табличку на бирке программа не берёт, в сетке Instagram адрес на ней не читается. Просить Мус сделать выше"""
import sys
import cv2, numpy as np
from PIL import Image, ImageDraw
from kartinka import fit, zoloto, tablichka2, H as TUT
def tablichki(im):
    a = np.asarray(im.convert('RGB')).astype(int); m = ((a.max(2) < 48) & (a.max(2) - a.min(2) < 20)).astype('uint8') * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), 'uint8')); r = []
    for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
        (x, y), (w, h), u = cv2.minAreaRect(c)
        if w < h: w, h, u = h, w, u - 90
        u = (u + 90) % 180 - 90   # надпись не вверх ногами
        if h and w > im.width * .22 and 1.6 < w / h < 9 and cv2.contourArea(c) / (w * h) > .85: r.append((x, y, w, h, u))
    return sorted(r, key=lambda t: t[1])
def nadpis(w, h, adres):
    K = 3; W, H = round(w * K), round(h * K); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ik = round(min(H * .74, W * .17)); f = fit(d, adres, round(H * .5), 700, W * .92 - ik - H * .16); tw = d.textlength(adres, font=f); x = (W - ik - H * .16 - tw) / 2
    L.alpha_composite(Image.open(TUT + '/../../sait/icon-512.png').convert('RGBA').resize((ik, ik), Image.LANCZOS), (round(x), (H - ik) // 2))
    M = Image.new('L', (W, H), 0); ImageDraw.Draw(M).text((x + ik + H * .16, H / 2), adres, font=f, fill=255, anchor='lm')
    L.paste(zoloto((W, H)), (0, 0), M); return L
def main(vhod, vyhod, w=1080, h=1920):
    im = Image.open(vhod).convert('RGBA'); t = tablichki(im)
    if not t: raise SystemExit('СТОП: чёрная табличка не найдена, смотреть глазами')
    for x, y, tw, th, u in t:
        niz = y > im.height * .62
        if not niz and tw / th > 3: raise SystemExit(f'СТОП: табличка на бирке узкая ({tw / th:.1f} к 1), адрес не прочитают. Попросить Мус: высота таблички почти половина её ширины')
        if not niz and tw < im.width * .32: raise SystemExit('СТОП: табличка на бирке мелкая. Попросить Мус: жёлтая бирка крупнее, табличка почти во всю её ширину')
        L = nadpis(tw, th, 'kalmykovgroup.com/otel') if niz else tablichka2(tw, th).resize((round(tw) * 3, round(th) * 3), Image.LANCZOS)
        L = L.rotate(-u, Image.BICUBIC, expand=True); L = L.resize((L.width // 3, L.height // 3), Image.LANCZOS); im.alpha_composite(L, (round(x - L.width / 2), round(y - L.height / 2)))
    im.convert('RGB').resize((int(w), int(h)), Image.LANCZOS).save(vyhod, quality=93); print(vyhod, 'табличек:', len(t))
if __name__ == '__main__': main(*sys.argv[1:])
