#!/usr/bin/env python3
"""Шумодав DeepFilterNet 0.5.6 (решение Евгения 18.12.2026: ставить во всех роликах).
Чистит фон, верхние частоты голоса не режет (afftdn их срезал примерно на 10 дБ).
Программа качается с официальной страницы github.com/Rikorose/DeepFilterNet и сверяется по SHA-256.
Из кода: from shumodav import chistka; wav = chistka(видео_или_звук, 'чисто.wav', limit=12) — None, если не вышло.
Вручную: python3 scripts/shumodav.py вход выход.wav [предел_дБ]
С 23.12.2026 здесь же ГЛУШИТЕЛЬ ВДОХОВ (Евгений: «вдохи убирай, это очень важно»): шумодав принимает вдох за голос и оставляет его.
Он убавляет вдохи только в паузах между словами, слова не трогает. Выключить: VDOHI=0. В шумном месте (предел меньше 12 дБ) не работает: там в паузах говорит второй человек.
Длина и начало звука совпадают с исходником, поэтому тайминги и резы не сдвигаются."""
import hashlib, os, subprocess, sys, tempfile, urllib.request, wave
URL = 'https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-unknown-linux-musl'
SHA = '70775e251eee44c0f2451a1e833326cf8bcbbe304d3e7cd12851e6fce72ef7da'
BIN = os.path.join(os.path.expanduser('~'), '.cache', 'deep-filter-0.5.6')

def programma():
    ok = lambda p: os.path.exists(p) and hashlib.sha256(open(p, 'rb').read()).hexdigest() == SHA
    if not ok(BIN):
        os.makedirs(os.path.dirname(BIN), exist_ok=True)
        data = urllib.request.urlopen(URL, timeout=120).read()
        if hashlib.sha256(data).hexdigest() != SHA: raise RuntimeError('контрольная сумма DeepFilterNet не совпала')
        tmp = f'{BIN}.{os.getpid()}'
        with open(tmp, 'wb') as f: f.write(data)
        os.chmod(tmp, 0o755); os.replace(tmp, BIN)
    return BIN

