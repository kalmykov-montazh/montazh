#!/usr/bin/env python3
"""СК два ролика (11.12.2026): подготовка ролика по plan<N>.json.
Рядом: K.mov (из int.py), K.words.json, K.faces.json (интервью). Выход в out/:
edl.json (куски, время, план камер, плашки), mix.wav (звук с ускорением, −14 LUFS), ov/*.png, subs.srt, toc.txt.
python prep.py 1|2 [PROBE_сек]"""
import json, os, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__))
N = sys.argv[1]; PROBE = float(sys.argv[2]) if len(sys.argv) > 2 else 0
P = json.load(open(f'{H_}/plan{N}.json'))
OR = P['orient']; SP = P['speed']; W, H = (1080, 1920) if OR == 'v' else (1920, 1080)
os.makedirs('out/ov', exist_ok=True)
SR = 48000
KEYS = sorted({s for s, *_ in P['seg']})

def pcm(k):
    f = f'{k}.raw'
    if not os.path.exists(f):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{k}.mov', '-vn', '-ac', '2', '-ar', str(SR), '-f', 's16le', f], check=True)
    return np.memmap(f, np.int16, 'r').reshape(-1, 2)
A = {k: pcm(k) for k in KEYS}
def quiet(k, a, b):
    x = A[k]; n = len(x) / SR; a = min(a, n - 0.2); b = min(b, n - 0.05)
    i0 = int(max(0, a) * SR); i1 = int(max(a + 0.1, b) * SR)
    m = np.abs(x[i0:i1].astype(np.float32)).mean(1)
    w = int(0.04 * SR)
    if len(m) <= 2 * w + 1: return (a + b) / 2
    c = np.convolve(m, np.ones(w) / w, 'same'); j = int(np.argmin(c[w:-w])) + w
    return (i0 + j) / SR
def pt(k, v): return round(quiet(k, *v), 3) if isinstance(v, list) else float(v)

EDL = [[k, pt(k, s), pt(k, e)] for k, s, e in P['seg']]
# правило 12.12.2026: каждый кусок начинается с первого слова — без кашля, вдоха, «садимся»; точные слова — K.fw.json (golosa.py)
for i, (k, s, e) in enumerate(EDL):
    if os.path.exists(f'{k}.fw.json'):
        fa = json.load(open(f'{k}.fw.json'))
        if any(w[0] < s - 0.05 and w[1] > s + 0.3 for w in fa): continue   # точка начала внутри слова — распознавание сбилось, не трогаем
        fw = [w for w in fa if s - 0.1 <= w[0] < e]
        while fw and re.sub(r'[^а-яё]', '', fw[0][2].lower()) in ('поехали', 'включаемся', 'начали', 'мотор', 'включаю'): fw = fw[1:]   # команды перед записью
        if fw and 0.25 < fw[0][0] - s < 6:
            print('начало', k, round(s, 2), '→', round(fw[0][0] - 0.12, 2), 'первое слово:', fw[0][2], flush=True)
            EDL[i][1] = round(fw[0][0] - 0.12, 3)
OFF1 = []; o = 0
for k, s, e in EDL: OFF1.append(o); o += e - s
BODY1 = o; BODY = BODY1 / SP; END = P['end']['dur']; TOTAL = BODY + END
OFF = [x / SP for x in OFF1]
def out_t(k, t, skip_hook=True):
    for i, ((kk, s, e), of) in enumerate(zip(EDL, OFF1)):
        if skip_hook and i < P.get('hook', 0): continue
        if kk == k and s - 0.3 <= t < e: return (of + max(0, t - s)) / SP
    return None
WD = {k: json.load(open(f'{k}.words.json')) for k in KEYS}
# слова в выходном времени: [T0, T1, слово, ключ, время в источнике, номер куска]
WO = []
for i, ((k, s, e), of) in enumerate(zip(EDL, OFF1)):
    for a, b, w in WD[k]:
        if s - 0.05 <= a and b <= e + 0.1:
            WO.append([(of + max(a, s) - s) / SP, (of + min(b, e) - s) / SP, w, k, (a + b) / 2, i])

# ---------------- шрифты и плашки
def font(sz, style='Black'):
    p = subprocess.run(['fc-match', '-f', '%{file}', f'Inter:style={style}'], capture_output=True, text=True).stdout
    return ImageFont.truetype(p or 'DejaVuSans-Bold.ttf', sz)
