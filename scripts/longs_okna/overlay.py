#!/usr/bin/env python3
"""Окошки сайта поверх готового лонга (11.12.2026). python overlay.py in.mp4 out.mp4 plan.json
plan: [[карточка.png, секунда, длительность]] — въезд справа 0,45 с с отскоком, уход вправо 0,35 с, «вжик» на въезде"""
import json, os, subprocess, sys
import numpy as np, cv2
IN, OUT, PL = sys.argv[1:4]; P = json.load(open(PL)); W, H, FPS = 1920, 1080, 30
X0, Y0 = 1350, 140          # левый верхний угол картинки карточки (с тенью 30 px): сама карточка с x 1380, y 170
CARDS = []
for it in P:
    f, t, du = it[:3]; x_, y_, an = (it[3:6] + [X0, Y0, 'right'][len(it) - 3:]) if len(it) > 3 else (X0, Y0, 'right')
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32); CARDS.append((im[..., :3], im[..., 3:] / 255, t, du, x_, y_, an))
def eo(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def back(x):  # отскок
    x = min(1, max(0, x)); c1 = 1.4; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '19', '-pix_fmt', 'yuv420p', 'v_only.mp4'], stdin=subprocess.PIPE)
k = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    T = k / FPS; k += 1
    act = [c for c in CARDS if c[2] <= T < c[2] + c[3]]
    if act:
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        for c, a, t, du, bx, by, an in act:
            d = T - t; h, w = a.shape[:2]; x, y = bx, by
            if an == 'right':
                if d < 0.45: x = int(W + (bx - W) * back(d / 0.45))
                elif d > du - 0.35: x = int(bx + (W - bx) * eo((d - du + 0.35) / 0.35))
            else:   # снизу вверх
                if d < 0.45: y = int(H + (by - H) * back(d / 0.45))
                elif d > du - 0.3: y = int(by + (H - by) * eo((d - du + 0.3) / 0.3))
            x0c, y0c = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
            if x1 <= x0c or y1 <= y0c: continue
            aa = a[y0c - y:y1 - y, x0c - x:x1 - x]; cc = c[y0c - y:y1 - y, x0c - x:x1 - x]
            reg = fr[y0c:y1, x0c:x1].astype(np.float32); fr[y0c:y1, x0c:x1] = (cc * aa + reg * (1 - aa)).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
    else: enc.stdin.write(b)
enc.stdin.close(); enc.wait(); dec.wait()
# звук: вжик на каждом въезде
R = os.environ.get('REPO', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
WH = R + '/hf/pustaya2/snd/whoosh.wav'
args = ['ffmpeg', '-v', 'error', '-y', '-i', 'v_only.mp4', '-i', IN]; fc = []; mix = ['[1:a]']
for i, (_, _, t, *_r) in enumerate(CARDS):
    args += ['-i', WH]; ms = int(max(0, t - 0.05) * 1000)
    fc.append(f'[{i + 2}:a]volume=0.55,adelay={ms}|{ms},apad[w{i}]'); mix.append(f'[w{i}]')
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0[a]')
args += ['-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT]
subprocess.run(args, check=True); print('готово', k, 'кадров')
