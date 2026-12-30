# proverka_kopii.py копия.mp4 skan.json лист.jpg — в копии не осталось запрещённых плашек; кадры въезда, середины и концовки глазами
import sys, json, subprocess, cv2, numpy as np
V, SK, L = sys.argv[1:4]; j = json.load(open(SK)); fps = j['fps']; c = cv2.VideoCapture(V); N = int(c.get(7)); t = []
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pravila as P
for s in [s for s in j['plashki'] if s['n'] >= 120 and s['imya'] in P.NELZYA]:
    a = s['ot'] * fps; b = s['do'] * fps
    if s['vid'] == 'pl': t += [a - 15 + k * 3 for k in range(9)] + [(a + b) / 2] + [b - 1 + k * 3 for k in range(10)]
    else: t += [a - 16 + k * 3 for k in range(18)] + [N - 40, N - 3]
K = []; nuz = sorted({min(N - 1, max(0, int(x))) for x in t}); i = 0
while True:
    ok, f = c.read()
    if not ok: break
    if i in nuz: q = cv2.resize(f, (216, 384), interpolation=cv2.INTER_AREA); cv2.putText(q, f'{i / fps:.2f}', (4, 376), 0, .7, (0, 255, 255), 2); K.append(q)
    i += 1
while len(K) % 10: K.append(np.zeros((384, 216, 3), np.uint8))
if K: cv2.imwrite(L, np.vstack([np.hstack(K[n:n + 10]) for n in range(0, len(K), 10)]), [1, 82])
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', V, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('громкость', [x.strip() for x in m.splitlines() if x.strip().startswith('I:')][-1:], 'кадров', i)
from faster_whisper import WhisperModel
zv = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-sseof', '-14', '-i', V, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
ss, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(zv, language='ru', beam_size=2); r = ' '.join(s.text.strip() for s in ss)
print('КОНЕЦ КОПИИ:', r); print('ОСТАЛОСЬ ЗАПРЕЩЁННОЕ В РЕЧИ:', P.slova(r)) if P.slova(r) else None