def wrap(d, txt, f, maxw):
    lines = []; line = ''
    for w in txt.split():
        if line and d.textlength(line + ' ' + w, font=f) > maxw: lines.append(line); line = w
        else: line = (line + ' ' + w).strip()
    if line: lines.append(line)
    return lines
YEL, WHT, GOLD = (255, 205, 40, 255), (255, 255, 255, 255), (232, 190, 92, 255)
def card(rows, maxw, pad=34):
    """rows: [(текст, шрифт, цвет, отступ сверху)] → RGBA карточка с жёлтой полосой слева"""
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10))); L = []
    for txt, f, col, gap in rows:
        for j, ln in enumerate(wrap(tmp, txt, f, maxw - 2 * pad - 12)): L.append((ln, f, col, gap if j == 0 else 4))
    w_ = int(max(tmp.textlength(ln, font=f) for ln, f, *_ in L)) + 2 * pad + 12
    h_ = pad - 6 + sum(gap + f.size + 6 for _, f, _, gap in L) + pad - 10
    im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w_ - 1, h_ - 1], 18, fill=(10, 12, 18, 232)); d.rectangle([0, 0, 11, h_ - 1], fill=YEL)
    y = pad - 6
    for ln, f, col, gap in L:
        y += gap; d.text((pad + 12, y), ln, font=f, fill=col); y += f.size + 6
    return im
CH = []
for i, (k, t, kick, txt, du) in enumerate(P['ch']):
    T = out_t(k, t)
    if T is None: print('::warning::глава не попала', k, t); continue
    if OR == 'v': im = card([(kick, font(54), YEL, 0), (txt, font(40, 'Bold'), WHT, 8)], 940)
    else:
        tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10))); F44 = font(44)
        w1 = tmp.textlength(kick + '  ', font=F44); w2 = tmp.textlength(txt, font=F44); W_ = int(48 + w1 + w2 + 40)
        im = Image.new('RGBA', (W_, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, W_ - 1, 83], 16, fill=(10, 12, 18, 235)); d.rectangle([0, 0, 10, 83], fill=YEL)
        d.text((34, 16), kick, font=F44, fill=YEL); d.text((34 + w1, 16), txt, font=F44, fill=WHT)
    im.save(f'out/ov/ch{len(CH)}.png'); CH.append([round(T, 2), du, im.size[0], im.size[1]])
AD_ROWS = [('СДАЁТЕ КВАРТИРУ В ИСПАНИИ?', font(46 if OR == 'v' else 42), YEL, 0), ('Возьмём её в управление', font(40 if OR == 'v' else 36, 'Bold'), WHT, 8),
           ('Заявка на kalmykovgroup.com', font(36 if OR == 'v' else 32, 'Bold'), GOLD, 10)]
adim = card(AD_ROWS, 900 if OR == 'v' else 760); adim.save('out/ov/ad.png')
AD = [round(out_t(k, t), 2) for k, t in P['ad'] if out_t(k, t) is not None]
QR = [round(out_t(k, t), 2) for k, t in P.get('qr', []) if out_t(k, t) is not None]
# окошки сайта (правило 11.12.2026): [ключ, секунда, картинка из okna/, длительность]
CARDS = [[round(out_t(k, t), 2), png, du] for k, t, png, du in P.get('cards', []) if out_t(k, t) is not None]
# конечная заставка
def endcard(frame):
    bg = Image.fromarray(frame).filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.33)); d = ImageDraw.Draw(bg)
    F36, F70 = font(40 if OR == 'v' else 36), font(74 if OR == 'v' else 70)
    x0 = 80 if OR == 'v' else 110; y = 700 if OR == 'v' else 380
    d.text((x0, y), P['end']['k'], font=F36, fill=YEL[:3]); y += 64
    for ln in wrap(d, P['end']['t'], F70, (W - 2 * x0) if OR == 'v' else 760):
        d.text((x0, y), ln, font=F70, fill=(255, 255, 255)); y += 90
    d.rectangle([x0, y + 24, x0 + 120, y + 30], fill=YEL[:3])
    bg.save('out/ov/end.png')
