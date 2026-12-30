#!/usr/bin/env python3
"""ДНЕВНИК ДОРОГИ: ролик из круглых записей Telegram (30.12.2026, проба вида). python3 sborka.py <папка с записями> <настройки серии.py> <выход.mp4>
Круг крупно по центру, сверху золотой счётчик километров, снизу карта и машина едет по маршруту. Описание — README.md рядом."""
import sys, os, json, glob, math, subprocess, wave, importlib.util
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(T)); M = R + '/scripts/montazh97'
sys.path[:0] = [R + '/scripts', M + '/p3']
import shumodav, subs_mix as S
S.F = R + '/fonts/'
D, CFG, OUT = sys.argv[1:4]
sp = importlib.util.spec_from_file_location('c', CFG); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
W, H, FPS, SR, V = 1080, 1920, 30, 48000, 1.2
CX, CY, RAD = 540, 890, 440
GOLD, WHITE = (244, 196, 72), (255, 255, 255)
F = lambda n, s: ImageFont.truetype(R + '/fonts/' + n, s)
os.chdir(D)
sh = lambda c: subprocess.run(c, shell=True, check=True)
src = lambda k: glob.glob("*"+k+"*.mp4")[0]
def rd(f):
    with wave.open(f) as w: x = np.frombuffer(w.readframes(w.getnframes()), 'i2').reshape(-1, w.getnchannels())[:, 0].astype(np.float32) / 32768
    return x
def wr(f, x):
    with wave.open(f, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('i2').tobytes())
