#!/usr/bin/env python3
"""СК интервью (12.12.2026): кто говорит — по голосу, и где начинается речь.
Для каждого K.mov: точные слова (faster-whisper с VAD) → K.fw.json; голосовые отпечатки фраз (resemblyzer) и 2 кластера → K.diar.json
[[t0, t1, кластер], ...]. Какой кластер — Евгений, а какой Сергей, решает prep.py по движению рта (faces.json).
python golosa.py G H I ..."""
import json, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
from resemblyzer import VoiceEncoder
from sklearn.cluster import KMeans
m = WhisperModel('small', device='cpu', compute_type='int8'); enc = VoiceEncoder('cpu')
for k in sys.argv[1:]:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{k}.mov', '-vn', '-ac', '1', '-ar', '16000', f'{k}.16k.wav'], check=True)
    try:
        segs, _ = m.transcribe(f'{k}.16k.wav', language='ru', word_timestamps=True, vad_filter=True)
        W = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in segs for w in s.words]
    except Exception as ex:
        print('VAD не пошёл:', repr(ex)[:300], flush=True)
        segs, _ = m.transcribe(f'{k}.16k.wav', language='ru', word_timestamps=True)
        W = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in segs for w in s.words]
    json.dump(W, open(f'{k}.fw.json', 'w'), ensure_ascii=False)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{k}.16k.wav', '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    # фразы: слова подряд без паузы > 0.25 с, режем по 2 с
    ph = []
    for a, b, w in W:
        if ph and a - ph[-1][1] < 0.25 and b - ph[-1][0] < 2.0: ph[-1][1] = b
        else: ph.append([a, b])
    E, keep = [], []
    for a, b in ph:
        if b - a < 0.5: continue
        E.append(enc.embed_utterance(x[int(a * 16000):int(b * 16000)])); keep.append([a, b])
    E = np.array(E)
    lab = KMeans(2, n_init=10, random_state=0).fit_predict(E) if len(E) >= 4 else np.zeros(len(E), int)
    out = [[round(a, 3), round(b, 3), int(c)] for (a, b), c in zip(keep, lab)]
    json.dump(out, open(f'{k}.diar.json', 'w'))
    dur = [sum(b - a for a, b, c in out if c == i) for i in (0, 1)]
    print(k, 'слов', len(W), 'фраз', len(out), 'длительность по кластерам', [round(v) for v in dur], flush=True)
