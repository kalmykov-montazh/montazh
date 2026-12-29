# skan.py ролик.mp4 папка_итога — какие рекламные плашки и концовка в готовом ролике, речь целиком, лист кадров
import sys, os, json, subprocess, glob
import cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
V, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
cv2.setNumThreads(4); S = cv2.SIFT_create(700); BF = cv2.BFMatcher()
def opis(p, w):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 4: im = (im[:, :, :3] * (im[:, :, 3:] / 255.0)).astype(np.uint8)
    z = w / im.shape[1]; g = cv2.cvtColor(cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    return S.detectAndCompute(g, None) + (g.shape,)
BAZA = [('pl', os.path.basename(p)[:-4], opis(p, 540)) for p in sorted(glob.glob(R + '/plashki_muse/png/*.png'))]
BAZA += [('ves', os.path.basename(p)[:-4], opis(p, 540)) for p in sorted(glob.glob(R + '/montazh97/p4/plashki_ves/*.jpg'))]
def ishi(g):
    k, d = S.detectAndCompute(g, None); luch = None
    if d is None or len(k) < 20: return None
    for vid, imya, (k0, d0, sh) in BAZA:
        para = [m for m in BF.knnMatch(d0, d, k=2) if len(m) == 2 and m[0].distance < 0.7 * m[1].distance]
        if len(para) < 12: continue
        a = np.float32([k0[m[0].queryIdx].pt for m in para]); b = np.float32([k[m[0].trainIdx].pt for m in para])
        M, ok = cv2.estimateAffinePartial2D(a, b, ransacReprojThreshold=2.5)
        n = int(ok.sum()) if M is not None else 0
        if n >= 12 and (luch is None or n > luch[0]):
            luch = (n, vid, imya, round(float(M[0, 0]) , 4), round(float(M[0, 2]) * 2, 1), round(float(M[1, 2]) * 2, 1))
    return luch
c = cv2.VideoCapture(V); fps = c.get(5); N = int(c.get(7)); dur = N / fps; shag = max(1, int(round(fps / 2))); naid = []; list_ = []; i = 0
while True:
    ok = c.grab()
    if not ok: break
    if i % shag == 0:
        _, f = c.retrieve(); m = cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA)
        l = ishi(cv2.cvtColor(m, cv2.COLOR_BGR2GRAY)); t = i / fps
        if l: naid.append((round(t, 2),) + l)
        if i % (shag * 4) == 0 or t > dur - 6 and i % (shag * 2) == 0:
            q = cv2.resize(m, (216, 384)); cv2.putText(q, f'{t:.0f}', (5, 25), 0, .8, (0, 255, 255), 2); list_.append(q)
    i += 1
seg = []
for x in naid:
    if seg and seg[-1]['imya'] == x[3] and seg[-1]['vid'] == x[2] and x[0] - seg[-1]['do'] < 1.6: seg[-1]['do'] = x[0]; seg[-1]['n'].append(x[1]); seg[-1]['gde'].append(x[4:])
    else: seg.append({'vid': x[2], 'imya': x[3], 'ot': x[0], 'do': x[0], 'n': [x[1]], 'gde': [x[4:]]})
for s in seg: s['gde'] = [float(np.median([g[j] for g in s['gde']])) for j in range(3)]; s['n'] = max(s['n'])
while len(list_) % 10: list_.append(np.zeros_like(list_[0]))
cv2.imwrite(O + '/list.jpg', np.vstack([np.hstack(list_[j:j + 10]) for j in range(0, len(list_), 10)]), [1, 80])
from faster_whisper import WhisperModel
w = WhisperModel('medium', device='cpu', compute_type='int8'); zv = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)  # сами: новая версия av ломает чтение файла
ss, _ = w.transcribe(zv, language='ru', word_timestamps=True, beam_size=2, condition_on_previous_text=False)
rech = [[round(q.start, 2), round(q.end, 2), q.text.strip()] for s_ in ss for q in (s_.words or [])]
json.dump({'dlina': round(dur, 2), 'fps': fps, 'plashki': seg, 'rech': rech}, open(O + '/skan.json', 'w'), ensure_ascii=False)
print(os.path.basename(V), round(dur, 1), [(s['vid'], s['imya'], s['ot'], s['do'], s['n'], s['gde']) for s in seg], '|', ' '.join(q[2] for q in rech[-28:]))