# ---- звук
A = {}
def zvuk(k):
    if k not in A:
        o = f'_{k.replace(" ","_")}.wav'
        if not os.path.exists(o): shumodav.chistka(src(k), o + '.t.wav', limit=C.DF.get(k, 12)); sh(f'ffmpeg -v error -y -i {o}.t.wav -ac 1 -ar {SR} {o}')
        x = rd(o); e = np.sqrt((x[:len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(1)); A[k] = x * (10 ** (-19 / 20) / np.percentile(e, 88))
    return A[k]
def tempo(x):
    wr('_t.wav', x); sh('ffmpeg -v error -y -i _t.wav -af atempo=%s _u.wav' % V); return rd('_u.wav')
seg, words, parts, t = [], [], [], 0.
for q in C.KUSKI:
    if q.get('pusto'):
        n = round(q['pusto'] * FPS); parts.append(np.zeros(n * SR // FPS, np.float32)); seg.append(dict(q, t0=t, t1=t + n / FPS)); t += n / FPS; continue
    x = zvuk(q['k'])[int(q['a'] * SR):int(q['b'] * SR)].copy(); n = int(.008 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    y = tempo(x); fr = math.ceil(len(y) / SR * FPS); y = np.pad(y, (0, fr * SR // FPS - len(y)))
    ws = q['slova']
    for i, (w, s) in enumerate(ws):
        e = ws[i + 1][1] if i + 1 < len(ws) else q['b'] - .05
        words.append(dict(g=len(seg), w=w, s=t + (s - q['a']) / V, e=t + (min(e, s + 1.0) - q['a']) / V))
    parts.append(y); seg.append(dict(q, t0=t, t1=t + fr / FPS)); t += fr / FPS
TOT = t; mix = np.concatenate(parts); vz = None
sh(f'ffmpeg -v error -y -i {M}/p4/vzhih.wav -ac 1 -ar {SR} _vz.wav'); vz = rd('_vz.wav')
for s in seg:
    for d in ([-.1] if s.get('vzhih') else []):
        a = max(0, int((s['t0'] + d) * SR)); z = vz[:len(mix) - a]; mix[a:a + len(z)] += z * .55
wr('_g.wav', mix)
sh(f'ffmpeg -v error -y -i _g.wav -af "highpass=f=75,equalizer=f=3000:t=o:w=1.5:g=2.5,equalizer=f=250:t=o:w=1:g=-1.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.6dB,alimiter=limit=0.84:level=disabled" -ar {SR} _m.wav')
json.dump(dict(words=words, total=TOT, seg=[(round(s['t0'], 2), round(s['t1'], 2), s.get('k')) for s in seg]), open('_tl.json', 'w'), ensure_ascii=False)
# ---- карта (границы: npm world-atlas, countries-50m.json рядом с записями)
tj = json.load(open(C.ATLAS)); sc, tr = tj['transform']['scale'], tj['transform']['translate']
arcs = []
for a in tj['arcs']: p = np.cumsum(np.array(a), 0); arcs.append(p * sc + tr)
land, uses = [], {}
for g in tj['objects']['countries']['geometries']:
    P = g.get('arcs', []) if g['type'] == 'MultiPolygon' else [g.get('arcs', [])]
    for po in P:
        for ri, ring in enumerate(po):
            for i in ring: uses[i if i >= 0 else ~i] = uses.get(i if i >= 0 else ~i, 0) + 1
            if ri == 0: land.append(np.concatenate([arcs[i] if i >= 0 else arcs[~i][::-1] for i in ring]))
gran = [arcs[i] for i, n in uses.items() if n > 1 and not (31 < arcs[i][:, 0].mean() < 36.8 and 45 < arcs[i][:, 1].mean() < 46.6)]
for i, p in enumerate(land):  # Россия и Чукотка через 180-й меридиан, иначе полоса через всю карту
    if np.ptp(p[:, 0]) > 300: land[i] = np.stack([np.where(p[:, 0] < 0, p[:, 0] + 360, p[:, 0]), p[:, 1]], 1)
merc = lambda la: np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.clip(la, -80, 84)) / 2)))
def karta(lon0, lat0, px, cx, cy):
    pr = lambda p: np.stack([(np.atleast_2d(p)[:, 0] - lon0) * px + cx, cy - (merc(np.atleast_2d(p)[:, 1]) - merc(lat0)) * px], 1)
    im = np.full((H, W, 3), (14, 17, 24), np.uint8)
    q = lambda p: (np.clip(pr(p), -6e4, 6e4) * 16).astype(np.int32)
    L = [p for p in land if p[:, 0].max() > -30 and p[:, 0].min() < 60 and p[:, 1].max() > 25]
    for p in L: cv2.fillPoly(im, [q(p)], (33, 39, 52), cv2.LINE_AA, 4)
    for p in gran: cv2.polylines(im, [q(p)], False, (74, 86, 108), 2, cv2.LINE_AA, 4)
    return im, pr
def put(im, x, y):  # y — картинка RGBA PIL, x — (лево, верх)
    a = np.asarray(im); h, w = a.shape[:2]; l, u = int(x[0]), int(x[1]); X0, Y0 = max(0, l), max(0, u); X1, Y1 = min(W, l + w), min(H, u + h)
    if X1 <= X0 or Y1 <= Y0: return
    s = a[Y0 - u:Y1 - u, X0 - l:X1 - l].astype(np.float32); al = s[..., 3:] / 255; y[Y0:Y1, X0:X1] = (y[Y0:Y1, X0:X1] * (1 - al) + s[..., :3] * al).astype(np.uint8)
def txt(s, f, col, stroke=0, tw=None):
    b = f.getbbox(s, stroke_width=stroke); im = Image.new('RGBA', (int(b[2] - b[0]) + 8, int(b[3] - b[1]) + 8)); ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), s, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0)); return im
BG, pr = karta(*C.KARTA); RT = pr(np.array([C.GOROD[g] for g in C.PUT])); cum = np.r_[0, np.cumsum(np.hypot(*np.diff(RT, axis=0).T))]
def tochka(P, cu, u): d = u * cu[-1]; return np.array([np.interp(d, cu, P[:, 0]), np.interp(d, cu, P[:, 1])])
def liniya(im, P, cu, u, w=7, dash=True):
    q = lambda p: tuple(int(v * 16) for v in p)
    if dash:
        for d in np.arange(0, cu[-1], 26): cv2.line(im, q(tochka(P, cu, d / cu[-1])), q(tochka(P, cu, min(1, (d + 13) / cu[-1]))), (150, 158, 176), 4, cv2.LINE_AA, 4)
    d = u * cu[-1]; pts = np.array([p for p, c in zip(P, cu) if c < d] + [tochka(P, cu, u)])
    if len(pts) > 1:
        y1, y2 = max(0, int(pts[:, 1].min()) - 60), min(H, int(pts[:, 1].max()) + 60); g = np.zeros_like(im); cv2.polylines(g, [(pts * 16).astype(np.int32)], False, GOLD, w * 3, cv2.LINE_AA, 4); im[y1:y2] = cv2.add(im[y1:y2], (cv2.GaussianBlur(g[y1:y2], (0, 0), 12) * .7).astype(np.uint8))
        cv2.polylines(im, [(pts * 16).astype(np.int32)], False, GOLD, w, cv2.LINE_AA, 4)
    p = tochka(P, cu, u); cv2.circle(im, q(p), 20 * 16, (255, 255, 255), -1, cv2.LINE_AA, 4); cv2.circle(im, q(p), 13 * 16, (214, 40, 40), -1, cv2.LINE_AA, 4)
