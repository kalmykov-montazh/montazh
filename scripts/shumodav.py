#!/usr/bin/env python3
"""Шумодав DeepFilterNet 0.5.6 (решение Евгения 18.12.2026: ставить во всех роликах).
Чистит фон, верхние частоты голоса не режет (afftdn их срезал примерно на 10 дБ).
Программа качается с официальной страницы github.com/Rikorose/DeepFilterNet и сверяется по SHA-256.
Из кода: from shumodav import chistka; wav = chistka(видео_или_звук, 'чисто.wav', limit=12) — None, если не вышло.
Вручную: python3 scripts/shumodav.py вход выход.wav [предел_дБ]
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
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', b, '-af', f'apad=whole_dur={L:.4f}', '-c:a', 'pcm_s16le', out], check=True)
        return out
    except Exception as e:
        print('::warning::DeepFilterNet не сработал, чищу по-старому (afftdn):', str(e)[:300])
        return None

if __name__ == '__main__':
    r = chistka(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 12)
    print('готово:', r); sys.exit(0 if r else 1)
