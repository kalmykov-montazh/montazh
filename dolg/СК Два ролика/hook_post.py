#!/usr/bin/env python3
"""СК интервью (11.12.2026): начало как во всех лонгах — 3 куска с плёнкой по бокам и перемотка назад (hookB.py),
потом сам ролик. python hook_post.py plan2.json prep out.mp4 out2.mp4 → сдвигает prep/subs.srt и prep/toc.txt, пишет hook_len.txt"""
import json, os, re, subprocess, sys, numpy as np
P = json.load(open(sys.argv[1]))['hookB']; PR = sys.argv[2]; SRC = sys.argv[3]; OUT = sys.argv[4]
H_ = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f'{PR}/edl.json')); SP = D['speed']; SR = 48000
off1 = []; o = 0
for k, s, e in D['edl']: off1.append(o); o += e - s
def out_t(k, t):
    for (kk, s, e), of in zip(D['edl'], off1):
        if kk == k and s - 0.3 <= t < e: return (of + max(0, t - s)) / SP
    raise SystemExit(f'кусок {k} {t} не в ролике')
run = lambda *a: subprocess.run(list(a), check=True)
def wav(path, ss=None, t=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', f'{ss:.3f}', '-t', f'{t:.3f}'] if ss is not None else []) + ['-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
pcs = []; aud = []
os.makedirs('hk/th', exist_ok=True)
for i, p in enumerate(P['pieces']):
    a, b = out_t(p['k'], p['a']), out_t(p['k'], p['b']); d = b - a
    run('ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{d + 0.25:.3f}', '-i', SRC, '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', f'hk/p{i}.mp4')
    pcs.append({'clip': f'p{i}.mp4', 't0': 0, 't1': round(d, 3), 'num': p['num'], 'cap': p['cap']}); aud.append(wav(SRC, a, d))
    print('кусок', i, p['k'], round(a, 2), round(b, 2), flush=True)
dur = D['body']
for j in range(36):
    run('ffmpeg', '-v', 'error', '-y', '-ss', f'{dur * (j + 0.5) / 36:.2f}', '-i', SRC, '-frames:v', '1', '-vf', 'scale=640:-2', f'hk/th/{j:02d}.png')
json.dump({'pieces': pcs, 'speed': 1.0, 'rewind': P.get('rewind', 1.1), 'rw_from': int(dur), 'body': '', 'body_t0': 0, 'body_dur': 0},
          open('hk/pieces.json', 'w'), ensure_ascii=False)
run('bash', '-c', f'cd hk && python "{H_}/hookB.py" pieces.json hook.mp4')
marks = json.load(open('hk/hook.mp4.marks.json'))
L = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'hk/hook.mp4'], capture_output=True, text=True).stdout)
# звук: голос кусков, «вжик» на каждой смене, перемотка — голос задом ×8 тихо + обратный «вжик»
N = int(round(L * SR)); mix = np.zeros((N, 2), np.float32)
def whoosh(dd=0.3):
    n = int(dd * SR); x = np.random.randn(n).astype(np.float32); y = np.zeros(n, np.float32); c = 0.0
    f = np.linspace(0.02, 0.35, n) ** 1.5
    for j in range(n): c += f[j] * (x[j] - c); y[j] = c
    env = np.sin(np.linspace(0, np.pi, n)) ** 2; y = y * env; y /= np.abs(y).max() + 1e-6
    return np.stack([y, y], 1) * 0.28
def add(t, a):
    i0 = int(t * SR); a = a[:max(0, N - i0)]; mix[i0:i0 + len(a)] += a
allv = []
for i, a in enumerate(aud):
    fa = np.ones((len(a), 1), np.float32); n = int(0.02 * SR); fa[:n, 0] = np.linspace(0, 1, n); fa[-n:, 0] = np.linspace(1, 0, n)
    add(marks[i], a * fa); add(max(0, marks[i] - 0.05), whoosh(0.3)); allv.append(a)
rw0 = marks[len(aud)]; rwl = L - rw0
rv = np.concatenate(allv)[::-1][::8][:int(rwl * SR)]
add(rw0, rv * 0.35); add(rw0, whoosh(rwl)[::-1] * 1.2); add(max(0, L - 0.25), whoosh(0.3))
mix = np.clip(mix, -0.98, 0.98)
open('hk/hook.f32', 'wb').write(mix.astype(np.float32).tobytes())
run('ffmpeg', '-v', 'error', '-y', '-i', 'hk/hook.mp4', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'hk/hook.f32', '-map', '0:v', '-map', '1:a',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'hk/hookA.mp4')
run('ffmpeg', '-v', 'error', '-y', '-i', 'hk/hookA.mp4', '-i', SRC, '-filter_complex',
    '[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1[v1];[0:a]aresample=48000[a0];[1:a]aresample=48000[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]',
    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT)
# сдвиг субтитров и глав
def ts(x):
    h, m, s = x.split(':'); s, ms = s.split(','); return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
def st(x): ms = int(round(x * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
srt = open(f'{PR}/subs.srt').read()
srt = re.sub(r'(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)', lambda m: f'{st(ts(m[1]) + L)} --> {st(ts(m[2]) + L)}', srt)
open(f'{PR}/subs.srt', 'w').write(srt)
toc = open(f'{PR}/toc.txt').read().strip().split('\n'); new = [toc[0]]
for ln in toc[1:]:
    if not re.match(r'\d\d:\d\d ', ln): new.append(ln); continue
    mm, ss_ = ln[:5].split(':'); t = int(mm) * 60 + int(ss_) + L; t = max(t, 11)
    new.append(f'{int(t) // 60:02d}:{int(t) % 60:02d}{ln[5:]}')
open(f'{PR}/toc.txt', 'w').write('\n'.join(new)); open('hook_len.txt', 'w').write(f'{L:.3f}')
print('НАЧАЛО', round(L, 2), 'с; метки', [round(x, 2) for x in marks], '\n' + '\n'.join(new), flush=True)
