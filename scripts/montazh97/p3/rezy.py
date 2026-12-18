import os
# Подбор точек реза с проверкой распознаванием (правило 17.12.2026):
# начало куска — самый ранний рез, с которого кусок распознаётся ровно с нужного слова;
# конец — самый ранний рез после конца нужного слова, при котором слово распознаётся целиком.
import json, subprocess, sys, re, wave, numpy as np
W_CLI = os.environ.get('W_CLI','/home/claude/wcpp/build/bin/whisper-cli')
MODEL = os.environ.get('W_MODEL','/mnt/user-data/uploads/Монтаж!/Общее/ggml-small-q8_0.bin')

def load(wav):
    w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    n = len(a) // 160; fr = a[:n * 160].reshape(-1, 160)
    return a, 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)

def tr(wav, a, b):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0,a):.3f}', '-t', f'{b-max(0,a):.3f}', '-i', wav, '-af', 'apad=pad_dur=0.6,adelay=300', f'/tmp/rz{os.getpid()}.wav'])
    out = subprocess.run([W_CLI, '-m', MODEL, '-f', f'/tmp/rz{os.getpid()}.wav', '-l', 'ru', '-t', '2', '-nt', '-bs', '1', '-bo', '1', '-ac', '768'], capture_output=True, text=True).stdout
    return ' '.join(out.split())

def norm(s): return re.sub(r'[^а-яёa-z0-9 ]', '', s.lower().replace('ё', 'е')).split()

def same(a, b):
    a, b = a.lower().replace('ё', 'е'), b.lower().replace('ё', 'е')
    k = min(4, len(a), len(b))
    return a[:k] == b[:k]

def minima(db, t0, t1, floor):
    out = []
    i0, i1 = max(1, int(t0 * 100)), min(len(db) - 2, int(t1 * 100))
    for i in range(i0, i1):
        if db[i] <= db[i - 1] and db[i] <= db[i + 1] and db[i] < floor + 14:
            out.append(i / 100)
    return out

def start_cut(wav, db, floor, guess, first_words):
    cands = minima(db, guess - 1.0, guess + 0.5, floor)
    for c in cands:
        t = norm(tr(wav, c, c + 2.0))
        if t and same(t[0], first_words[0]) and (len(first_words) < 2 or len(t) < 2 or same(t[1], first_words[1])):
            return c, ' '.join(t[:4])
    return None, None

def end_cut(wav, db, floor, guess, last_words):
    cands = minima(db, guess - 0.3, guess + 1.0, floor)
    for c in cands:
        t = norm(tr(wav, c - 2.2, c))
        if t and same(t[-1], last_words[-1]) and len(t[-1]) >= len(last_words[-1]) - 1:
            # дотянуть до ближайшей тишины, чтобы не срезать хвост согласной
            j = int(c * 100)
            while j < min(len(db) - 1, int((c + 0.12) * 100)) and db[j + 1] < db[j]: j += 1
            return j / 100, ' '.join(t[-4:])
    return None, None

if __name__ == '__main__':
    d = sys.argv[1]
    plan = json.load(open(f'{d}/plan.json'))   # [[i0,i1], ...] по ow.json
    W = json.load(open(f'{d}/ow.json'))
    a, db = load(f'{d}/osn.wav'); floor = float(np.percentile(db, 8))
    segs = []
    for i0, i1 in plan:
        fw = [W[i0]['w'].strip('.,?!—-«»'), W[i0 + 1]['w'].strip('.,?!—-«»') if i0 + 1 <= i1 else '']
        lw = [W[i1]['w'].strip('.,?!—-«»')]
        s, ts = start_cut(f'{d}/osn.wav', db, floor, W[i0]['s'], [x for x in fw if x])
        e, te = end_cut(f'{d}/osn.wav', db, floor, W[i1]['e'], lw)
        print(f'[{i0}-{i1}] {fw}..{lw}: начало {s} «{ts}» | конец {e} «{te}»', flush=True)
        segs.append([s, e])
    json.dump(segs, open(f'{d}/segs_body.json', 'w'))