k, s, e = EDL[-1]
fr = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{e - 0.3:.3f}', '-i', f'{k}.mov', '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                    capture_output=True).stdout
endcard(np.frombuffer(fr, np.uint8).reshape(H, W, 3) if len(fr) == W * H * 3 else np.zeros((H, W, 3), np.uint8))

# ---------------- звук: куски 1×, ускорение, вжухи, −14 LUFS
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-vn', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
G = {k: 10 ** ((-16 - lufs(f'{k}.mov')) / 20) for k in KEYS}
print('усиление', {k: round(v, 2) for k, v in G.items()}, flush=True)
fd = int(0.02 * SR); parts = []
for k, s, e in EDL:
    x = A[k][int(s * SR):int(e * SR)].astype(np.float32) / 32768 * G[k]
    r = np.linspace(0, 1, fd)[:, None]; x[:fd] *= r; x[-fd:] *= r[::-1]; parts.append(x)
y1 = np.concatenate(parts); pk = np.abs(y1).max(); y1 /= max(1, pk / 0.95)
def wr(f, y):
    with wave.open(f, 'wb') as o_:
        o_.setnchannels(2); o_.setsampwidth(2); o_.setframerate(SR); o_.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
wr('out/m1.wav', y1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/m1.wav', '-af', f'atempo={SP}', '-ar', str(SR), '-ac', '2', 'out/m2.wav'], check=True)
with wave.open('out/m2.wav') as w_: y = np.frombuffer(w_.readframes(w_.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
y = np.concatenate([y[:int(BODY * SR)], np.zeros((max(0, int(BODY * SR) - len(y)) + int(END * SR), 2), np.float32)])
rng = np.random.default_rng(1)
def bandsweep(n, f0, f1):
    out = np.zeros(n); hop = 512; win = np.hanning(1024); noise = rng.standard_normal(n + 1024); fr_ = np.fft.rfftfreq(1024, 1 / SR)
    for i in range(0, n, hop):
        S = np.fft.rfft(noise[i:i + 1024] * win); fc = f0 * (f1 / f0) ** (i / n); S *= np.exp(-((np.log(fr_ + 1) - np.log(fc)) ** 2) / 0.35)
        yy = np.fft.irfft(S); j = min(1024, n - i); out[i:i + j] += yy[:j]
    return out / np.abs(out).max()
def whoosh(v=0.2):
    n = int(0.45 * SR); t = np.linspace(0, 1, n); return v * bandsweep(n, 400, 4000) * np.sin(np.pi * t) ** 2 * np.exp(-t)
def add(t, s_):
    p = int(max(0, t) * SR); e_ = min(len(y), p + len(s_)); y[p:e_] += s_[:e_ - p, None] * 0.6
for t, *_ in CH: add(t - 0.15, whoosh(0.2))
for t in AD: add(t - 0.15, whoosh(0.16))
for t in QR: add(t - 0.1, whoosh(0.13)); add(t + 9 - 0.35, whoosh(0.1))
for t, _, _ in CARDS: add(t - 0.1, whoosh(0.18))
HK = P.get('hook', 0)
if HK: add(OFF[HK] - 0.25, whoosh(0.22))
add(BODY - 0.1, whoosh(0.15))
wr('out/m3.wav', y)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/m3.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), '-ac', '2', 'out/mix.wav'], check=True)
for f in ('out/m1.wav', 'out/m2.wav', 'out/m3.wav'): os.remove(f)
print('LUFS', lufs('out/mix.wav'), flush=True)

