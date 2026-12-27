import os
# Склейка нового формата (17.12.2026): хук из картинок GPT на весь экран, тело с лицом,
# вставки по теме, один стиль субтитров, окошко сайта в песочном стиле, концовка с логотипом KG.
import json, subprocess, sys, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
CFG = json.load(open(sys.argv[1]))
FONT9 = "/home/claude/repo/fonts/montserrat-900.ttf"
FONT8 = "/home/claude/repo/fonts/montserrat-800.ttf"
GOLD = (214, 177, 92)
NAVY = (20, 38, 63)
SAND1, SAND2 = (251, 247, 239), (243, 234, 216)

def font(p, s): return ImageFont.truetype(p, s)

def cover(img, w=W, h=H):
    ih, iw = img.shape[:2]; s = max(w / iw, h / ih) * 1.08
    return cv2.resize(img, (int(iw * s) + 2, int(ih * s) + 2), interpolation=cv2.INTER_AREA)

def kenburns(big, p, dx=0.0):
    # p 0..1: масштаб 1.00 -> 1.07 от уже увеличенного кадра, лёгкий сдвиг
    bh, bw = big.shape[:2]
    z = 1.0 + 0.07 * p
    cw = bw / z; ch = cw * H / W
    if ch > bh: ch = bh; cw = ch * W / H
    cx = bw / 2 + dx * (bw - cw) / 2 * (p - 0.5) * 2
    cy = bh / 2
    x0 = int(max(0, min(bw - cw, cx - cw / 2))); y0 = int(max(0, min(bh - ch, cy - ch / 2)))
    crop = big[y0:y0 + int(ch), x0:x0 + int(cw)]
    return cv2.resize(crop, (W, H), interpolation=cv2.INTER_LINEAR)

def rgba_from_pil(im):
    a = np.array(im)  # RGBA
    bgr = a[:, :, [2, 1, 0]].astype(np.float32); al = a[:, :, 3:4].astype(np.float32) / 255.0
    return bgr, al

def blit(frame, layer, x, y, alpha_mul=1.0):
    bgr, al = layer
    h, w = al.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    sb = bgr[y0 - y:y1 - y, x0 - x:x1 - x]; sa = al[y0 - y:y1 - y, x0 - x:x1 - x] * alpha_mul
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (roi * (1 - sa) + sb * sa).astype(np.uint8)

def text_layer(lines, pad=30):
    # lines: [(text_parts=[(str,color)], font, stroke)] -> RGBA PIL, centered lines
    tmp = Image.new("RGBA", (10, 10)); d = ImageDraw.Draw(tmp)
    sizes = []
    for parts, f, st, sh in lines:
        wsum = sum(d.textlength(t, font=f) for t, c in parts); asc, desc = f.getmetrics()
        sizes.append((wsum, asc + desc))
    w = int(max(s[0] for s in sizes)) + pad * 2; h = int(sum(s[1] for s in sizes) * 1.05) + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow); d = ImageDraw.Draw(im)
    y = pad
    for (parts, f, st, sh), (lw, lh) in zip(lines, sizes):
        x = (w - lw) / 2
        for t, c in parts:
            if sh: ds.text((x + 4, y + 6), t, font=f, fill=(0, 0, 0, 170))
            d.text((x, y), t, font=f, fill=c + (255,), stroke_width=st, stroke_fill=(10, 10, 12, 255))
            x += d.textlength(t, font=f)
        y += int(lh * 1.05)
    if any(l[3] for l in lines):
        shadow = shadow.filter(ImageFilter.GaussianBlur(8)); shadow.alpha_composite(im); im = shadow
    return im


