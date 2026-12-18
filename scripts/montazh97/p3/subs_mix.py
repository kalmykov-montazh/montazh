# Субтитры «микс» — те же, что в основном монтаже (scripts/overlay.py, стиль mix):
# слова появляются по одному, у каждой фразы свой шрифт/размер/выравнивание, ключевые — крупнее и жёлтым.
import re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = 1080
F = '/home/claude/repo/fonts/'
M9, OSW, UNB, PLF = 'montserrat-900.ttf', 'oswald-700.ttf', 'unbounded-800.ttf', 'playfair-display-800.ttf'
SAFE_L = SAFE_R = 56
MIXSTY = [
    dict(fn=OSW, sz=118, col=(255, 214, 0), up=True, al='l'),
    dict(fn=M9, sz=64, col=(255, 255, 255), up=False, al='c'),
    dict(fn=UNB, sz=74, col=(255, 255, 255), up=True, al='r'),
    dict(fn=PLF, sz=86, col=(255, 214, 0), up=False, al='c'),
]
_fc = {}
def font(n, s):
    k = (n, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(F + n, s)
    return _fc[k]

def shadow_wrap(img, rad=10, off=(0, 6), alpha=120):
    pad = rad * 2 + max(abs(off[0]), abs(off[1]))
    big = Image.new('RGBA', (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 255)); sh.putalpha(a)
    big.paste(sh, (pad + off[0], pad + off[1]), sh)
    big = big.filter(ImageFilter.GaussianBlur(rad)); big.alpha_composite(img, (pad, pad))
    return big

def phrases(words, maxc=22):
    out, cur = [], []
    for w in words:
        if w['w'] in '—–-' and (cur or out): (cur or out[-1]).append(w); continue
        ends = bool(re.search(r'[.?!:,]$', w['w']))
        if cur and ((bool(cur[-1].get('hook')) != bool(w.get('hook'))) or (len(' '.join(x['w'] for x in cur + [w])) > maxc and not (ends and len(' '.join(x['w'] for x in cur + [w])) <= maxc + 9)) or w['s'] - cur[-1]['e'] > 0.35):
            out.append(cur); cur = []
        cur.append(w)
        if re.search(r'[.?!:]$', w['w']) or (w['w'].endswith(',') and len(' '.join(x['w'] for x in cur)) > 12):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def timed(words, keys, mix_y=(1420, 1380, 1460, 1400)):
    PH = phrases(words)
    PHT = [(p[0]['s'], (PH[i + 1][0]['s'] if i + 1 < len(PH) and PH[i + 1][0]['s'] - p[-1]['e'] < 0.6 else p[-1]['e'] + 0.25), p) for i, p in enumerate(PH)]
    return PHT

def norm(w): return re.sub(r'[^\wё]', '', w.lower())

_cache = {}
def sub_mix(ph, idx, upto, keys):
    key = (id(ph[0]), upto)
    if key in _cache: return _cache[key]
    iskey = lambda w: norm(w['w']) in keys or re.search(r'\d', w['w'])
    s = MIXSTY[idx % len(MIXSTY)]
    if any(iskey(w) for w in ph) and s['fn'] == M9: s = MIXSTY[0]
    toks = [(w['w'].upper() if s['up'] else w['w'], iskey(w)) for w in ph]
    lines, cur, curw = [], [], 0
    maxw = W - SAFE_L - SAFE_R - 40
    for t, k in toks:
        f = font(s['fn'], int(s['sz'] * (1.25 if k else 1)))
        while f.getlength(t) > maxw and f.size > 30: f = font(s['fn'], f.size - 6)
        ww = f.getlength(t + ' ')
        if cur and curw + ww > maxw: lines.append(cur); cur, curw = [], 0
        cur.append((t, k, f)); curw += ww
    if cur: lines.append(cur)
    hh = sum(max(f.size for _, _, f in l) * 1.05 for l in lines)
    im = Image.new('RGBA', (W, int(hh) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 20; n = 0
    for l in lines:
        lw = sum(f.getlength(t + ' ') for t, _, f in l)
        x = {'l': SAFE_L + 10, 'c': (W - lw) / 2, 'r': W - SAFE_R - 10 - lw}[s['al']]
        x = max(SAFE_L, min(x, W - SAFE_R - lw))
        lh = max(f.size for _, _, f in l) * 1.05
        for t, k, f in l:
            if n <= upto:
                col = (255, 214, 0) if k and s['col'] == (255, 255, 255) else ((255, 255, 255) if k else s['col'])
                d.text((x, y + lh * 0.82), t, font=f, fill=col, anchor='ls', stroke_width=max(3, f.size // 18), stroke_fill=(0, 0, 0))
            x += f.getlength(t + ' '); n += 1
        y += lh
    im = shadow_wrap(im.crop(im.getbbox() or (0, 0, 1, 1)))
    _cache[key] = im
    return im