# ---------------- план камер (интервью): общий план W, крупно по сторонам L и R (Евгений справа, Сергей слева — проверено по рту 11.12)
CAM = []; ANCH = {}
if OR == 'h':
    FC = {k: json.load(open(f'{k}.faces.json')) for k in KEYS}
    for k in KEYS:
        fs = FC[k]['f']; ANCH[k] = {}
        for si, sd in ((1, 'L'), (2, 'R')):
            bx = np.array([f[si][:4] for f in fs if f[si] is not None])
            ANCH[k][sd] = [float(v) for v in np.median(bx, 0)] if len(bx) else None
        print(k, 'якоря', {s: [round(v) for v in b] if b else None for s, b in ANCH[k].items()}, flush=True)
    def act(k, side, t):
        fs = FC[k]['f']; si = 1 if side == 'L' else 2; i0 = max(0, int((t - 0.6) * 10)); i1 = int((t + 0.6) * 10) + 1
        v = [f[si][4] for f in fs[i0:i1] if f[si] is not None and f[si][4] is not None]
        return float(np.std(v)) + 0.3 * float(np.mean(v)) if len(v) >= 4 else 0.0
    # КТО ГОВОРИТ (правило 12.12.2026): по фразам (точные слова faster-whisper, пауза от 0,35 с — новая фраза),
    # по каждой фразе — медиана разницы движения рта справа и слева. У Сергея рот читается сильно (минус 0,02 и ниже),
    # у Евгения слабо (около нуля) — поэтому пороги несимметричные; между ними — не уверен, общий план
    ASK = P.get('ask', 'L'); ANS = 'R' if ASK == 'L' else 'L'
    PH = {}
    for k in KEYS:
        fw = json.load(open(f'{k}.fw.json')) if os.path.exists(f'{k}.fw.json') else WD[k]
        ph = []
        for a_, b_, w_ in fw:
            if ph and a_ - ph[-1][1] < 0.35: ph[-1][1] = b_
            else: ph.append([a_, b_])
        PH[k] = []
        for a_, b_ in ph:
            d = float(np.median([act(k, ASK, t_) - act(k, ANS, t_) for t_ in np.arange(a_, b_ + 0.01, 0.25)]))
            PH[k].append([a_, b_, ASK if d > -0.01 else ANS if d < -0.018 else 'U'])
        from collections import Counter as _C
        cc = _C(); [cc.update({x[2]: x[1] - x[0]}) for x in PH[k]]
        print(k, 'фразы по говорящему, сек:', {x: round(v) for x, v in cc.items()}, flush=True)
    lab = []
    for w in WO:
        k, t_ = w[3], w[4]
        hit = [x[2] for x in PH[k] if x[0] - 0.2 <= t_ <= x[1] + 0.2]
        lab.append(hit[0] if hit else 'U')
    TURN = []
    for i, w in enumerate(WO):
        if TURN and TURN[-1][2] == lab[i] and TURN[-1][3] == w[5] and w[0] - TURN[-1][1] < 1.5: TURN[-1][1] = w[1]
        else: TURN.append([w[0], w[1], lab[i], w[5]])
    gaps = [(WO[i][1] + WO[i + 1][0]) / 2 for i in range(len(WO) - 1) if WO[i + 1][0] - WO[i][1] > 0.12 and WO[i][5] == WO[i + 1][5]]
    def snap(t, lo, hi):
        c = [g for g in gaps if lo <= g <= hi and abs(g - t) <= 1.0]
        return min(c, key=lambda g: abs(g - t)) if c else t
    # ПЛАН КАМЕР (правило 12.12.2026): крупно только тот, кто говорит; быстрый обмен репликами — общий план, без дёрганья;
    # долгая речь (от 6 с) — крупно говорящего, очень долгая — изредка общий план для смены; реакций слушающего нет
    LONG = 6.0; shots = []; rng2 = np.random.default_rng(7)
    for si_ in range(len(EDL)):
        S0 = OFF[si_]; S1 = OFF[si_ + 1] if si_ + 1 < len(EDL) else BODY
        tr = [list(t) for t in TURN if t[3] == si_]
        loc = []; cur = S0
        for j, (a, b, who, _) in enumerate(tr):
            a = max(a, cur); b = S1 if j == len(tr) - 1 else max(a, tr[j + 1][0])
            if b - a < 0.3: continue
            if b - a < LONG or who == 'U': loc.append([a, b, 'W'])
            else:
                t = a; kind = who
                while t < b - 0.01:
                    du = rng2.uniform(14, 20) if kind == who else rng2.uniform(4, 6)
                    e_ = b if b - (t + du) < 4.0 else snap(t + du, t + du - 1.5, min(b - 3, t + du + 1.5))
                    loc.append([t, e_, kind]); t = e_; kind = 'W' if kind == who else who
            cur = b
        if not loc: loc = [[S0, S1, 'W']]
        loc[0][0] = S0; loc[-1][1] = S1
        m_ = []
        for x in loc:
            if m_ and (m_[-1][2] == x[2] or x[1] - x[0] < 2.0): m_[-1][1] = x[1]
            else: m_.append(x)
        # стык записей на общем плане прячем: первую реплику нового куска — крупно говорящего, если она от 2,5 с
        if shots and shots[-1][2] == 'W' and m_[0][2] == 'W' and tr:
            a0, b0, w0 = max(tr[0][0], S0), tr[0][1], tr[0][2]
            if b0 - S0 >= 2.5 and w0 != 'U':
                e0 = snap(b0, b0 - 0.5, b0 + 0.5)
                if m_[0][1] - e0 >= 2.0: m_[0][0] = e0; m_.insert(0, [S0, e0, w0])
        shots += m_
    # QR — на общем плане (QR внизу по центру, на столике)
    for q in QR:
        for x in shots:
            if x[0] < q + 9.4 and x[1] > q - 0.4: x[2] = 'W'
    for q, _, du in CARDS:   # окошко сайта — на общем плане, по центру над столиком между головами
        for x in shots:
            if x[0] < q + du + 0.4 and x[1] > q - 0.4: x[2] = 'W'
    m_ = []
    for x in shots:
        if m_ and m_[-1][2] == x[2] and not any(abs(x[0] - o_) < 0.05 for o_ in OFF): m_[-1][1] = x[1]
        else: m_.append(x)
    CAM = [[round(a, 3), round(b, 3), v] for a, b, v in m_]
    from collections import Counter
    c = Counter(); [c.update({v: b - a}) for a, b, v in CAM]
    print('камеры:', len(CAM), 'планов;', {k: round(v / BODY * 100) for k, v in c.items()}, '% времени', flush=True)

