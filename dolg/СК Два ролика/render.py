#!/usr/bin/env python3
"""СК два ролика (11.12.2026): часть [T0, T1) выходного времени. python render.py out/edl.json out/ov p.mp4 T0 T1
Вертикаль: кадр как есть, мягкий переход на склейках. Интервью: «две камеры» из 4K-полосы — общий план с лёгким наездом,
крупно Евгений / Сергей с медленным наездом, резкая смена плана на склейках. Плашки глав, реклама управления, QR, заставка."""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image
D = json.load(open(sys.argv[1])); OV = sys.argv[2]; OUT = sys.argv[3]
T0 = float(sys.argv[4]); T1 = min(float(sys.argv[5]), D['total'])
H_ = os.path.dirname(os.path.abspath(__file__))
OR, SP, W, H = D['orient'], D['speed'], D['W'], D['H']
EDL, OFF, BODY, FPS = D['edl'], D['off'], D['body'], 30
def rgba(p):
    im = np.asarray(Image.open(p).convert('RGBA')).astype(np.float32); return im[..., :3][..., ::-1].copy(), im[..., 3:] / 255
def over(fr, img, x, y, alpha=1.0):
    c, a = img; h, w = a.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    cs = c[y0 - y:y1 - y, x0 - x:x1 - x]; as_ = a[y0 - y:y1 - y, x0 - x:x1 - x] * alpha
    reg = fr[y0:y1, x0:x1].astype(np.float32); fr[y0:y1, x0:x1] = (cs * as_ + reg * (1 - as_)).astype(np.uint8)
eo = lambda x: 1 - (1 - max(0.0, min(1.0, x))) ** 3
CHI = [rgba(f'{OV}/ch{i}.png') for i in range(len(D['ch']))]
ADI = rgba(f'{OV}/ad.png'); CARDI = {png: rgba(f'{H_}/okna/{png}') for _, png, _ in D.get('cards', [])}
back = lambda x: (lambda x: 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2)(max(0.0, min(1.0, x))); QRI = rgba(f'{H_}/qr.png'); END = cv2.imread(f'{OV}/end.png')
class Reader:
    def __init__(s, k, t, dur):
        s.k = k; s.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', f'{t:.4f}', '-i', f'{k}.mov', '-t', f'{dur * SP + 0.6:.3f}',
                                        '-vf', f'setpts=PTS/{SP},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', f'{k}.mov'],
                                       capture_output=True, text=True).stdout)['streams'][0]
        s.w, s.h = pr['width'], pr['height']; s.f = None
    def next(s):
        b = s.p.stdout.read(s.w * s.h * 3)
        if len(b) == s.w * s.h * 3: s.f = np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3)
        return s.f
def cam_at(T):
    for a, b, v in D['cam']:
        if a - 1e-6 <= T < b: return a, b, v
    return 0, 1, 'W'