def goroda(im, prj, L, sz=34):
    for g, dx, dy in L:
        p = prj(np.array(C.GOROD[g]))[0]; cv2.circle(im, tuple(int(v) for v in p), 8, (255, 255, 255), -1, cv2.LINE_AA); i = txt(g, F('montserrat-800.ttf', sz), WHITE, 3); put(i, (min(W - i.width - 24, max(24, p[0] - i.width / 2 + dx)), p[1] + dy), im)
BG = (BG * np.clip(np.interp(np.arange(H), [0, 700, 1450], [.45, .5, 1]), 0, 1)[:, None, None]).astype(np.uint8); goroda(BG, pr, C.PODPISI)
# ---- картинка круга
yy, xx = np.mgrid[0:2 * RAD, 0:2 * RAD]; dist = np.hypot(xx - RAD + .5, yy - RAD + .5); MASK = np.clip(RAD - 1 - dist, 0, 1)[..., None].astype(np.float32); RING = np.clip(5 - np.abs(dist - RAD + 6), 0, 1)[..., None]
def kadry(k, a, n, v=V):
    c = cv2.VideoCapture(src(k)); fps = c.get(cv2.CAP_PROP_FPS); c.set(cv2.CAP_PROP_POS_FRAMES, max(0, int((a - .4) * fps))); last = None
    cur = c.get(cv2.CAP_PROP_POS_FRAMES) / fps
    for i in range(n):
        while last is None or cur < a + i / FPS * v:
            ok, f = c.read()
            if not ok: break
            last = f; cur += 1 / fps
        yield cv2.cvtColor(last, cv2.COLOR_BGR2RGB)
LUT = np.clip(np.arange(256)[:, None] * np.array([1.03, 1.0, .965]), 0, 255).astype(np.uint8)
def krug(f, z):
    n = f.shape[0]; r = n / 2 * .972 / z; M_ = np.float32([[RAD / r, 0, RAD - n / 2 * RAD / r], [0, RAD / r, RAD - n / 2 * RAD / r]])
    g = cv2.warpAffine(f, M_, (2 * RAD, 2 * RAD), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); b = cv2.GaussianBlur(g, (0, 0), 2.2); g = cv2.addWeighted(g, 1.55, b, -.55, 0)
    return np.stack([LUT[g[..., i], i] for i in range(3)], -1)
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
# ---- счётчик сверху
def schet(s, tt):
    c = s['schet']; v = c.get('n'); T0 = s['st0']; u = ease((tt - T0) / .9)
    if v is not None:
        ot = c.get('ot', v); v = round(ot + (v - ot) * u); num = f'{v:,}'.replace(',', ' ') + ' км'
    else: num = c['tekst']
    a = txt(c['sverhu'], F('montserrat-800.ttf', 44), WHITE, 3); b = txt(num, F('unbounded-800.ttf', 98 if len(num) < 10 else 84), GOLD, 5)
    return a, b
