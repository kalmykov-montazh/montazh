# sdelat.py ролик.mp4 skan.json выход.mp4 папка_концовок [номер] — копия ролика для TikTok: запрещённая плашка и концовка голосом меняются на поездки.
# Картинку ролика и слова Евгения не трогаем. Концовка, где он говорит в камеру про юристов и т.п., программой не меняется: код 3 и «НУЖЕН ЕВГЕНИЙ».
import sys, os, json, subprocess, re
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
import pravila as P
W, H = 1080, 1920
def okno(imya):          # концовка во весь экран: тот же рисунок, что в scripts/montazh97/p3/compose4.py
    b = Image.open(f'{R}/montazh97/p4/plashki_ves/{imya}.jpg').convert('RGB')
    q = b.crop((40, 40, 1040, 740)).resize((2743, 1920), Image.LANCZOS).crop((830, 0, 1910, 1920)).filter(ImageFilter.GaussianBlur(24))
    q = Image.fromarray((np.array(q).astype(np.float32) * 0.5).astype(np.uint8)); w, h = 1010, int(1600 * 1010 / 1080)
    m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 104, fill=255)
    q.paste(b.resize((w, h), Image.LANCZOS), ((W - w) // 2, 110), m.resize((w, h), Image.LANCZOS)); return cv2.cvtColor(np.array(q), cv2.COLOR_RGB2BGR)
def plashka(imya, g):    # (картинка, прозрачность, x, y) на полном кадре
    z, x, y = g; im = Image.open(f'{R}/plashki_muse/png/{imya}.png').convert('RGBA'); im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
    a = np.array(im).astype(np.float32); return a[:, :, 2::-1], a[:, :, 3:] / 255, int(round(x)), int(round(y))
def kusok(sl, x, y):     # часть картинки, попавшая в кадр
    h, w = sl.shape[:2]; y0, y1, x0, x1 = max(0, y), min(H, y + h), max(0, x), min(W, x + w)
    return (y0, y1, x0, x1), sl[y0 - y:y1 - y, x0 - x:x1 - x]
def pohozh(f, st, al_, x, y):      # средняя разница с целиком стоящей старой плашкой
    (y0, y1, x0, x1), so = kusok(st, x, y); a = kusok(al_, x, y)[1][::4, ::4, 0] > .98; return float(np.abs(f[y0:y1:4, x0:x1:4].astype(np.float32) - so[::4, ::4]).mean(2)[a].mean())
def razgon(K, fony, st, al_, x, y, n):   # K — кадры разгона от полного к пустому; какая доля кадра прошла. Плашка въезжает и уходит за 0,3 с, сдвиг 40 точек (compose4.py)
    luch = (1e9, 0.0)
    for ph in np.arange(0, 1.01, .125):
        e = 0
        for i, f in enumerate(K):
            al = max(0, 1 - (i + ph) / n); dy = int(y - 40 * (1 - al)); (y0, y1, x0, x1), so = kusok(st, x, dy); a = kusok(al_, x, dy)[1][::4, ::4] * al; g = f[y0:y1:4, x0:x1:4].astype(np.float32)
            e += min(float(np.abs(g - (b[y0:y1:4, x0:x1:4] * (1 - a) + so[::4, ::4] * a)).mean()) for b in fony)
        if e < luch[0]: luch = (e, float(ph))
    return luch[1], luch[0] / max(1, len(K))
def main():
    V, SK, OUT, KON = sys.argv[1:5]; nom = int(sys.argv[5]) if len(sys.argv) > 5 else 0; j = json.load(open(SK)); fps = j['fps']; T = j['dlina']
    pl = [s for s in j['plashki'] if s['n'] >= 120 and 0.4 < s['gde'][0] < 1.2]; ves = [s for s in pl if s['vid'] == 'ves' and s['do'] > T - 1.5]; mal = [s for s in pl if s['vid'] == 'pl']
    konec = ves[-1] if ves else None; hvost = ' '.join(w[2] for w in j['rech'] if w[0] > (konec['ot'] - 0.6 if konec else T - 9)); hv = P.slova(hvost)
    zam_konec = bool(konec and (konec['imya'] in P.NELZYA or hv)); lico = [s for s in mal if s['do'] > T - 1.6]
    if not konec and (hv or any(s['imya'] in P.NELZYA for s in lico)): print('НУЖЕН ЕВГЕНИЙ: концовка в камеру', [s['imya'] for s in lico], hv, '|', hvost); sys.exit(3)
    zan = {s['imya'] for s in pl}; krug = [x for x in P.ZAMENY if x not in zan]; zm = {}
    for i, s in enumerate(mal):
        if s['imya'] in P.NELZYA: zm[id(s)] = krug[(nom + i) % len(krug)]
    nk = next((x for x in P.KONCOVKI[nom % len(P.KONCOVKI):] + P.KONCOVKI if x not in zan and x not in zm.values()), P.KONCOVKI[0]) if zam_konec else None
    print('меняю:', [(s['imya'], zm[id(s)], s['ot'], s['do']) for s in mal if id(s) in zm], 'концовка:', (konec or {}).get('imya'), '→', nk, hv)
    itog = {'bylo': [s['imya'] for s in pl], 'stalo': [zm.get(id(s), s['imya']) for s in mal] + ([nk or konec['imya']] if konec else []), 'zamena': bool(zm or nk)}
    json.dump(itog, open(OUT + '.json', 'w'), ensure_ascii=False)
    if not zm and not nk: return
    c = cv2.VideoCapture(V); N = int(c.get(7)); assert (int(c.get(3)), int(c.get(4))) == (W, H), 'не 1080x1920'
    raz = [(s, *plashka(s['imya'], s['gde']), plashka(zm[id(s)], s['gde'])[0]) for s in mal if id(s) in zm]
    okna = [(max(0, int((s['ot'] - 1.0) * fps)), min(N - 1, int((s['do'] + 1.0) * fps))) for s, *_ in raz]
    if nk: starE, novE = okno(konec['imya']).astype(np.float32), okno(nk).astype(np.float32); k0 = int((konec['ot'] - 1.1) * fps)
    # проход 1: фон до и после плашки, сила в каждом кадре, начало концовки
    buf = {}; i = 0
    fon = {}
    while True:
        ok, f = c.read()
        if not ok: break
        for q, (a, b) in enumerate(okna):
            if i == a: fon[q, 0] = f
            if i == b: fon[q, 1] = f
        if nk and i == k0: fon['e'] = f
        i += 1
    N = i; c.set(1, 0); sil = [{} for _ in raz]; ke = {}; i = 0; BUF = [{} for _ in raz]; hud = 0; n3 = 0.3 * fps
    while True:
        ok, f = c.read()
        if not ok: break
        for q, (a, b) in enumerate(okna):
            if a <= i <= b: BUF[q][i] = f[:, :].copy() if i % 1 == 0 and (i < raz[q][0]['ot'] * fps + 25 or i > raz[q][0]['do'] * fps - 25) else None
            if a <= i <= b: sil[q][i] = pohozh(f, *raz[q][1:3], *raz[q][3:5])
        if nk and i >= k0:
            d = starE[::6, ::6] - fon['e'][::6, ::6].astype(np.float32); r = f[::6, ::6].astype(np.float32) - fon['e'][::6, ::6]; ke[i] = float(np.clip((r * d).sum() / (d * d).sum(), 0, 1))
        i += 1
    for q, (a, b) in enumerate(okna):
        s, st, al_, x, y, nv = raz[q]; med = float(np.median([v for k, v in sil[q].items() if s['ot'] * fps + 6 <= k <= s['do'] * fps - 6] or [min(sil[q].values())])); por = med + 3; poln_ = [k for k, v in sil[q].items() if v < por]; F0, F1 = min(poln_), max(poln_)
        fony = [fon[q, 0].astype(np.float32), fon[q, 1].astype(np.float32)]; nn = int(n3) + 1; rezy = []; D_ = {}
        for zn, F in ((-1, F0), (1, F1)):
            KK = [BUF[q].get(F + zn * (k + 1)) for k in range(nn)]; KK = [k for k in KK if k is not None]
            ph, e = razgon(KK, fony, st, al_, x, y, n3); rezy.append((round(ph, 2), round(e, 1)))
            for k in range(nn):
                al = 1 - (k + ph) / n3 if len(KK) else 0
                if al > 0.01: D_[F + zn * (k + 1)] = (al, int(y - 40 * (1 - al)) - y)
        for k in range(F0, F1 + 1): D_[k] = (1, 0)
        hud = max(hud, med); print('плашка', s['imya'], 'стоит', round(F0 / fps, 2), round(F1 / fps, 2), 'разница', round(med, 1), 'разгон', rezy); sil[q] = D_; BUF[q] = None
    ie = None
    if nk:
        poln = min(i for i, k in ke.items() if k > 0.93); ie = poln
        while ie - 1 in ke and ke[ie - 1] > 0.04 and poln - ie < fps * 0.5: ie -= 1
        print('концовка с', round(ie / fps, 2), 'полная с', round(poln / fps, 2))
    if hud > 14: print('НЕ ТОЧНО легла замена, разница', round(hud, 1)); sys.exit(4)
    # звук: до концовки — как был, дальше готовый кусок
    if nk:
        zv = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        kz = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{KON}/{nk}.wav', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        t0 = ie / fps; slov = [w for w in j['rech'] if w[0] < t0 + 0.05]; r0 = int((t0 - 0.35) * 48000); okn = 960; g = zv[r0:int((t0 + 0.35) * 48000)].mean(1); en = [float((g[n:n + okn] ** 2).mean()) for n in range(0, len(g) - okn, 240)]
        rez = r0 + int(np.argmin(en)) * 240 + okn // 2; print('стык звука', round(rez / 48000, 2), 'тише', round(10 * np.log10(min(en) + 1e-12)), 'дБ; последние слова:', ' '.join(w[2] for w in slov[-5:]))
        n = 480; a = zv[:rez].copy(); a[-n:] *= np.linspace(1, 0, n)[:, None]; b = kz.copy(); b[:n] *= np.linspace(0, 1, n)[:, None]; z = np.vstack([a, b]); NN = int(np.ceil(len(z) / 48000 * fps)); z.astype(np.float32).tofile('/tmp/z.f32'); au = ['-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '/tmp/z.f32']
    else: NN = N; au = ['-i', V]
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', *au, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-maxrate', '14000k', '-bufsize', '28000k', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', '-map_metadata', '-1', OUT], stdin=subprocess.PIPE)
    c.set(1, 0); posl = None
    for i in range(NN):
        if nk and i >= ie:
            al = min(1.0, (i - ie) / (0.3 * fps)); f = novE.astype(np.uint8) if al >= 1 else cv2.addWeighted(posl, 1 - al, novE.astype(np.uint8), al, 0)
        else:
            ok, f = c.read()
            if not ok: f = posl.copy()
            posl = f
            for q, (a, b) in enumerate(okna):
                k, dy = sil[q].get(i, (0, 0))
                if k > 0:
                    s, st, al_, x, y, nv = raz[q]; (y0, y1, x0, x1), so = kusok(st, x, y + dy); no = kusok(nv, x, y + dy)[1]; aa = kusok(al_, x, y + dy)[1]
                    f = f.copy(); f[y0:y1, x0:x1] = np.clip(f[y0:y1, x0:x1] + k * aa * (no - so), 0, 255) if k < 1 else np.clip(f[y0:y1, x0:x1] * (1 - aa) + aa * no, 0, 255)
        enc.stdin.write(f.astype(np.uint8).tobytes())
    enc.stdin.close(); assert enc.wait() == 0; print('готово', OUT, round(NN / fps, 1), 'с вместо', T)
main()