def view(f, k, T):
    """интервью: вырезать план из 4K-полосы и привести к 1920×1080"""
    fh, fw = f.shape[:2]
    a, b, v = cam_at(T); u = (T - a) / max(0.5, b - a)
    an = D['anch'].get(k, {})
    side = v[0] if v[0] in 'LR' else None
    if v == 'WZ' and an.get('L') and an.get('R'):   # общий ближе (13.12.2026): оба в кадре, чуть крупнее
        z = 1.16 + 0.03 * u; cw = fw / z; ch = cw * 9 / 16
        mx = (an['L'][0] + an['L'][2] / 2 + an['R'][0] + an['R'][2] / 2) / 2
        x0 = min(max(0, mx - cw / 2), fw - cw); y0 = (fh - ch) * 0.40
    elif v in ('W', 'WZ') or side is None or an.get(side) is None:
        z = 1.0 + 0.035 * u; cw = fw / z; ch = cw * 9 / 16; x0 = (fw - cw) / 2; y0 = (fh - ch) * 0.45
    elif v in ('LM', 'RM'):   # средний (13.12.2026): говорящий целиком и то, что он показывает рядом
        z = 1.32 + 0.03 * u; cw = fw / z; ch = cw * 9 / 16
        x0 = 0 if side == 'L' else fw - cw; y0 = (fh - ch) * 0.5
    else:
        x, y, w, h = an[side]; z = (1.58 if len(v) == 1 else 1.95) + 0.06 * u
        cw = fw / z; ch = cw * 9 / 16
        cx = x + w / 2 + (0.11 * cw if side == 'L' else -0.11 * cw)
        x0 = cx - cw / 2; y0 = y - 0.35 * h - 0.10 * ch
        x0 = min(max(0, x0), fw - cw); y0 = min(max(0, y0), fh - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    o = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC if v not in ('W', 'WZ') else cv2.INTER_AREA)
    if v not in ('W', 'WZ'):
        bl = cv2.GaussianBlur(o, (0, 0), 1.2); o = cv2.addWeighted(o, 1.35, bl, -0.35, 0)
    return o
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
k0 = int(round(T0 * FPS)); k1 = int(round(T1 * FPS)); seg = -1; rd = None; prev = None; held = None
HK = D.get('hook', 0)
# вертикаль (правило 11.12.2026): окошко сайта сверху, внизу у TikTok и Instagram свои надписи. Сверху есть голова — оставляем снизу
def src_at(T):
    i = max(j for j in range(len(OFF)) if OFF[j] <= T + 1e-6); k, s, e = EDL[i]; return k, min(e - 0.05, s + (T - OFF[i]) * SP)