SUB = [x for i in range(len(seg)) for x in S.timed([w for w in words if w['g'] == i], None)]  # фраза не перетекает в следующий кусок
SUB = [(a, min(b, SUB[i + 1][0]) if i + 1 < len(SUB) else b, p) for i, (a, b, p) in enumerate(SUB)]; KEYS = {S.norm(w) for w in C.KLYUCH}
plate = {n: Image.open(f'{M}/p4/plashki/plashka_new_{n}.png').convert('RGBA').resize((1000, 380), Image.LANCZOS) for n in {s['plashka'] for s in seg if s.get('plashka')}}
enc = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -i _m.wav -c:v libx264 -preset medium -crf 18 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart {OUT}', shell=True, stdin=subprocess.PIPE)
pu, prev = seg[0].get('ot', 0), None; fi = 0; st0 = 0; psch = None
def subtitry(im, tt):
    for i, (a, b, p) in enumerate(SUB):
        if a <= tt < b:
            up = max(j for j, w in enumerate(p) if w['s'] <= tt + 1e-6); g = S.sub_mix(p, i, up, KEYS); full = S.sub_mix(p, i, len(p) - 1, KEYS); put(g, ((W - full.width) // 2, 1325 - full.height // 2), im); return
for si, s in enumerate(seg):
    n = round((s['t1'] - s['t0']) * FPS)
    if s.get('schet') != psch: st0 = s['t0']; psch = s.get('schet')
    s['st0'] = st0; tip = s.get('tip', 'krug'); u0 = pu; u1 = s.get('put', pu)
    if tip == 'krug':
        gen = kadry(s.get('vk', s['k']), s.get('va', s['a']), n)
        for i in range(n):
            tt = fi / FPS; k = i / max(1, n - 1); im = BG.copy(); f = next(gen)
            z = 1.0 + .05 * (k if si % 2 else 1 - k); c = krug(f, z)
            y0 = CY - RAD; reg = im[y0:y0 + 2 * RAD, CX - RAD:CX + RAD].astype(np.float32); reg = reg * (1 - MASK) + c * MASK; reg = reg * (1 - RING) + np.array(GOLD) * RING; im[y0:y0 + 2 * RAD, CX - RAD:CX + RAD] = reg.astype(np.uint8)
            u = u0 + (u1 - u0) * ease(k); liniya(im, RT, cum, u)
            if s.get('plashka'):
                e = ease((tt - s['t0'] - .1) / .35) * ease((s['t1'] - .05 - tt) / .3); put(plate[s['plashka']], (40 + (1 - e) * 1100, 255), im)
            if s.get('schet') and not s.get('plashka'):
                a, b = schet(s, tt); put(a, ((W - a.width) // 2, 262), im); put(b, ((W - b.width) // 2, 322), im)
            subtitry(im, tt); enc.stdin.write(im.tobytes()); fi += 1
        pu = u1
    elif tip == 'final':
        a0, b0 = C.KARTA, C.KARTA_VSYA
        for i in range(n):
            k = i / FPS; e = min(1, k / 1.3); e = e * e * (3 - 2 * e)
            L = [a0[j] + (b0[j] - a0[j]) * e for j in (0, 1)] + [a0[2] * (b0[2] / a0[2]) ** e] + [a0[j] + (b0[j] - a0[j]) * e for j in (3, 4)]
            im, p2 = karta(*L); P2 = p2(np.array([C.GOROD[g] for g in C.VES_PUT])); c2 = np.r_[0, np.cumsum(np.hypot(*np.diff(P2, axis=0).T))]; ug = c2[C.VES_PUT.index(C.PUT[-1])] / c2[-1]
            liniya(im, P2, c2, ug); goroda(im, p2, C.PODPISI_VSE if e > .6 else [], 38)
            if k > .5:
                s2 = dict(s, st0=s['t0'] + .5); a, b = schet(s2, fi / FPS); put(a, ((W - a.width) // 2, 300), im); put(b, ((W - b.width) // 2, 362), im)
            if k > 1.3: g = txt(s['nizhe'], F('montserrat-900.ttf', 60), WHITE, 4); put(g, ((W - g.width) // 2, 500), im)
            enc.stdin.write(im.tobytes()); fi += 1
    elif tip == 'konec':
        p = Image.open(f'{M}/p4/plashki_ves/{s["ves"]}.jpg').convert('RGB'); bg = cv2.resize(cv2.GaussianBlur(np.asarray(p.crop((40, 40, 1040, 740))), (0, 0), 40), (W, H)); bg = (bg * .5).astype(np.uint8)
        q = p.resize((1010, round(1600 * 1010 / 1080)), Image.LANCZOS); m = Image.new('L', q.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, q.width - 1, q.height - 1), 52, fill=255); q = q.convert('RGBA'); q.putalpha(m)
        for i in range(n):
            im = bg.copy(); put(q, (35, 110 + (1 - ease(i / 10)) * 300), im); enc.stdin.write(im.tobytes()); fi += 1
enc.stdin.close(); enc.wait(); print('готово', OUT, round(TOT, 2), 'с; слов', len(words))
