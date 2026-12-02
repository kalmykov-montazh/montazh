# Паузы внутри основы (02.12.2026, Евгений: «пауза на 1:49, я остановился, думал… почему пропустил?»).
# На шумной улице montage.py не видит тишину (шум почти как голос), кусок идёт целиком вместе с паузой.
# Этот скрипт ищет в основе тихие места по уровню шума самого ролика и вырезает их, сдвигая слова.
# Запуск: python3 pauzy_osnovy.py osnova.mp4 osnova_words.json out.mp4 out_words.json [мин_пауза=0.9] [оставить=0.25]
# Только найти, без резки: OUT = "-" (печатает список пауз).
import sys, json, subprocess
import numpy as np

V, WJ, OUT, OWJ = sys.argv[1:5]
MIN = float(sys.argv[5]) if len(sys.argv) > 5 else 0.9
KEEP = float(sys.argv[6]) if len(sys.argv) > 6 else 0.25
SR = 16000; ST = SR // 20   # 50 мс
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
D = len(a) / SR
r = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + ST] ** 2)) + 1e-9) for i in range(0, len(a) - ST, ST)])
rs = np.convolve(r, np.ones(7) / 7, mode='same')   # сглаживание 350 мс
floor, speech = np.percentile(rs, 10), np.percentile(rs, 85)
thr = floor + 0.4 * (speech - floor)
W = json.load(open(WJ, encoding='utf-8'))
starts = [w['s'] for w in W]
cuts = []
i = 0
while i < len(rs):
    if rs[i] < thr:
        j = i
        while j < len(rs) and rs[j] < thr: j += 1
        t0, t1 = i * ST / SR, j * ST / SR
        if t1 - t0 >= MIN and t0 > 0.3 and t1 < D - 0.3 and not any(t0 + 0.15 < s < t1 - 0.15 for s in starts):
            cuts.append((round(t0 + KEEP, 3), round(t1 - KEEP, 3)))
        i = j
    else:
        i += 1
# ручные места (нашла приёмка — ПАУЗА в готовом ролике): CUTS="116.5-117.2,…" на шкале основы
import os
if os.environ.get('CUTS'):
    cuts = sorted(cuts + [tuple(map(float, x.split('-'))) for x in os.environ['CUTS'].split(',') if x])
# соседние паузы, между которыми нет начала слова (шум машины посреди паузы), — одна пауза
m = []
for c in cuts:
    if m and c[0] - m[-1][1] < 1.2 and not any(m[-1][1] - KEEP < s < c[0] + KEEP for s in starts):
        m[-1] = (m[-1][0], c[1])
    else: m.append(c)
cuts = m
print(f'шум {floor:.1f} дБ, голос {speech:.1f} дБ, порог {thr:.1f} дБ; пауз: {len(cuts)}')
for c0, c1 in cuts: print(f'ПАУЗА {c0:.2f}–{c1:.2f} ({c1 - c0:.2f} с): {" ".join(w["w"] for w in W if c0 - 2 <= w["s"] <= c1 + 2)}')
if OUT == '-' or not cuts: sys.exit(0)
keep, t = [], 0.0
for c0, c1 in cuts: keep.append((t, c0)); t = c1
keep.append((t, D))
sel = '+'.join(f'between(t,{x:.3f},{y:.3f})' for x, y in keep)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', f"select='{sel}',setpts=N/FRAME_RATE/TB",
                '-af', f"aselect='{sel}',asetpts=N/SR/TB", '-c:v', 'libx264', '-crf', '15', '-preset', 'medium',
                '-c:a', 'aac', '-b:a', '192k', OUT], check=True)
def shift(t):
    s = 0.0
    for c0, c1 in cuts:
        if t >= c1: s += c1 - c0
        elif t > c0: return c0 - s
    return t - s
for w in W: w['s'] = round(shift(w['s']), 3); w['e'] = round(shift(w['e']), 3)
json.dump(W, open(OWJ, 'w', encoding='utf-8'), ensure_ascii=False)
print(f'вырезано {sum(c1 - c0 for c0, c1 in cuts):.2f} с')