YN = None
def card_y(t, du, cw_, ch_, png):
    """правило 11.12.2026: окошко как можно выше и туда, где пусто. Сверху (по центру, слева, справа), потом ниже, но не ниже
    y=900: внизу у всех соцсетей свои надписи и кнопки. Голову не закрываем никогда; если везде голова — место с самым маленьким наложением"""
    global YN
    top = 380 if any(a < t + du and t < a + d for a, d, _, _ in D['ch']) else 260
    if YN is None:
        YN = cv2.FaceDetectorYN.create(f'{H_}/yunet.onnx', '', (540, 960), 0.55, 0.3, 50)
    xs = [((W - cw_) // 2, 'по центру'), (30, 'слева'), (W - cw_ - 30, 'справа')]
    cand = [(x, y, f'y={y} {nm}') for y in (top, 560, 900) for x, nm in xs]
    hit = [0.0] * len(cand); tt = t + 0.3; nfr = 0
    while tt < t + du:
        k, ts = src_at(tt)
        b = subprocess.run(['ffmpeg', '-v', 'quiet', '-ss', f'{ts:.3f}', '-i', f'{k}.mov', '-frames:v', '1', '-vf', 'scale=540:960',
                            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        if len(b) == 540 * 960 * 3:
            nfr += 1
            _, fs = YN.detect(np.frombuffer(b, np.uint8).reshape(960, 540, 3))
            for fc in (fs if fs is not None else []):
                fx, fy, fw, fh = [v * 2 for v in fc[:4]]
                fx -= 0.3 * fw; fw *= 1.6; fy -= 0.5 * fh; fh *= 1.9   # вся голова с волосами и подбородком
                for n, (cx, cy, _) in enumerate(cand):
                    ox = min(fx + fw, cx + cw_) - max(fx, cx); oy = min(fy + fh, cy + ch_) - max(fy, cy)
                    if ox > 0 and oy > 0: hit[n] += ox * oy / (fw * fh)
        tt += 0.8
    n = min(range(len(cand)), key=lambda i: (hit[i] > 0, hit[i], i))
    print('окошко', png, t, cand[n][2], '(голова задета, меньше всего)' if hit[n] > 0 else '', flush=True)
    return cand[n][0], cand[n][1]
CY = {}
for kf in range(k0, k1):
    T = kf / FPS
    if T >= BODY:
        d = T - BODY; e = eo(d / 0.6)
        o = END if (e >= 1 or prev is None) else (END.astype(np.float32) * e + prev.astype(np.float32) * (1 - e)).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(o).tobytes()); continue
    i = max(j for j in range(len(OFF)) if OFF[j] <= T + 1e-6); k, s, e = EDL[i]
    if i != seg:
        held = prev; seg = i; ts = s + (T - OFF[i]) * SP; rd = Reader(k, ts, (e - ts) / SP)
    f = rd.next()
    if f is None: f = prev if prev is not None else np.zeros((H, W, 3), np.uint8)
    if OR == 'v':
        o = f.copy() if f.shape[:2] == (H, W) else cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
    else:
        o = view(f, k, T) if f.shape[:2] != (H, W) else f.copy()
    ds = T - OFF[i]
    # вертикаль: мягкий переход со стоп-кадра на каждой склейке; интервью: вспышка после тизера
    if OR == 'v' and i > 0 and held is not None and ds < 0.27:
        a = eo(ds / 0.27); o = (o.astype(np.float32) * a + held.astype(np.float32) * (1 - a)).astype(np.uint8)
    if OR == 'h' and HK and i == HK and ds < 0.2:
        a = 1 - ds / 0.2; o = (o.astype(np.float32) * (1 - 0.8 * a) + 255 * 0.8 * a).astype(np.uint8)
    base = o.copy()
    # QR (только интервью): внизу по центру, на столике, 9 с
    for q in D['qr']:
        dt = T - q
        if 0 <= dt < 9:
            a = min(1, dt / 0.35, (9 - dt) / 0.35); a = a * a * (3 - 2 * a); qh, qw = QRI[1].shape[:2]
            over(o, QRI, (W - qw) // 2, int(H + 10 - (qh + 40) * a))
    # главы: слева сверху
    for j, (t, du, cw_, chh) in enumerate(D['ch']):
        dd = T - t
        if 0 <= dd < du:
            a = eo(dd / 0.3) if dd < 0.3 else (1 - eo((dd - du + 0.35) / 0.35) if dd > du - 0.35 else 1)
            if OR == 'v': over(o, CHI[j], int(-cw_ + (cw_ + 70) * a), 230)
            else: over(o, CHI[j], int(-cw_ + (cw_ + 106) * a), 40)
    # реклама управления: 7 с, снизу слева
    for t in D['ad']:
        dd = T - t
        if 0 <= dd < 7:
            aw, ah = ADI[1].shape[1], ADI[1].shape[0]
            a = eo(dd / 0.35) if dd < 0.35 else (1 - eo((dd - 7 + 0.4) / 0.4) if dd > 7 - 0.4 else 1)
            if OR == 'v': over(o, ADI, int(-aw + (aw + 70) * a), 1330)
            else: over(o, ADI, int(-aw + (aw + 70) * a), H - ah - 70)
    # окошки сайта: интервью — сверху по центру (между головами), вертикаль — сверху, если там нет головы, иначе снизу
    for t, png, du in D.get('cards', []):
        dd = T - t
        if 0 <= dd < du:
            img = CARDI[png]; ch_, cw_ = img[1].shape[:2]
            if OR == 'h':
                x = (W - cw_) // 2; y0 = 20
                y = int(-ch_ + (y0 + ch_) * back(dd / 0.45)) if dd < 0.45 else (int(y0 - (y0 + ch_) * eo((dd - du + 0.35) / 0.35)) if dd > du - 0.35 else y0)
            else:
                if t not in CY: CY[t] = card_y(t, du, cw_, ch_, png)
                x0, y = CY[t]
                if x0 < 100:   # слева — въезжает слева
                    x = int(-cw_ + (x0 + cw_) * back(dd / 0.45)) if dd < 0.45 else (int(x0 - (x0 + cw_) * eo((dd - du + 0.35) / 0.35)) if dd > du - 0.35 else x0)
                else:
                    x = int(W + (x0 - W) * back(dd / 0.45)) if dd < 0.45 else (int(x0 + (W - x0) * eo((dd - du + 0.35) / 0.35)) if dd > du - 0.35 else x0)
            over(o, img, x, y)
    prev = base; enc.stdin.write(np.ascontiguousarray(o).tobytes())
enc.stdin.close(); enc.wait(); print('DONE', k1 - k0, flush=True)
