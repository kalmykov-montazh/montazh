#!/usr/bin/env python3
"""Вставки поверх готового лонга, версия 2 (11.12.2026). python overlay2.py in.mp4 out.mp4 plan.json
plan — список словарей, рисуются по порядку (фото снизу, окошки сверху):
  {"type": "photo", "file": путь, "t": сек, "du": сек}             — своё фото на весь экран, медленный наезд, мягкий вход и выход
  {"type": "card", "png": путь, "t", "du", "x", "y", "anim": "right"|"up"} — окошко сайта / плашка, заезд со вжиком
  {"type": "map", "t", "du", "x", "y", "map": png, "meta": txt, "title": "...", "box": [lat0, lon0, lat1, lon1],
   "pins": [[подпись, lat, lon, секунда появления, "r"|"g"|"y"]]} — мини-карта, точки появляются по словам"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
IN, OUT, PL = sys.argv[1:4]; P = json.load(open(PL)); W, H, FPS = 1920, 1080, 30
R = os.environ.get('REPO', '/home/claude/montazh')
F9 = f'{R}/hf/pustaya2/fonts/montserrat-900.ttf'; F8 = f'{R}/hf/pustaya2/fonts/montserrat-800.ttf'
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def back(x): x = min(1, max(0, x)); c1 = 1.4; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def rgba_np(im): a = np.asarray(im.convert('RGBA')).astype(np.float32); return a[..., :3][..., ::-1].copy(), a[..., 3:] / 255
def blend(fr, c, a, x, y):
    h, w = a.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    aa = a[y0 - y:y1 - y, x0 - x:x1 - x]; cc = c[y0 - y:y1 - y, x0 - x:x1 - x]
    reg = fr[y0:y1, x0:x1].astype(np.float32); fr[y0:y1, x0:x1] = (cc * aa + reg * (1 - aa)).astype(np.uint8)
# ---------- подготовка
for it in P:
    if it['type'] == 'card':
        it['_c'], it['_a'] = rgba_np(Image.open(it['png']))
    elif it['type'] == 'photo':
        im = ImageOps.exif_transpose(Image.open(it['file'])).convert('RGB')
        S = 1.12   # запас под наезд
        if im.width / im.height >= 1.3:
            r = max(W * S / im.width, H * S / im.height); im2 = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
            bg = im2
        else:   # вертикальное фото: размытый фон + фото по центру
            r = W * S / im.width; bgi = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
            bgi = bgi.crop((0, (bgi.height - int(H * S)) // 2, bgi.width, (bgi.height - int(H * S)) // 2 + int(H * S)))
            bgi = Image.eval(bgi, lambda v: int(v * 0.55))
            r2 = H * S * 0.96 / im.height; fg = im.resize((int(im.width * r2), int(im.height * r2)), Image.LANCZOS)
            bgi.paste(fg, ((bgi.width - fg.width) // 2, (bgi.height - fg.height) // 2)); bg = bgi
        it['_img'] = cv2.cvtColor(np.asarray(bg), cv2.COLOR_RGB2BGR)
    elif it['type'] == 'map':
        z, X0, Y0, T = map(int, open(it['meta']).read().split())
        def px(lat, lon):
            n = 2 ** z; x = (lon + 180) / 360 * n; rr = math.radians(lat); y = (1 - math.asinh(math.tan(rr)) / math.pi) / 2 * n
            return (x - X0) * T, (y - Y0) * T
        base = Image.open(it['map']).convert('RGB')
        la0, lo0, la1, lo1 = it['box']; ax, ay = px(la1, lo0); bx, by = px(la0, lo1)
        crop = base.crop((int(ax), int(ay), int(bx), int(by)))
        g = ImageOps.grayscale(crop); g = ImageOps.invert(g); g = ImageOps.autocontrast(g, cutoff=2)
        dark = Image.merge('RGB', [g.point(lambda v: int(v * 0.42 + 8)), g.point(lambda v: int(v * 0.48 + 12)), g.point(lambda v: int(v * 0.62 + 22))])
        MW = 460; MH = int(MW * dark.height / dark.width); MH = min(MH, 360)
        dark = dark.resize((MW, MH), Image.LANCZOS); sx = MW / crop.width; sy = MH / crop.height
        PAD, IN_ = 30, 16; HT = 52
        card = Image.new('RGBA', (MW + 2 * IN_ + 2 * PAD, MH + HT + 2 * IN_ + 2 * PAD + 30), (0, 0, 0, 0))
        d = ImageDraw.Draw(card); cw, ch = card.size
        sh = Image.new('RGBA', card.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((PAD, PAD + 14, cw - PAD, ch - PAD + 14), 26, fill=(0, 0, 0, 150))
        card = Image.alpha_composite(card, sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(card)
        d.rounded_rectangle((PAD, PAD, cw - PAD, ch - PAD), 26, fill=(201, 162, 75, 255)); d.rounded_rectangle((PAD + 4, PAD + 4, cw - PAD - 4, ch - PAD - 4), 23, fill=(13, 15, 22, 255))
        d.text((PAD + IN_, PAD + IN_ + 4), it['title'], font=ImageFont.truetype(F9, 32), fill=(255, 255, 255, 255))
        mx, my = PAD + IN_, PAD + IN_ + HT
        m = Image.new('L', (MW, MH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, MW - 1, MH - 1), 14, fill=255)
        card.paste(dark, (mx, my), m)
        d.text((mx, my + MH + 6), '© участники OpenStreetMap', font=ImageFont.truetype(F8, 15), fill=(150, 150, 160, 255))
        it['_base'] = card
        it['_pins'] = [(lab, mx + (px(la, lo)[0] - ax) * sx, my + (px(la, lo)[1] - ay) * sy, tt, col) for lab, la, lo, tt, col in it['pins']]
        it['_font'] = ImageFont.truetype(F9, 22)
COL = {'r': (235, 70, 60, 255), 'g': (60, 200, 110, 255), 'y': (255, 204, 0, 255)}
def map_frame(it, T):
    im = it['_base'].copy(); d = ImageDraw.Draw(im)
    for lab, x, y, tt, col in it['_pins']:
        dt = T - tt
        if dt < 0: continue
        s = back(dt / 0.35); r = 11 * s
        d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(255, 255, 255, 230)); d.ellipse((x - r, y - r, x + r, y + r), fill=COL[col])
        if dt > 0.15:
            f = it['_font']; tw = d.textlength(lab, font=f); lx = min(max(x - tw / 2 - 10, 50), im.width - 50 - tw - 20); ly = y - 50
            d.rounded_rectangle((lx, ly, lx + tw + 20, ly + 34), 10, fill=(255, 255, 255, 240)); d.text((lx + 10, ly + 4), lab, font=f, fill=(15, 15, 20, 255))
    return rgba_np(im)
# ---------- проход по кадрам
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '19', '-pix_fmt', 'yuv420p', 'v_only.mp4'], stdin=subprocess.PIPE)
k = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    T = k / FPS; k += 1
    act = [it for it in P if it['t'] <= T < it['t'] + it['du']]
    if not act: enc.stdin.write(b); continue
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    for it in act:
        d = T - it['t']; du = it['du']
        if it['type'] == 'photo':
            img = it['_img']; ih, iw = img.shape[:2]; u = d / du
            cw = min(iw, ih * 16 / 9) / (1.0 + 0.08 * u); ch = cw * 9 / 16
            cx, cy = iw / 2 + (iw - cw) * 0.4 * (u - 0.5), ih / 2
            x0, y0 = cx - cw / 2, cy - ch / 2
            M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]]); ph = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
            a = min(1, d / 0.25, (du - d) / 0.25)
            fr = (ph.astype(np.float32) * a + fr.astype(np.float32) * (1 - a)).astype(np.uint8)
        else:
            if it['type'] == 'card': c, a = it['_c'], it['_a']
            else: c, a = map_frame(it, T)
            bx, by = it.get('x', 1350), it.get('y', 140); x, y = bx, by
            if it.get('anim', 'right') == 'right':
                if d < 0.45: x = int(W + (bx - W) * back(d / 0.45))
                elif d > du - 0.35: x = int(bx + (W - bx) * eo((d - du + 0.35) / 0.35))
            else:
                if d < 0.45: y = int(H + (by - H) * back(d / 0.45))
                elif d > du - 0.3: y = int(by + (H - by) * eo((d - du + 0.3) / 0.3))
            blend(fr, c, a, x, y)
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
WH = R + '/hf/pustaya2/snd/whoosh.wav'
args = ['ffmpeg', '-v', 'error', '-y', '-i', 'v_only.mp4', '-i', IN]; fc = []; mix = ['[1:a]']; n = 0
for it in P:
    if it['type'] == 'photo': continue
    args += ['-i', WH]; ms = int(max(0, it['t'] - 0.05) * 1000)
    fc.append(f'[{n + 2}:a]volume=0.5,adelay={ms}|{ms},apad[w{n}]'); mix.append(f'[w{n}]'); n += 1
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0[a]')
args += ['-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT]
subprocess.run(args, check=True); print('готово', k, 'кадров')