def dlina(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

def hvosty(syr, chist):
    """Шумодав съедает тихие хвосты слов («двадцать», «Валенсии»). Возвращаем их из сырой записи: 0,30 с после голоса с плавным уходом и 0,08 с до него (18.12.2026)."""
    import numpy as np
    def rd(f):
        with wave.open(f) as w: return np.frombuffer(w.readframes(w.getnframes()), 'i2').reshape(-1, w.getnchannels()).astype(np.float32), w.getframerate()
    a, r = rd(syr); b, _ = rd(chist); h = r // 100; m = min(len(a), len(b)) // h * h; k = m // h
    L = lambda x: np.concatenate([20 * np.log10(np.sqrt((x[i:min(i + h * 6000, m), 0].reshape(-1, h) ** 2).mean(1)) + 1) for i in range(0, m, h * 6000)])
    la, lb = L(a), L(b); sp = lb > np.percentile(lb, 90) - 22
    if not sp.any(): return
    g = float(10 ** (np.median(lb[sp] - la[sp]) / 20)); w = np.zeros(k, np.float32); c = 99
    for i in range(k):
        c = 0 if sp[i] else c + 1
        if 0 < c <= 30: w[i] = min(1, (31 - c) / 14)
    c = 99
    for i in range(k - 1, -1, -1):
        c = 0 if sp[i] else c + 1
        if 0 < c <= 8: w[i] = max(w[i], min(1, (9 - c) / 4))
    w = np.convolve(w, np.ones(3) / 3, 'same')
    with wave.open(chist, 'wb') as o:
        o.setnchannels(b.shape[1]); o.setsampwidth(2); o.setframerate(r)
        for i in range(0, k, 3000):
            j = min(i + 3000, k); W = np.interp(np.arange(i * h, j * h), np.arange(k) * h + h / 2, w).astype(np.float32)[:, None]
            o.writeframes(np.clip(b[i * h:j * h] * (1 - W) + a[i * h:j * h] * g * W, -32768, 32767).astype('i2').tobytes())
        o.writeframes(b[m:].astype('i2').tobytes())
    print('хвосты слов возвращены, доля', round(float((w > .1).mean()) * 100), '%')

# ---------- ВДОХИ (23.12.2026). Пауза — это звук тише голоса на 17 дБ и больше, дольше 0,15 с. Затухающий конец слова остаётся до первого провала
# громкости, начало следующего слова — от последнего провала, шипящие (С, Ш, Щ, Х) по краям паузы не трогаются
import numpy as np
TISHE, DLINA, POL = 17, 15, 50   # порог «тише голоса», дБ; самая короткая пауза, сотые секунды; до какого уровня убавлять (дБ ниже голоса)

def priznaki(y, sr):
    h = sr // 100; m = len(y) // h; yy = np.pad(y, (h, 2 * h)); n = 2048 if sr <= 24000 else 4096; w = np.hanning(2 * h).astype(np.float32)
    fr = np.fft.rfftfreq(n, 1 / sr); lv = np.empty(m); hf = np.empty(m)
    for a in range(0, m, 2000):
        k = np.arange(a, min(m, a + 2000)); Z = np.abs(np.fft.rfft(yy[(k * h + h // 2)[:, None] + np.arange(2 * h)] * w, n)) ** 2
        Z[:, fr < 70] = 0; e = Z.sum(1) + 1e-12; lv[k] = 10 * np.log10(e / n / (w ** 2).sum() * 2 + 1e-12); hf[k] = Z[:, fr > 4000].sum(1) / e
    return lv, hf

def golos(lv):  # громкость голоса рядом: 90-я часть в окне 10 с (в длинной записи он говорит то громче, то тише)
    g0 = np.percentile(lv, 90); c = np.arange(0, len(lv) + 250, 250)
    v = [max(np.percentile(lv[max(0, i - 500):i + 500], 90), g0 - 10) for i in c]
    return np.interp(np.arange(len(lv)), c, v)

def pauzy(lv, hf):
    v = golos(lv); d = v - lv; q = d > TISHE; m = len(lv); R = []; i = 0
    while i < m:
        j = i
        while j < m and q[j]: j += 1
        if j - i >= DLINA:
            a, b = i, j
            if i > 0:       # хвост слова: до первого провала
                # 23.12.2026 04:20: тихое окончание («день|ги», 0,12 с на -45 дБ) идёт сразу за словом и кончается настоящей тишиной. Раньше оно считалось вдохом
                t = next((u for u in range(i, min(j, i + 26)) if d[u] >= 36), None)
                a = i + 1
                while a < min(b, i + 14) and (lv[a] < lv[a - 1] - .3 or hf[a] > .35) and d[a] < 36: a += 1
                a = max(a, t) if t is not None else a
                a += 1
            if j < m:       # начало следующего слова: от последнего провала
                b = j - 1
                while b > max(a, j - 14) and (lv[b - 1] < lv[b] - .3 or hf[b - 1] > .35) and d[b - 1] < 40: b -= 1
                b -= 2
            if b - a >= 6: R.append((a, b))
        i = max(j, i + 1)
    # тихие длинные С, Ш, Щ у края слова: почти весь звук выше 4 кГц (доля от 0,75; у вдоха она 0,1-0,5). Их не глушим (23.12.2026: съедалось «С» в «справочная»)
    z = shipyaschie(hf, d); Q = []
    for a, b in R:
        k = a
        while k < b:
            while k < b and z[k]: k += 1
            u = k
            while k < b and not z[k]: k += 1
            if k - u >= 6: Q.append((u, k))
    return Q, d

def shipyaschie(hf, d):
    z = np.zeros(len(hf), bool); q = (hf > .75) & (d < 42); i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i >= 4: z[max(0, i - 2):j + 2] = True
        i = max(j, i + 1)
    return z

def krivaya(y, sr):
    y = np.asarray(y, np.float32); h = sr // 100; lv, hf = priznaki(y, sr); R, d = pauzy(lv, hf); g = np.zeros(len(lv)); n = 0; mx = 0; T = []
    for a, b in R:
        k = np.minimum(0, d[a:b] - POL); g[a:b] = np.maximum(k, -34)
        gr = d[a:b]; s = int((gr < 34).sum())
        if s >= 8: n += 1; T.append((a / 100, b / 100, round(float(gr.min()))))
    g = np.minimum(g, 0); g = np.convolve(np.pad(g, 1, 'edge'), np.ones(3) / 3, 'valid')
    G = 10 ** (np.interp(np.arange(len(y)), np.arange(len(g)) * h + h / 2, g) / 20)
    return G.astype(np.float32), {'vdohov': n, 'mesta': T, 'pauz': len(R)}

def ubrat(y, sr):
    G, o = krivaya(y, sr); return np.asarray(y, np.float32) * G, o

def vdohi_wav(f):
    """Убрать вдохи прямо в wav-файле. Печатает, сколько убавлено."""
    with wave.open(f) as w: c, sr = w.getnchannels(), w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, c).astype(np.float32) / 32768
    G, o = krivaya(x.mean(1), sr)
    with wave.open(f, 'wb') as w: w.setnchannels(c); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x * G[:, None], -1, 1) * 32767).astype('<i2').tobytes())
    print('вдохи: убавлено', o['vdohov'], 'из', o['pauz'], 'пауз'); return o

def chistka(src, out, limit=12):
    try:
        prog = programma()
        with tempfile.TemporaryDirectory() as d:
            a = os.path.join(d, 'a.wav')
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-vn', '-af', 'aresample=48000:async=1:first_pts=0,highpass=f=70',
                            '-ac', '2', '-c:a', 'pcm_s16le', a], check=True)
            subprocess.run([prog, '-D', '-a', str(limit), '-o', os.path.join(d, 'o'), a], check=True, capture_output=True, timeout=3600)
            b = os.path.join(d, 'o', 'a.wav'); L = dlina(a)
            if abs(dlina(b) - L) > 0.2: raise RuntimeError(f'длина изменилась: {L:.2f} → {dlina(b):.2f} с')
            try: hvosty(a, b)
            except Exception as e: print('::warning::хвосты слов не вернулись:', str(e)[:200])
            if limit >= 12 and os.environ.get('VDOHI', '1') != '0':
                try: vdohi_wav(b)
                except Exception as e: print('::warning::вдохи не убраны:', str(e)[:200])
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', b, '-af', f'apad=whole_dur={L:.4f}', '-c:a', 'pcm_s16le', out], check=True)
        return out
    except Exception as e:
        print('::warning::DeepFilterNet не сработал, чищу по-старому (afftdn):', str(e)[:300])
        return None

if __name__ == '__main__':
    r = chistka(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 12)
    print('готово:', r); sys.exit(0 if r else 1)