# ---------------- субтитры и оглавление
fx = P.get('fix', {}); drop = set(P.get('drop', []))
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s_ = t % 60; return f'{h:02d}:{m:02d}:{int(s_):02d},{int(s_ % 1 * 1000):03d}'
cues = []; cur = []
for a, b, w, k, _, si in WO:
    if w in drop: continue
    w = fx.get(w, w)
    if not w: continue
    if cur and (a - cur[-1][1] > 0.7 or len(' '.join(x[2] for x in cur + [(0, 0, w)])) > 80 or b - cur[0][0] > 5.0 or si != cur[-1][3]):
        cues.append(cur); cur = []
    cur.append((a, b, w, si))
if cur: cues.append(cur)
with open('out/subs.srt', 'w', encoding='utf-8') as o_:
    for i, c in enumerate(cues, 1):
        txt = ' '.join(x[2] for x in c)
        if len(txt) > 42 and ' ' in txt:
            sp_ = [m.start() for m in re.finditer(' ', txt)]; kk = min(sp_, key=lambda p: abs(p - len(txt) / 2)); txt = txt[:kk] + '\n' + txt[kk + 1:]
        o_.write(f'{i}\n{ts(c[0][0])} --> {ts(c[-1][1] + 0.12)}\n{txt}\n\n')
def mmss(t): t = int(t); return f'{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}' if t >= 3600 else f'{t // 60:02d}:{t % 60:02d}'
toc = []
for k, t, txt in P['toc']:
    T = 0 if k == '0' else out_t(k, t)
    if T is None and k != '0':   # время главы раньше начала куска (начало подрезали до первого слова) — глава с начала этого куска
        T = next((OFF[i] for i, (kk, s, e) in enumerate(EDL) if kk == k and s - 6 <= t < e), None)
    toc.append(f'{mmss(T) if T is not None else "??"} {txt}')
if toc and not toc[0].startswith('00:00'): toc.insert(0, '00:00 Начало')
open('out/toc.txt', 'w').write('\n'.join(toc))
if PROBE: TOTAL = min(TOTAL, PROBE)
json.dump({'orient': OR, 'speed': SP, 'W': W, 'H': H, 'edl': EDL, 'off': OFF, 'off1': OFF1, 'body': BODY, 'total': TOTAL, 'hook': HK,
           'ch': CH, 'ad': AD, 'qr': QR, 'cards': CARDS, 'cam': CAM, 'anch': ANCH}, open('out/edl.json', 'w'), ensure_ascii=False)
print('куски:'); [print(f'  {i} {k} {s:.2f}→{e:.2f} выход {OFF[i]:.1f}') for i, (k, s, e) in enumerate(EDL)]
print('ДЛИНА', round(BODY, 1), '+', END, '; главы', [c[0] for c in CH], '; реклама', AD, '; QR', QR, '\n' + '\n'.join(toc), flush=True)
