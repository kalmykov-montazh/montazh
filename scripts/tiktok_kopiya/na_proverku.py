# na_proverku.py — все копии для TikTok без отметки «проверено»: сверка с полным роликом и лист кадров, смотрит Claude (решение Евгения 30.12.2026 15:00: не на автомате).
# Сверка: звук до места замены тот же, что в полном ролике (слова не тронуты), стык в тишине, картинка вне плашек та же.
import os, sys, json, subprocess as S, cv2, numpy as np
sys.path.insert(0, os.environ['GITHUB_WORKSPACE'] + '/scripts/tiktok_kopiya'); import pravila as P
R = lambda *a: S.run(['rclone', *a], capture_output=True, text=True); os.makedirs('pics', exist_ok=True); o = open('pics/itog.txt', 'w'); ch, vs = int(sys.argv[1]), int(sys.argv[2]); L = []; nn = 0
def zvuk(f): return np.frombuffer(S.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
puti = [f'{K}/{l[:-len("/тикток.mp4")]}' for K in ('Брокер/К публикации', 'Брокер/Готовые') for l in sorted(R('lsf', 'montazh:' + K, '-R', '--files-only', '--max-depth', '4', '--include', 'тикток.mp4').stdout.splitlines())]
for i, d in enumerate(puti):
    if i % vs != ch: continue
    b = os.path.basename(d); z = json.loads(R('cat', f'montazh:{d}/тикток.json').stdout or '{}')
    if z.get('provereno') or not z.get('video'): continue
    S.run('rm -rf a; mkdir a', shell=True); R('copy', 'montazh:' + d, 'a', '--include', '!!!*.mp4', '--include', 'тикток.mp4'); R('copy', f'montazh:Брокер/работа/ТикТок копии/{b}', 'a', '--include', 'skan.json')
    f0 = next(('a/' + x for x in os.listdir('a') if x.startswith('!!!')), None)
    if not f0 or not os.path.exists('a/skan.json'): print(f'## {b} | НЕ СВЕРЕНО: нет ролика или разбора', file=o); continue
    j = json.load(open('a/skan.json')); A, B = zvuk(f0), zvuk('a/тикток.mp4'); n = 1600; k = 0; m = min(len(A), len(B)) // n; konec = m
    for q in range(m):                # первый кусок 0,1 с, где звук разошёлся
        x, y = A[q * n:q * n + n], B[q * n:q * n + n]; e = float(np.sqrt(((x - y) ** 2).mean())); s = float(np.sqrt((x ** 2).mean()))
        if e > max(.004, .25 * s): konec = q; break
    t = konec / 10; zam = konec < m - 3; st = B[max(0, int((t - .15) * 16000)):int((t + .15) * 16000)]; tih = min((20 * np.log10(np.sqrt((st[u:u + 320] ** 2).mean()) + 1e-9) for u in range(0, max(1, len(st) - 320), 160)), default=0)
    do = ' '.join(w[2] for w in j['rech'] if t - 3.5 < w[0] < t - .05) if zam else ''; ush = ' '.join(w[2] for w in j['rech'] if w[0] >= t - .05) if zam else ''
    cb, ca = cv2.VideoCapture('a/тикток.mp4'), cv2.VideoCapture(f0); fps = cb.get(5); N = int(cb.get(7)); pl = [s for s in j['plashki'] if s['n'] >= 120 and s['vid'] == 'pl' and s['imya'] in P.NELZYA]
    vr = []
    for s in pl[:2]: vr += [s['ot'] - .35, s['ot'] - .2, (s['ot'] + s['do']) / 2, s['do'] + .1, s['do'] + .3]
    if zam: vr += [t - .5, t - .1, t + .05, t + .15, t + .3, t + 1.5]
    vr = [v for v in vr if 0 <= v < N / fps][:14]; K = []; raz = 0
    for v in vr:
        cb.set(0, v * 1000); ok, f = cb.read(); K.append(cv2.resize(f, (135, 240), interpolation=cv2.INTER_AREA) if ok else np.zeros((240, 135, 3), np.uint8)); cv2.putText(K[-1], f'{v:.1f}', (3, 235), 0, .45, (0, 255, 255), 1)
    for v in np.arange(.5, (t if zam else N / fps) - .8, 1.5):     # вне плашек картинка та же
        if any(s['ot'] - .8 < v < s['do'] + .8 for s in pl): continue
        cb.set(0, v * 1000); ca.set(0, v * 1000); (o1, x), (o2, y) = cb.read(), ca.read()
        if o1 and o2: raz = max(raz, float(np.abs(x[::8, ::8].astype(int) - y[::8, ::8]).mean()))
    nn += 1; r = np.hstack(K + [np.zeros((240, 135, 3), np.uint8)] * (14 - len(K))); cv2.putText(r, f'{ch}-{nn}', (1890 - 80, 30), 0, .9, (0, 0, 255), 2); L.append(r)
    ok = raz < 6 and (not zam or tih < -40)
    print(f'## {ch}-{nn} {"СХОДИТСЯ" if ok else "СМОТРЕТЬ"} | {d} | картинка вне замены {raz:.1f} | ' + (f'замена с {t} с, тишина на стыке {tih:.0f} дБ | ДО: …{do} | УШЛО: {ush}' if zam else 'звук весь прежний'), file=o); o.flush()
for a in range(0, len(L), 7): cv2.imwrite(f'pics/{ch}_{a // 7}.jpg', np.vstack(L[a:a + 7]), [1, 80])