import random
def face_box(path):
    det=cv2.FaceDetectorYN.create('/home/claude/tools/yunet.onnx','',(W//2,H//2),0.7)
    D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path]).decode())
    bs=[]
    for k in range(9):
        t=D*(0.05+0.9*k/8)
        raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',path,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
        if len(raw)!=W*H*3: continue
        fr=cv2.resize(np.frombuffer(raw,np.uint8).reshape(H,W,3),(W//2,H//2))
        _,f=det.detect(fr)
        if f is not None and len(f): b=max(f,key=lambda r:r[2]*r[3])[:4]*2; bs.append(b)
    if not bs: return None
    x,y,w,h=np.median(np.array(bs),0); return [int(x),int(y),int(w),int(h)]

def okna_po_vremeni(path):
    """19.12.2026 (Евгений): запись двух камер с маленьким окошком оставляем как снята. По 2 кадра в секунду ищем лицо; маленькое лицо справа = окошко. Возвращает [(t, верх, низ окошка) или (t, None, None)]"""
    det=cv2.FaceDetectorYN.create('/home/claude/tools/yunet.onnx','',(W//2,H//2),0.6)
    p=subprocess.Popen(['ffmpeg','-v','error','-i',path,'-vf',f'fps=2,scale={W//2}:{H//2}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); R=[]; i=0
    while True:
        raw=p.stdout.read(W//2*(H//2)*3)
        if len(raw)<W//2*(H//2)*3: break
        _,f=det.detect(np.frombuffer(raw,np.uint8).reshape(H//2,W//2,3).copy())
        if f is not None and len(f):
            x,y,w,h=[float(q)*2 for q in max(f,key=lambda r:r[2]*r[3])[:4]]
            if w<230 and x+w/2>W*0.68 and x+w<1040: R.append((i/2,63,627) if y+h/2<640 else (i/2,678,1242))
            elif w>=230: R.append((i/2,None,None))
        i+=1
    return R
def pod_oknom(pc, okn):
    """куда поставить карточку, чтобы не задеть окошко: окошко вверху — сразу под ним, окошко ниже — над ним"""
    up,dn=okn; room=(1345-dn-30) if up<300 else (up-45-20); k=min(1.0,room/pc.height,1010/pc.width)
    if k<1: pc=pc.resize((int(pc.width*k),int(pc.height*k)),Image.LANCZOS)
    return pc,(W-pc.width)//2,(dn+30 if up<300 else max(30,(up-pc.height)//2-10))

def rough_bar(w,h,col,seed=0):
    rnd=random.Random(seed); im=Image.new('RGBA',(w+60,h+40),(0,0,0,0)); d=ImageDraw.Draw(im)
    pts=[]
    for i in range(0,w+1,18): pts.append((30+i,20+rnd.randint(-6,6)))
    pts.append((30+w+rnd.randint(8,22),20+h//2))
    for i in range(w,-1,-18): pts.append((30+i,20+h+rnd.randint(-6,6)))
    pts.append((30-rnd.randint(8,22),20+h//2))
    d.polygon(pts,fill=col+(255,))
    for k in range(5):
        yy=20+rnd.randint(4,h-4); x0=30+rnd.randint(-10,w//3); d.line((x0,yy,x0+rnd.randint(w//4,w//2),yy+rnd.randint(-2,2)),fill=tuple(min(255,c+25) for c in col)+(160,),width=rnd.randint(2,5))
    return im

BARS=[((214,40,40),(255,255,255)),((250,204,21),(18,24,40)),((29,78,216),(255,255,255))]
def stroke_block(lines,maxw=1000,size=78,seed=1):
    outs=[]
    for i,t in enumerate(lines):
        bg,fg=BARS[i%3]; sz=size if i==0 else int(size*0.82)
        f=font(FONT9,sz); tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
        while tmp.textlength(t,font=f)>maxw-80 and sz>34: sz-=3; f=font(FONT9,sz)
        tw=int(tmp.textlength(t,font=f)); asc,desc=f.getmetrics(); th=asc+desc
        bar=rough_bar(tw+50,th+14,bg,seed+i); d=ImageDraw.Draw(bar)
        d.text((30+25,20+4),t,font=f,fill=fg+(255,))
        bar=bar.rotate([-3,2,-2][i%3],resample=Image.BICUBIC,expand=True); outs.append(bar)
    Wd=max(o.width for o in outs); Hd=sum(o.height for o in outs)-18*(len(outs)-1)
    im=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); y=0
    for i,o in enumerate(outs): im.alpha_composite(o,((Wd-o.width)//2+[ -10,12,-4][i%3]+10 if Wd-o.width>40 else (Wd-o.width)//2,y)); y+=o.height-18
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.paste((0,0,0,120),(0,0),im.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(10))
    out=Image.new('RGBA',(im.width+20,im.height+20),(0,0,0,0)); out.alpha_composite(sh,(14,16)); out.alpha_composite(im,(4,4)); return out

def rounded(img,r=36):
    h,w=img.shape[:2]; m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    a=np.array(m)[:,:,None].astype(np.float32)/255; return img,a

def photo_card(img_bgr, w, ang, border=14):
    im = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)); h = int(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
    card = Image.new('RGBA', (w + 2 * border, h + 2 * border), (255, 255, 255, 255)); card.paste(im, (border, border))
    m = Image.new('L', card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 16, fill=255); card.putalpha(m)
    pad = 40; out = Image.new('RGBA', (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 140), (pad + 8, pad + 14), m); sh = sh.filter(ImageFilter.GaussianBlur(14))
    out.alpha_composite(sh); out.alpha_composite(card, (pad, pad))
    return out.rotate(ang, resample=Image.BICUBIC, expand=True)


def _ov(a, b):
    return not (a[0] + a[2] <= b[0] or b[0] + b[2] <= a[0] or a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1])
def _do43(img):
    ih, iw = img.shape[:2]
    if iw / ih < 1.25: nh = int(iw / 1.333); y0 = max(0, (ih - nh) // 2); img = img[y0:y0 + nh]
    return img
def place_card(img, ang, idx, FB):
    ih, iw = img.shape[:2]
    if iw / ih < 1.25:  # вертикальную картинку обрезаем до 4:3, иначе над головой она слишком мелкая
        nh = int(iw / 1.333); y0 = max(0, (ih - nh) // 2); img = img[y0:y0 + nh]; ih = nh
    ar = iw / ih
    if FB is None:
        cw = int(min(760, 620 * ar)); pc = photo_card(img, cw, ang); return pc, (W - pc.width) // 2, 110
    fx, fy, fw, fh = FB; fz = (fx - fw * 0.12, fy - fh * 0.45, fw * 1.24, fh * 1.75)  # лицо + лоб/волосы и подбородок
    zones = []
    top = fy - fh * 0.45 - 40
    if top > 300: zones.append(('над', 60, 0, W - 120, top + 10))
    zones.append(('лево', 30, 140, fz[0] - 50, 900))
    zones.append(('право', fz[0] + fz[2] + 20, 140, W - (fz[0] + fz[2] + 20) - 30, 900))
    best = None
    for nm, zx, zy, zw, zh in zones:
        if zw < 260 or zh < 260: continue
        cw = int(min(760, zw - 90, (zh - 78) * ar))
        if cw < 270: continue
        while cw >= 270:  # не влезла — уменьшаем, пока не встанет (18.12.2026)
            pc = photo_card(img, cw, ang)
            x = int(zx + (zw - pc.width) / 2); y = int(zy + max(0, (zh - pc.height) / 2)) if nm == 'над' else int(zy)
            x = max(0, min(W - pc.width, x)); y = max(0, y)
            if not _ov((x + 40, y + 40, pc.width - 80, pc.height - 80), fz): break
            cw -= 30
        else: continue
        if best is None or pc.width * pc.height > best[0]: best = (pc.width * pc.height, pc, x, y, nm)
    if best is None:
        print('карточка: места нет, пропуск'); return None, 0, 0
    print('карточка', best[4], best[1].size, (best[2], best[3])); return best[1], best[2], best[3]

def strict_title(lines):
    def parts(t):
        out=[]
        for w in t.split(' '):
            col=(255,214,0) if re.search(r'\d',w) or w in ('€',) else (255,255,255)
            out.append((w+' ',col))
        out[-1]=(out[-1][0].rstrip(),out[-1][1]); return out
    sz=[90,76]
    while True:
        im=text_layer([(parts(t),font(FONT9,sz[0] if i==0 else sz[1]),6,True) for i,t in enumerate(lines)],pad=30)
        if im.width<=W-40 or sz[1]<36: return im
        sz=[sz[0]-4,sz[1]-3]

KEY = set(CFG.get("key", []))
def sub_chunks(words):
    ch = []; cur = []
    for x in words:
        cur.append(x)
        txt = " ".join(c["w"] for c in cur)
        if len(cur) >= 3 or len(txt) > 15 or re.search(r"[.,?!]$", x["w"]):
            ch.append(cur); cur = []
    if cur: ch.append(cur)
    out = []
    for i, c in enumerate(ch):
        s = c[0]["s"]; e = ch[i + 1][0]["s"] if i + 1 < len(ch) and ch[i + 1][0]["s"] - c[-1]["e"] < 0.6 else c[-1]["e"] + 0.15
        out.append((s, e, c))
    return out

F_SUB = font(FONT9, 74)
def sub_layer(c):
    parts = []
    global F_SUB
    for i, x in enumerate(c):
        w = x["w"].strip(".,?!«»").replace("ё", "ё")
        col = GOLD if w.lower() in KEY or re.match(r"^\d", w) else (255, 255, 255)
        parts.append((w.upper() + (" " if i < len(c) - 1 else ""), col))
    sz = 74
    while True:
        f = font(FONT9, sz); im = text_layer([(parts, f, 7, True)], pad=24)
        if im.width <= 1010 or sz <= 50: break
        sz -= 4
    return rgba_from_pil(im)

def sand_bg():
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(SAND1[::-1], np.float32); b = np.array(SAND2[::-1], np.float32)
    bg = (a * (1 - y) + b * y) * np.ones((1, W, 1), np.float32)
    # мягкое золотое свечение сверху
    yy, xx = np.mgrid[0:H, 0:W]; g = np.exp(-(((xx - W / 2) / 700) ** 2 + ((yy - 520) / 520) ** 2))[:, :, None]
    bg = bg * (1 - 0.18 * g) + np.array([150, 205, 235], np.float32) * 0.18 * g
    return bg.clip(0, 255).astype(np.uint8)

def load_img(p):
    im = cv2.imread(p); return cover(im)

import kartochki
def huk_karta(im, lines):  # ХУК БЕЗ ЛИЦА: крупная чёрно-золотая карточка, фото сверху, под ним большой заголовок (Евгений 22.12.2026 23:59: «вот такую большую будем вставлять»). Рекламной кнопки в хуке нет
    P = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); lines = [l for l in lines if l.strip()]
    def kr(w, h):
        z = max(w / P.width, h / P.height); q = P.resize((int(np.ceil(P.width * z)), int(np.ceil(P.height * z))), Image.LANCZOS); x, y = (q.width - w) // 2, int((q.height - h) * 0.42); return q.crop((x, y, x + w, y + h))
    bg = Image.eval(kr(W, H).filter(ImageFilter.GaussianBlur(24)), lambda v: int(v * 0.5)).convert('RGBA'); X, Y, w, h, ph = 35, 150, 1010, 1190, 690
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((X + 4, Y + 16, X + w - 4, Y + h + 20), 50, fill=(0, 0, 0, 170)); bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    c = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle((3, 3, w * 2 - 4, h * 2 - 4), 100, fill=(0, 0, 0, 255), outline=(203, 158, 60, 255), width=11); c = c.resize((w, h), Image.LANCZOS)
    m = Image.new('L', ((w - 76) * 2, ph * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, (w - 76) * 2 - 1, ph * 2 - 1), 76, fill=255); c.paste(kr(w - 76, ph), (38, 38), m.resize((w - 76, ph), Image.LANCZOS))
    ImageDraw.Draw(c).rounded_rectangle((38, 38, w - 39, 37 + ph), 38, outline=(222, 196, 150, 255), width=3)
    d = ImageDraw.Draw(c); room = h - ph - 38 - 50; s0 = 104
    while True:
        F_ = [ImageFont.truetype(kartochki.M9, s0 if i == 0 else int(s0 * 0.84)) for i in range(len(lines))]; hs = [f.size * 1.16 for f in F_]
        if max(d.textlength(l, font=f) for l, f in zip(lines, F_)) <= w - 90 and sum(hs) <= room: break
        s0 -= 2
    y = 38 + ph + 22 + (room - sum(hs)) / 2; cif = any(re.search(r'\d', l) for l in lines)
    for i, (l, f) in enumerate(zip(lines, F_)):
        ws = l.split(' '); x = (w - d.textlength(l, font=f)) / 2
        for q in ws:
            zh = bool(re.search(r'\d', q)) or '€' in q or (not cif and i == len(lines) - 1); d.text((x, y + hs[i] / 2), q, font=f, fill=(255, 210, 25, 255) if zh else (255, 255, 255, 255), anchor='lm'); x += d.textlength(q + ' ', font=f)
        y += hs[i]
    bg.alpha_composite(c, (X, Y)); print('хук: крупная карточка'); return cv2.cvtColor(np.array(bg.convert('RGB')), cv2.COLOR_RGB2BGR)
SKR_NIZ = [365]  # до какой высоты можно ставить карточку над головой, считает main по лицу
def skrin_kadr(k, p):  # скрин сайта во весь кадр: песочный фон, тень, медленное приближение, золотая рамка на нужной строке (22.12.2026)
    q = k[4:].split('|'); key = ('skr', q[0], k)
    if key not in skrin_kadr.C:
        im = cv2.imread(f'/home/claude/bank/skr/{q[0]}.png'); assert im is not None, q[0]
        # ПРАВИЛО ЕВГЕНИЯ 22.12.2026 23:45, ГЛАВНЕЕ: скрин НАД ГОЛОВОЙ, лицо не убирать. Во весь кадр только с пометкой full, не больше раза за ролик
        rez = q[3] if len(q) > 3 else ''; full = rez == 'full' or SKR_NIZ[0] < 250; av = SKR_NIZ[0] - 40
        if rez == 'full': print('во весь кадр:', q[0])
        if not full:
            h, w = im.shape[:2]; z = 1000 / w
            if len(q) > 1 and q[1]:
                a = [float(v) for v in q[1].split(',')]; cv2.rectangle(im, (int(a[0] * w), int(a[1] * h)), (int(a[2] * w), int(a[3] * h)), (40, 170, 235), 7, cv2.LINE_AA)
            if rez: a = [float(v) for v in rez.split(',')]; im = im[int(a[1] * h):int(a[3] * h), int(a[0] * w):int(a[2] * w)]
            elif h * z > av * 1.3:  # высокий скрин: вырезаем окно вокруг рамки, без рамки — верх
                hh = int(av * 1.12 / z); c_ = (float(q[1].split(',')[1]) + float(q[1].split(',')[3])) / 2 * h if q[1:2] and q[1] else 0; y0 = int(min(max(0, c_ - hh / 2), h - hh)); im = im[y0:y0 + hh]
            h, w = im.shape[:2]; z = min(1000 / w, av / h); im = cv2.resize(im, (int(w * z), int(h * z)), interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); h, w = im.shape[:2]
            pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
            if len(q) > 2 and q[2]:
                f_ = ImageFont.truetype(kartochki.M8, 27); dd_ = ImageDraw.Draw(pil); tw_ = dd_.textlength(q[2], font=f_); dd_.rounded_rectangle((w - tw_ - 44, h - 52, w - 14, h - 12), 16, fill=(12, 12, 12, 255)); dd_.text((w - tw_ / 2 - 29, h - 33), q[2], font=f_, fill=(244, 196, 72), anchor='mm')
            m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 46, fill=255); pil.putalpha(m.resize((w, h), Image.LANCZOS))
            o = Image.new('RGBA', (W, h + 60), (0, 0, 0, 0)); d_ = ImageDraw.Draw(o); x0 = (W - w) // 2; d_.rounded_rectangle((x0 + 2, 24, x0 + w - 2, h + 38), 24, fill=(0, 0, 0, 140)); o = o.filter(ImageFilter.GaussianBlur(10)); o.alpha_composite(pil, (x0, 15)); ImageDraw.Draw(o).rounded_rectangle((x0, 15, x0 + w - 1, 15 + h - 1), 23, outline=(214, 170, 84, 255), width=5)
            skrin_kadr.C[key] = ('polosa', rgba_from_pil(o), 40 + max(0, (av - h) // 2) - 15); return skrin_kadr.C[key]
        h, w = im.shape[:2]; z = min(1000 / w, 1080 / h); im = cv2.resize(im, (int(w * z), int(h * z)), interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); h, w = im.shape[:2]
        if len(q) > 1 and q[1]:
            a = [float(v) for v in q[1].split(',')]; cv2.rectangle(im, (int(a[0] * w), int(a[1] * h)), (int(a[2] * w), int(a[3] * h)), (40, 170, 235), 7, cv2.LINE_AA)
        if h <= 335:  # низкий скрин: карточкой над головой, лицо остаётся в кадре
            pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA'); m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 44, fill=255); pil.putalpha(m.resize((w, h), Image.LANCZOS))
            o = Image.new('RGBA', (W, h + 60), (0, 0, 0, 0)); d_ = ImageDraw.Draw(o); x0 = (W - w) // 2; d_.rounded_rectangle((x0 + 2, 22, x0 + w - 2, h + 40), 24, fill=(0, 0, 0, 130)); o = o.filter(ImageFilter.GaussianBlur(9)); o.alpha_composite(pil, (x0, 15)); ImageDraw.Draw(o).rounded_rectangle((x0, 15, x0 + w - 1, 15 + h - 1), 22, outline=(214, 170, 84, 255), width=5)
            skrin_kadr.C[key] = ('polosa', rgba_from_pil(o), 330 - h // 2)
        else:
            bg = np.full((H, W, 3), (222, 236, 244), np.uint8); x, y = (W - w) // 2, 190 + (1080 - h) // 2
            sh = np.zeros((H, W), np.uint8); cv2.rectangle(sh, (x + 6, y + 18), (x + w - 6, y + h + 18), 255, -1); sh = cv2.GaussianBlur(sh, (0, 0), 22)
            bg = (bg * (1 - 0.32 * (sh[:, :, None] / 255))).astype(np.uint8)
            m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255); m = np.array(m)[:, :, None] / 255
            bg[y:y + h, x:x + w] = (bg[y:y + h, x:x + w] * (1 - m) + im * m).astype(np.uint8)
            if len(q) > 2 and q[2]:  # мелкая подпись под скрином: «цены на 22.12.2026»
                pb = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB)); ImageDraw.Draw(pb).text((W / 2, y + h + 46), q[2], font=ImageFont.truetype(kartochki.M8, 32), fill=(120, 108, 90), anchor='mm'); bg = cv2.cvtColor(np.array(pb), cv2.COLOR_RGB2BGR)
            skrin_kadr.C[key] = bg
    if isinstance(skrin_kadr.C[key], tuple): return skrin_kadr.C[key]
    s = 1.0 + 0.035 * p
    return cv2.warpAffine(skrin_kadr.C[key], cv2.getRotationMatrix2D((W / 2, 730), 0, s), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
skrin_kadr.C = {}
def main():
    words = json.load(open(CFG["words"]))
    import subs_mix
    PHT = subs_mix.timed(words, KEY)
    MIXY = [1420, 1380, 1460, 1400]
    lay_cache = {}
    sub_cache = {}
    imgs = {k: load_img(v) for k, v in CFG["images"].items()}
    imgs_raw = {k: cv2.imread(v) for k, v in CFG["images"].items()}
    logo = Image.open(CFG["logo"]).convert("RGBA")
    logo_s = rgba_from_pil(logo.resize((96, 96), Image.LANCZOS))
    FB = None if CFG.get('bez_lica') else face_box(CFG['body']); print('лицо',FB)  # bez_lica 1 — в кадре улица, случайные прохожие не «лицо» (27.12.2026)
    OKN = [] if CFG.get('bez_lica') or CFG.get('obshiy_plan') else okna_po_vremeni(CFG['body']); OKN = OKN if sum(1 for q in OKN if q[1]) >= 4 else []
    if OKN:
        print('ОКОШКО на', sum(1 for q in OKN if q[1]) / 2, 'с из', len(OKN) / 2)
        bsm = [q for q in OKN if q[1] is None]
    def okno(t0, t1=None):  # окошко на экране в это время (время готового ролика)?
        if not OKN: return None
        t0 -= CFG['body_start']; t1 = t0 if t1 is None else t1 - CFG['body_start']
        z = [q for q in OKN if t0 - 0.3 <= q[0] <= t1 + 0.3] or [min(OKN, key=lambda q: abs(q[0] - (t0 + t1) / 2))]
        z = [q for q in z if q[1]]
        return (z[0][1], z[0][2]) if z else None
    BIG = FB is not None and FB[2] > 220
    SKR_NIZ[0] = 0 if OKN else int(FB[1] - FB[3] * 0.24 - 22) if FB else 365; print('скрины над головой: до y', SKR_NIZ[0])  # макушка по снимкам на 0,2 высоты лица выше рамки лица
    FACE_END = bool(CFG.get('face_end'))
    T_BODY0, T_END0, T_TOTAL = CFG["body_start"], CFG["end_start"], CFG["total"]
    # хук: заголовок
    hl = strict_title([''.join(CFG['hook_title']).strip()]+CFG['hook_sub'])
    hook_title = rgba_from_pil(hl)
    # градиенты затемнения
    grad = np.zeros((H, W, 1), np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    grad_top = np.clip(1 - yy / 0.36, 0, 1) * 0.55
    grad_bot = np.clip((yy - 0.6) / 0.4, 0, 1) * 0.6
    gmul = (1 - np.maximum(grad_top, grad_bot)).astype(np.float32)
    # окошко сайта
    S = CFG["sait"]
    card = Image.new("RGBA", (940, 250), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
    dc.rounded_rectangle((6, 10, 934, 244), 36, fill=(0, 0, 0, 70)); card = card.filter(ImageFilter.GaussianBlur(6)); dc = ImageDraw.Draw(card)
    dc.rounded_rectangle((0, 0, 928, 232), 34, fill=SAND1 + (250,), outline=GOLD + (255,), width=4)
    card.alpha_composite(logo.resize((150, 150), Image.LANCZOS), (34, 41))
    f1 = font(FONT9, 46); f2 = font(FONT8, 27)
    while max(dc.textlength(ln, font=f1) for ln in S["lines"]) > 690 and f1.size > 30: f1 = font(FONT9, f1.size - 2)
    yy0 = 46
    for ln in S["lines"]:
        dc.text((210, yy0), ln, font=f1, fill=NAVY + (255,)); yy0 += 56
    dc.text((210, yy0 + 8), S["small"], font=f2, fill=(150, 112, 40, 255))
    if S.get("img2"):
        pim = Image.open(S["img2"]).convert("RGBA"); al = np.array(pim)[:, :, 3]
        pim = pim.crop(Image.fromarray((al > 30).astype(np.uint8) * 255).getbbox())
        pw = 860  # 19.12.2026: плашка Мус как можно шире (до 980), пока вся помещается над головой
        for w_ in (980, 940, 900, 860, 820, 780, 740, 700, 660):
            if FB is None or okno(S['t'], S['t'] + S['dur']) or 45 + pim.height * w_ / pim.width < FB[1] - FB[3] * 0.5: pw = w_; break
        else:  # 23.12.2026: лицо крупно — плашку ужимаем до макушки, вниз на грудь не уводим
            w_ = int(min(860, (SKR_NIZ[0] - 40) * pim.width / pim.height)); pw = w_ if w_ >= 520 else pw
        ph = int(pim.height * pw / pim.width); card = pim.resize((pw, ph), Image.LANCZOS)
    sait_l = rgba_from_pil(card)
    sh_ = sait_l[1].shape[0]
    def free_y(hh, cands):
        if FB is None: return cands[0]
        fx, fy, fw, fh = FB; m = 0.15
        f0, f1 = fy - fh * m - fh * 0.35, fy + fh * (1 + m)
        for yc in cands:
            if yc + hh < f0 or yc > f1:
                if not (yc < 1520 and yc + hh > 1330): return yc
        return cands[-1]
    SAIT_Y = free_y(sh_, [70, 45, 25, 560, 1000, 1560])
    if SAIT_Y >= 560 and SKR_NIZ[0] - sh_ >= 20: SAIT_Y = max(20, min(45, int(SKR_NIZ[0] - sh_)))  # 23.12.2026: плашка всегда над головой, если помещается до макушки
    ok_ = okno(S['t'], S['t'] + S['dur'])
    if ok_: SAIT_Y = ok_[1] + 33 if ok_[0] < 300 else max(30, (ok_[0] - sh_) // 2 - 10)
    print('плашка y', SAIT_Y)
    # концовка
    eb = cv2.imread(CFG["images"][CFG["hook_imgs"][0][2]]); eb = cover(eb)
    eh, ew = eb.shape[:2]; eb = eb[(eh - H) // 2:(eh - H) // 2 + H, (ew - W) // 2:(ew - W) // 2 + W]
    endbg = (cv2.GaussianBlur(eb, (0, 0), 6).astype(np.float32) * 0.55).astype(np.uint8)
    E = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    big = logo.resize((240, 240), Image.LANCZOS); E.alpha_composite(big, ((W - 240) // 2, 330))
    de = ImageDraw.Draw(E)
    def ctext(y, t, f, col):
        while de.textlength(t, font=f) > W - 80 and f.size > 30: f = font(f.path, f.size - 2)
        w = de.textlength(t, font=f); de.text(((W - w) / 2, y), t, font=f, fill=col + (255,), stroke_width=4, stroke_fill=(10, 10, 12, 255))
    ctext(640, CFG["end"][0], font(FONT8, 48), (255, 255, 255))
    sys.path.insert(0, '/home/claude/p4'); import plashki_vybor  # 19.12.2026: концовка той же чёрно-золотой плашкой Мус, тему берём из текста концовки
    k_ = CFG.get('end_pl') or plashki_vybor.po_tekstu(CFG["end"][0] + ' ' + ' '.join(CFG["end"][1]))
    ep_ = plashki_vybor.png(k_) if k_ else S["img2"]; print('концовка плашка', k_)
    sb_ = Image.open(ep_).convert('RGBA'); sb_ = sb_.resize((980, int(sb_.height * 980 / sb_.width)), Image.LANCZOS)
    if FACE_END:
        _c = Image.open(ep_).convert('RGBA'); _c = _c.crop(Image.fromarray((np.array(_c)[:, :, 3] > 30).astype(np.uint8) * 255).getbbox()); _av = max(SKR_NIZ[0], 260) - 40; _z = min(1010 / _c.width, _av / _c.height); _c = _c.resize((int(_c.width * _z), int(_c.height * _z)), Image.LANCZOS)
        end_pl_l = rgba_from_pil(_c); end_pl_y = 40 + (_av - _c.height) // 2; print('концовка: лицо в кадре, плашка', _c.size, 'y', end_pl_y)
    # концовка записана ТОЛЬКО ГОЛОСОМ: та же плашка Muse крупно на весь экран, фон — её же фото (Евгений 22.12.2026 23:49). Замороженное лицо не ставить
    if not FACE_END:
        fv_ = '/home/claude/p4/plashki_ves/' + os.path.basename(ep_).replace('plashka_new_', '')[:-4] + '.jpg'; b_ = Image.open(fv_).convert('RGB'); print('концовка: крупная плашка', os.path.basename(fv_))
        q_ = b_.crop((40, 40, 1040, 740)).resize((2743, 1920), Image.LANCZOS).crop((830, 0, 1910, 1920)).filter(ImageFilter.GaussianBlur(24)); endbg = (cv2.cvtColor(np.array(q_), cv2.COLOR_RGB2BGR).astype(np.float32) * 0.5).astype(np.uint8)
        E = Image.new('RGBA', (W, H), (0, 0, 0, 0)); w_, h_ = 1010, int(1600 * 1010 / 1080); m_ = Image.new('L', (w_ * 2, h_ * 2), 0); ImageDraw.Draw(m_).rounded_rectangle((0, 0, w_ * 2 - 1, h_ * 2 - 1), 104, fill=255); E.paste(b_.resize((w_, h_), Image.LANCZOS), ((W - w_) // 2, 110), m_.resize((w_, h_), Image.LANCZOS))

    end_l = rgba_from_pil(E)

    body = subprocess.Popen(["ffmpeg", "-v", "error", "-i", CFG["body"], "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    BR = min(2900, int(22.5 * 8192 / T_TOTAL - 170))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", CFG["audio"], "-filter_complex", f"[1:a]apad=whole_dur={T_TOTAL}[a]", "-map", "0:v", "-map", "[a]",
                            "-vf", "deband=1thr=0.03:2thr=0.03:3thr=0.03:range=24:blur=1,noise=alls=3:allf=t,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-maxrate", "10000k", "-bufsize", "20000k", "-x264-params", "aq-mode=3", "-pix_fmt", "yuv420p",  # 22.12.2026: вернул качество старого монтажа (было 2,9 Мбит/с, кожа размазывалась) и зерно от «радуги» на стене
                            "-c:a", "aac", "-b:a", "192k", "-t", str(T_TOTAL), "-movflags", "+faststart", CFG["out"]], stdin=subprocess.PIPE)
    last_body = None
    OBL = cv2.resize(cv2.imread(CFG["oblozhka"]), (W, H), interpolation=cv2.INTER_AREA)
    endfull = (endbg.astype(np.float32) * (1 - end_l[1]) + end_l[0] * end_l[1]).astype(np.uint8)
    nfr = int(round(T_TOTAL * FPS))
    def broll_at(t, lst):
        for (a, b, k) in lst:
            if a - 0.25 <= t <= b + 0.25:
                al = min(1, (t - (a - 0.25)) / 0.25, ((b + 0.25) - t) / 0.25)
                return k, max(0, min(1, al)), (t - a + 0.25) / (b - a + 0.5)
        return None
    # КАДРИРОВАНИЕ (Евгений 22.12.2026 20:06, обязательно): ЛЁГКОЕ, только плавное увеличение и уменьшение кадра. ВЛЕВО-ВПРАВО НЕ ДВИГАТЬ, НЕ ТРЯСТИ, резких рывков нет. В старом montage.py было, в формат 97 не перенесли
    # точка опоры — макушка: голова растёт вниз, карточки над головой не задеваются
    KADR = CFG.get('kadr', 1) and FB is not None and not OKN and (BIG or CFG.get('kadr', 1) == 2)  # kadr=2 — съёмка в полный рост, лицо мелкое, но не в окошке
    # ЗАГОЛОВОК В НАЧАЛЕ (Евгений 22.12.2026 20:19 «заголовок возвращай», обязательно): ролик начинается с живого лица — первые 2–3 с над головой две короткие строки из title и sub
    ZAG = None
    if T_BODY0 < 0.05 and CFG.get('zag', 1) and ''.join(CFG['hook_title']).strip():
        br0 = CFG['broll'][0] if CFG['broll'] else None; z1 = CFG.get('zag_t', 2.8); foto = False
        if br0 and br0[2].startswith('skr:'):  # скрин во весь экран — заголовок поверх него; полоска над головой — ждёт, пока заголовок уйдёт
            foto = br0[2].endswith('|full') or SKR_NIZ[0] < 250
        if br0 and not foto and br0[0] < z1 + .3:
            if br0[0] < 2.0: br0 = CFG['broll'][0] = [min(2.0, br0[1] - 0.9)] + list(br0[1:])
            z1 = br0[0] - 0.25
        z1 = min(z1, S['t'] - 0.2) if S['dur'] > 0 else z1
        top_ = int(FB[1] - FB[3] * 0.42) if BIG and not okno(0, 3) else 380
        zi = hl; k_z = min(1.0, (top_ - 12 - 48) / zi.height)
        if k_z < 1: zi = zi.resize((int(zi.width * k_z), int(zi.height * k_z)), Image.LANCZOS)
        okz = okno(T_BODY0, T_BODY0 + 3); y_z = okz[1] + 40 if okz and okz[0] < 300 else max(48, top_ - 12 - zi.height - 20)  # окошко с лицом вверху — заголовок под ним (23.12.2026)
        ZAG = (rgba_from_pil(zi), (W - zi.width) // 2, y_z, z1); print('заголовок в начале: до', round(z1, 2), 'с, размер', zi.size, 'y', ZAG[2])
    # СКОРОСТЬ И РАЗМАХ УТВЕРЖДЕНЫ (Евгений 27.12.2026 02:01: «фиксирую вот эту скорость кадрирования во всех шортсах»), НЕ МЕНЯТЬ. То же самое в narezka_longa/vid_lico.py.
    # к лицу 2,1 с, к плашке 1,4 с; под заголовком 1.0, под плашкой 1.04, лицо 1.17. К появлению плашки голова уже уменьшилась. Пауза короче 3,5 с — приближаемся не до конца
    if KADR:
        KAX, KAY = FB[0] + FB[2] / 2, max(0, FB[1] - FB[3] * 0.42); ROST, SPAD = 2.1, 1.4; Z_ZAG, Z_PL, Z_LICO = 1.0, 1.04, 1.17
        ev_ = [(x[0] - 0.25, x[1] + 0.25) for x in CFG['broll']] + ([(S['t'], S['t'] + S['dur'])] if S['dur'] > 0 else []) + [(T_END0, T_TOTAL + 9)]
        z0_ = Z_ZAG if ZAG else Z_PL; kon_ = ZAG[3] if ZAG else T_BODY0; KZ_ = [(0, z0_)]; volny = 0
        for (a_, b_) in sorted(ev_):
            chast = max(1, int((a_ - kon_) // 8))  # плашек долго нет — вместо одной волны несколько, лицо не застывает
            for i_ in range(chast):
                n_, e_ = kon_ + (a_ - kon_) * i_ / chast, kon_ + (a_ - kon_) * (i_ + 1) / chast; g_ = e_ - n_
                if g_ < 1.3: continue
                d_ = min(1, g_ / (ROST + SPAD)); pik = Z_PL + (Z_LICO - Z_PL) * d_
                KZ_ += [(n_, z0_), (n_ + ROST * d_, pik), (e_ - SPAD * d_, pik), (e_, Z_PL)]; z0_ = Z_PL; volny += 1
            kon_ = max(kon_, b_)
        KZ_.append((T_TOTAL + 9, z0_)); KZ_.sort(key=lambda q: q[0])
        def kadr_z(t):
            z = KZ_[-1][1]
            for (t0, z0), (t1, z1) in zip(KZ_, KZ_[1:]):
                if t0 <= t < t1: z = z0 + (z1 - z0) * (0.5 - 0.5 * np.cos(np.pi * (t - t0) / (t1 - t0))); break
            return float(min(z * (1 + 0.0075 * (1 - np.cos(2 * np.pi * t / 9.5))), 1.19))
        print('кадрирование: волн', volny, 'самый быстрый переход %.1f%% в секунду' % max(abs(kadr_z(q / 30 + 0.1) / kadr_z(q / 30) - 1) * 1000 for q in range(int(T_BODY0 * 30), int(T_TOTAL * 30))))
    else: print('кадрирование: НЕТ (лицо мелкое или в окошке)')
    for fi in range(nfr):
        t = fi / FPS
        SPLIT = False
        if T_BODY0 - 0.0001 <= t < (T_TOTAL if FACE_END else T_END0 + 0.4):
            if (last_body is None or t >= T_BODY0):
                raw = body.stdout.read(W * H * 3)
                if raw and len(raw) == W * H * 3: last_body = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        if t < T_BODY0:
            # хук: картинки на весь экран
            cur = [x for x in CFG["hook_imgs"] if x[0] <= t < x[1] + 0.001] or [CFG["hook_imgs"][-1]]
            a_, b_, k = cur[0]
            if ('hk', k) not in sub_cache: sub_cache[('hk', k)] = huk_karta(imgs_raw[k], [''.join(CFG['hook_title']).strip()] + CFG['hook_sub'])
            fr = sub_cache[('hk', k)].copy()
            if t - a_ < 0.25 and CFG["hook_imgs"].index(cur[0]) > 0:
                pk = CFG["hook_imgs"][CFG["hook_imgs"].index(cur[0]) - 1][2]
                if ('hk', pk) in sub_cache: fr = cv2.addWeighted(sub_cache[('hk', pk)], 1 - (t - a_) / 0.25, fr, (t - a_) / 0.25, 0)
        else:
            fr = last_body.copy() if last_body is not None else np.zeros((H, W, 3), np.uint8)
            z_k = kadr_z(t) if KADR else 1.0
            if z_k > 1.002: fr = cv2.warpAffine(fr, np.float32([[z_k, 0, KAX * (1 - z_k)], [0, z_k, KAY * (1 - z_k)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            if t < T_BODY0 + 0.2 and fi > 0:
                pass
            br = broll_at(t, CFG["broll"]); SKR = [x for x in CFG["broll"] if x[2].startswith('skr:') and x[0] <= t <= x[1]]
            if br and br[0].startswith('skr:'):
                if SKR:
                    a_, b_, k = SKR[-1]; kd = skrin_kadr(k, (t - a_) / max(0.1, b_ - a_)); q = min(1, (t - a_) / 0.12, (b_ - t) / 0.12 if not any(abs(x[0] - b_) < 0.1 for x in CFG["broll"] if x[2].startswith('skr:')) else 1)
                    if isinstance(kd, tuple): q = max(0, min(1, (t - a_ + 0.1) / 0.22, (b_ - t) / 0.18)); okk = okno(a_, b_); y0k = kd[2] if not okk else okk[1] + 15 if okk[0] < 300 else max(10, okk[0] - kd[1][1].shape[0] - 10); blit(fr, kd[1], 0, int(y0k - 45 * (1 - q)), q)  # лицо в окошке не закрывать (23.12.2026)
                    else: fr = kd if q >= 1 else cv2.addWeighted(fr, 1 - max(0, q), kd, max(0, q), 0)
            elif br:
                k, al, p = br
                key_ = ('bc', k, CFG["broll"].index(next(x for x in CFG["broll"] if x[2] == k and x[0] - 0.3 <= t <= x[1] + 0.3)))
                a_ev = CFG["broll"][key_[2]][0]; pop = (t - (a_ev - 0.25)) / 0.28; st_ = 99
                if '@@' in k:
                    t_ans = float(k.split('@@')[1]); st_ = 1 if t < t_ans else 99; key_ = key_ + (st_,)
                    if st_ == 99: pop = 1 + (t - t_ans) / 0.24
                bs_ = kartochki.beg_spec(k, st_) if kartochki.is_card(k) else None; pr_ = 1.0
                if bs_:  # бегущая цифра (22.12.2026): число накручивается, пока карточка въезжает справа
                    t_b = float(k.split('@@')[1]) if '@@' in k and st_ == 99 else a_ev - 0.25
                    pr_ = min(1.0, max(0.0, round((t - t_b) / kartochki.BEG_T * 60) / 60)); key_ = key_ + (pr_,)
                if key_ not in sub_cache:
                    ang = [3, -3, 2.5, -2.5][key_[2] % 4]
                    e_ = CFG["broll"][key_[2]]; okb = okno(e_[0], e_[1])
                    if okb:  # окошко с лицом на своём месте: карточка его не задевает
                        pc, x_, y_ = pod_oknom(kartochki.make(k, st_, pr_) if kartochki.is_card(k) else photo_card(_do43(imgs_raw[k]), 760, ang), okb); print('карточка у окошка', pc.size, (x_, y_))
                    elif kartochki.is_card(k):  # карточка-цифра, срок, столбики, список
                        q_ = kartochki.place(k, int(FB[1] - FB[3] * 0.42) if FB else 520, step=st_, p=pr_)
                        if FB and not CFG.get('obshiy_plan') and FB[2] < 300 and not 0.33 < (FB[0] + FB[2] / 2) / W < 0.64:  # лицо в маленьком окошке: карточка во всю величину под окошком (18.12.2026)
                            im_ = kartochki.make(k, st_, pr_); im_ = im_.resize((int(im_.width * min(1, 1000 / im_.width)), int(im_.height * min(1, 1000 / im_.width)))); q_ = (im_, (W - im_.width) // 2, int(FB[1] + FB[3] * 1.95))
                        if q_ is None: print('карточка: места нет, пропуск', k); q_ = (None, 0, 0)
                        pc, x_, y_ = q_
                    else: pc, x_, y_ = place_card(imgs_raw[k], ang, key_[2], FB)
                    if pc is None: pc = Image.new('RGBA', (2, 2), (0, 0, 0, 0))
                    sub_cache[key_] = (rgba_from_pil(pc), x_, y_)
                L_, x_, y_ = sub_cache[key_]
                sc_in = min(1, al)
                # лёгкое появление с увеличением; на ответе «???» — короткий толчок (18.12.2026)
                z_ = 0.88 + 0.12 * (1 - (1 - max(0, pop)) ** 3) + 0.03 * np.sin(np.pi * max(0, pop)) if pop < 1 else 1 + 0.10 * np.sin(np.pi * (pop - 1)) if 1 <= pop < 2 and st_ == 99 and '@@' in k else 1.0
                if abs(z_ - 1) > 0.004 and L_[1].shape[0] > 10:
                    h_, w_ = L_[1].shape[:2]; nw, nh = int(round(w_ * z_)), int(round(h_ * z_))
                    L_ = tuple(cv2.resize(q, (nw, nh), interpolation=cv2.INTER_LINEAR).reshape(nh, nw, -1) for q in L_); x_ += (w_ - nw) // 2; y_ += (h_ - nh) // 2
                if bs_ and not ('@@' in k and st_ == 99): x_ += int(900 * (1 - min(1, max(0, (t - a_ev + 0.25) / 0.45))) ** 4)
                blit(fr, L_, x_, int(y_ + (0 if bs_ else 30 * (1 - sc_in))), al)
        # окошко сайта
        sa, sb = S["t"], S["t"] + S["dur"]
        in_sait = sa <= t <= sb
        if in_sait:
            al = min(1, (t - sa) / 0.3, (sb - t) / 0.3)
            blit(fr, sait_l, (W - sait_l[1].shape[1]) // 2, int(SAIT_Y - 40 * (1 - al)), al)
        if ZAG and t < ZAG[3]:
            al = min(1, max(0, (t - 0.13) / 0.25), (ZAG[3] - t) / 0.25); blit(fr, ZAG[0], ZAG[1], int(ZAG[2] - 24 * (1 - min(1, max(0, t - 0.13) / 0.25))), al)
        # логотип
        ok_ = okno(t) if OKN and T_BODY0 <= t < T_END0 else None
        if t < T_END0 and not in_sait and not (ZAG and t < ZAG[3]) and not (t >= T_BODY0 and SKR) and not (ok_ and ok_[0] < 300) and not (FB is not None and FB[0] + FB[2] > W - 200 and FB[1] < 220):
            blit(fr, logo_s, W - 96 - 44, 70)
        # субтитры «микс», как в основном монтаже
        if t < T_END0 or FACE_END:
            for i, (s0, e0, ph) in enumerate(PHT):
                if s0 <= t < e0:
                    cur = max([k for k, w in enumerate(ph) if w['s'] <= t] or [0])
                    k2 = (id(ph[0]), cur)
                    if k2 not in lay_cache: lay_cache[k2] = rgba_from_pil(subs_mix.sub_mix(ph, i, cur, KEY))
                    L = lay_cache[k2]
                    blit(fr, L, (W - L[1].shape[1]) // 2, (min(1640, 1850 - L[1].shape[0]) if t < T_BODY0 else 1770 if SPLIT else min(1850 - L[1].shape[0], (min(1700, max(MIXY[i % 4], FB[1] + FB[3] + 150)) if BIG and not ok_ else MIXY[i % 4]))) if not (in_sait and SAIT_Y > 1200) else SAIT_Y - 110 - L[1].shape[0] // 2)
                    break
        # концовка
        if t >= T_END0 and FACE_END:  # лицо до последнего слова, плашка над головой, заставки нет (22.12.2026 23:45)
            al = min(1, (t - T_END0) / 0.3); blit(fr, end_pl_l, (W - end_pl_l[1].shape[1]) // 2, int(end_pl_y - 40 * (1 - al)), al)
        elif t >= T_END0:
            al = min(1, (t - T_END0) / 0.3)
            ef = endfull
            if al < 1:
                sc = 0.96 + 0.04 * al
                M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, sc); ef2 = cv2.warpAffine(ef, M, (W, H), borderValue=(0,0,0))
                fr = cv2.addWeighted(fr, 1 - al, ef2, al, 0)
            else:
                fr = ef
        enc.stdin.write((OBL if fi < 4 else fr).tobytes())
    enc.stdin.close(); enc.wait(); body.kill()
    print("ok", CFG["out"])

main()
