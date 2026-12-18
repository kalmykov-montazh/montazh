#!/usr/bin/env python3
"""Автомонтаж сырого вертикального ролика Евгения.
python3 montage.py raw.mp4 outdir
Делает: words.json, cut-план, два видео (2 строки / по словам), обложку, субтитры .srt
"""
import json, os, re, subprocess, sys

RAW, OUT = sys.argv[1], sys.argv[2]
MODEL = os.environ.get('WMODEL', '/home/claude/edit/model.bin')
SPEED = 1.2
# 29.11.2026 (Евгений, распаковка балисы): скорость можно задать для одного ролика — поле "speed" в novyj/<ключ>.json
# (ключ = имя папки работы OUT) или переменная SPEED. Без них — как всегда 1.2.
try:
    _nj = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'novyj', os.path.basename(os.path.normpath(sys.argv[2])) + '.json')
    if os.environ.get('SPEED'): SPEED = float(os.environ['SPEED'])
    elif os.path.exists(_nj): SPEED = float(json.load(open(_nj, encoding='utf-8')).get('speed', 1.2))
except Exception: pass
# 02.12.2026 (разговорные ролики в кафе): шумный фон — тишина по звуку не находится, весь ролик одним куском и паузы не режутся.
# Порог тишины для одного ролика — поле "sil_db" в novyj/<ключ>.json (например -21) или переменная SIL_DB. Без них — как всегда -30.
SIL_DB = -30.0
try:
    if os.environ.get('SIL_DB'): SIL_DB = float(os.environ['SIL_DB'])
    elif os.path.exists(_nj): SIL_DB = float(json.load(open(_nj, encoding='utf-8')).get('sil_db', -30))
except Exception: pass
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
FONT = 'Inter Black'
PROMPT = 'Испания, Валенсия, ВНЖ, NIE, недвижимость. Всё, пошёл работать.'
FIX = {'толноценно': 'полноценно', 'магазинец': 'магазине', 'магазинде': 'магазине'}
# 05.11.2026: «субтитр» ловим только в галлюцинациях распознавания («Субтитры сделал…», «Редактор субтитров…»).
# Раньше выкидывался любой кусок со словом «субтитры» — в роликах про монтаж пропадали настоящие фразы.
JUNK = re.compile(r'^\W*субтитр\W*$|подпиш|продолжение следует|субтитры (сделал|создавал|подготовил|делал)|(редактор|автор|корректор) субтитр|субтитры (by|от)\b|спасибо за просмотр|^\W*(э+|м+|а+)\W*$', re.I)


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=isinstance(cmd, str), check=True, capture_output=True, text=True, **kw)


wav = f'{OUT}/a.wav'
sh(['ffmpeg', '-v', 'error', '-y', '-i', RAW, '-ar', '16000', '-ac', '1', wav])
dur = float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav]).stdout)

# цвет: телефон снимает HDR (HLG) — переводим в обычный цвет без бледности
trc = sh(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', RAW]).stdout.strip().strip(',').split(',')[0].strip()
TM = ('zscale=t=linear:npl=250,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=2,'   # 04.10.2026 (сверено со скрином оригинала из галереи): было npl=80/desat=0 — жёлто-оранжевая бледная картинка
      'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.06:saturation=1.15,') if trc in ('arib-std-b67', 'smpte2084') else ''
COVER = os.environ.get('COVER', '')          # «СТРОКА1|СТРОКА2|СТРОКА3»
COVER_HL = os.environ.get('COVER_HL', '')    # слово жёлтым
TITLE_SEC = float(os.environ.get('TITLE_SEC', '3.5'))   # надпись обложки в начале: 3,5 с (03.10.2026: 2,6 с не успевал прочитать)
GRADE = os.environ.get('GRADE', '')   # без добавленной сочности — цвет как в оригинале
TM = TM + GRADE

# 1. паузы по звуку
log = subprocess.run(['ffmpeg', '-i', wav, '-af', f'silencedetect=noise={SIL_DB:g}dB:d=0.22', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
sil = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
chunks, cur = [], 0.0
for a, b in sil:
    if a - cur > 0.12:
        chunks.append([cur, a])
    cur = b
if dur - cur > 0.12:
    chunks.append([cur, dur])
PADL, PADR = 0.06, 0.10
chunks = [[max(0, a - PADL), min(dur, b + PADR)] for a, b in chunks]

# 2. распознаём каждый кусок отдельно
from pywhispercpp.model import Model
m = Model(MODEL, n_threads=os.cpu_count(), print_progress=False, print_realtime=False,
          redirect_whispercpp_logs_to=None)
CACHE = f'{OUT}/asr_cache.json'
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
prev = ''
plan = []
for i, (a, b) in enumerate(chunks):
    cw = f'{OUT}/c.wav'
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', wav, '-af', 'apad=pad_dur=0.4', cw])
    key = f'{a:.3f}-{b:.3f}'
    if key not in cache:
        segs = m.transcribe(cw, language='ru', token_timestamps=True, max_len=1, split_on_word=True,
                            initial_prompt=(PROMPT + ' ' + prev)[-200:])
        cache[key] = [(s.t0 / 100, s.t1 / 100, s.text.strip()) for s in segs if s.text.strip()]
        json.dump(cache, open(CACHE, 'w'), ensure_ascii=False)
    ws = cache[key]
    text = ' '.join(w for _, _, w in ws)
    if not ws or JUNK.search(text) or (b - a < 0.35 and len(text) < 4) or len(ws) / (b - a) > 6.5:
        plan.append({'a': a, 'b': b, 'text': text, 'keep': False, 'why': 'шум/э'})
        continue
    # растягиваем слова на реальную длину речи внутри куска
    t0, t1 = ws[0][0], ws[-1][1]
    s0, s1 = PADL, (b - a) - PADR
    k = (s1 - s0) / max(0.01, t1 - t0)
    if os.environ.get('ALIGNED'):   # время слов уже точное (align.py, DTW) — не растягиваем
        t0, s0, k = 0.0, 0.0, 1.0
    words = []
    for x0, x1, w in ws:
        w = FIX.get(w.strip('.,?!').lower(), None) and w.replace(w.strip('.,?!'), FIX[w.strip('.,?!').lower()]) or w
        words.append({'w': w, 's': a + s0 + (x0 - t0) * k, 'e': a + s0 + (x1 - t0) * k})
    plan.append({'a': a, 'b': b, 'text': text, 'keep': True, 'words': words})
    prev = text

# 2б. обрезать конец куска после N-го слова (неудачный дубль внутри куска): TRIM='{"ключ куска": N}' (04.10.2026)
for k_, n_ in json.loads(os.environ.get('TRIM', '{}')).items():
    for p in plan:
        if p['keep'] and f"{p['a']:.3f}-{p['b']:.3f}" == k_ and 0 < n_ < len(p['words']):
            p['b'] = p['words'][n_]['s'] - 0.04
            p['words'] = p['words'][:n_]
            p['text'] = ' '.join(w['w'] for w in p['words'])
        # 31.10.2026: отрицательное N — срезать первые |N| слов куска (связка или кусок без контекста в начале)
        elif p['keep'] and f"{p['a']:.3f}-{p['b']:.3f}" == k_ and n_ < 0 and -n_ < len(p['words']):
            p['a'] = max(p['a'], p['words'][-n_]['s'] - 0.04)
            p['words'] = p['words'][-n_:]
            p['text'] = ' '.join(w['w'] for w in p['words'])

# 2в. 12.11.2026 (перезапуски пачки 2): вырезать слова ИЗ СЕРЕДИНЫ куска — файл cut.json в папке работы:
# {"ключ куска": [[i, j], ...]} — выбросить слова i..j-1 (j = null — до конца куска). Кусок делится на части,
# граница — начало первого выброшенного / следующего оставленного слова. Номера слов — по тексту из fixes.json.
_CUTF = f'{OUT}/cut.json'
if os.path.exists(_CUTF):
    _CUTS = json.load(open(_CUTF)); _new = []
    for p in plan:
        k_ = f"{p['a']:.3f}-{p['b']:.3f}"
        if not (p['keep'] and k_ in _CUTS):
            _new.append(p); continue
        ws = p['words']; drop = set()
        for i_, j_ in _CUTS[k_]: drop.update(range(i_, len(ws) if j_ is None else j_))
        runs, cur = [], []
        for n_, w_ in enumerate(ws):
            if n_ in drop:
                if cur: runs.append(cur); cur = []
            else: cur.append((n_, w_))
        if cur: runs.append(cur)
        for r in runs:
            i0, i1 = r[0][0], r[-1][0]
            q = dict(p); q['words'] = [w_ for _, w_ in r]
            q['a'] = p['a'] if i0 == 0 else max(p['a'], ws[i0]['s'] - 0.04)
            q['b'] = p['b'] if i1 == len(ws) - 1 else min(p['b'], ws[i1 + 1]['s'] - 0.04)
            q['text'] = ' '.join(w_['w'] for w_ in q['words']); _new.append(q)
        print('вырезано из куска', k_, ':', ' | '.join(' '.join(ws[n_]['w'] for n_ in sorted(drop) if a_ <= n_ < b_) for a_, b_ in [(x, len(ws) if y is None else y) for x, y in _CUTS[k_]]))
    plan = _new

# 3. оговорки: кусок, который начинается так же, как следующий, = неудачный дубль
def norm(t):
    return re.sub(r'[^\w ]', '', t.lower().replace('ё', 'е')).split()
FILL = {'а', 'и', 'ну', 'вот', 'так', 'но', 'э', 'эм', 'это', 'то'}
def core(ws):   # без «а/и/ну…» в начале: «А я сейчас…» = «Я сейчас…» (11.10.2026)
    k = 0
    while k < len(ws) - 1 and ws[k] in FILL: k += 1
    return ws[k:]
kept = [p for p in plan if p['keep']]
for i in range(len(kept) - 1):
    for j in (i + 1, i + 2):   # дубль может идти через короткий кусок-оговорку
        if j >= len(kept) or (j == i + 2 and kept[i + 1]['b'] - kept[i + 1]['a'] > 1.0): break
        x, y = core(norm(kept[i]['text'])), core(norm(kept[j]['text']))
        n = min(3, len(x), len(y))
        if n >= 2 and x[:n] == y[:n]:
            for q in range(i, j):
                kept[q]['keep'] = False; kept[q]['why'] = 'повтор/оговорка'
            break
kept = [p for p in plan if p['keep']]

# 3б. Утверждено 05.10.2026 (Евгений, после пробы на «Выборы и аренда»): голос с первого кадра и обрыв сразу после «работать» — всегда.
# Слова для цвета и наезда — файл slova.json в папке работы (Claude кладёт slova/<ключ>.json в хранилище перед рендером).
PROBA = json.load(open(f'{OUT}/slova.json')) if os.path.exists(f'{OUT}/slova.json') else {}
# 28.10.2026 (Евгений): новый стиль (2Н) — настройки ролика из novyj/<ключ>.json (SPEC):
# "zoom" — базовое увеличение только для этого ролика (по умолчанию 1.0, кадр как снят);
# "punch" — слова для резких наездов (по умолчанию — "keys")
SPECJ = json.load(open(os.environ['SPEC'], encoding='utf-8')) if os.environ.get('SPEC') and os.path.exists(os.environ['SPEC']) else {}
if SPECJ and not PROBA.get('punch'):
    PROBA['punch'] = [str(k).lower() for k in (SPECJ.get('punch') or SPECJ.get('keys') or [])]
# "waves": 0…1 — сила волн и наездов (29.10.2026: «Год в Испании» в полный рост — при волне голова уходила под плашки, ставим 0)
WSCALE = float(SPECJ.get('waves', 1)) if SPECJ else 1.0
if SPECJ.get('zoom') and not os.environ.get('ZMAX'):
    os.environ['ZMAX'] = str(SPECJ['zoom'])
if os.environ.get('NO_TRIM_EDGES'): kept_edges = False
else: kept_edges = True
# 04.11.2026 (Евгений): «практически во всех роликах срезано первое слово, теряются буквы».
# whisper ставит начало слова поздно (тихие «с», «ш», «ф» он не слышит), а мы резали за 0,03 с до него.
# Теперь ищем настоящее начало голоса по громкости: от начала слова идём назад, пока звук громче тишины,
# и оставляем ещё 0,15 с запаса. Так же для начала каждого куска (там тоже мог срезаться первый звук).
import wave as _wave, numpy as _np
try:
    with _wave.open(wav) as _wf: _A = _np.frombuffer(_wf.readframes(_wf.getnframes()), _np.int16).astype(_np.float32) / 32768
    _FR = 160   # 10 мс
    _DB = 20 * _np.log10(_np.sqrt(_np.add.reduceat(_A[:len(_A) // _FR * _FR] ** 2, _np.arange(0, len(_A) // _FR * _FR, _FR)) / _FR) + 1e-9)
    _FLOOR = float(_np.percentile(_DB, 10))
except Exception as e_:
    _DB = None; print('onset skip', e_)
# 05.11.2026 (Евгений, «Учиться монтажу не нужно»): в начале слышно кряхтение перед первым словом.
# Начинаем прямо со слова: запас 0,05 с, назад по громкости не дальше 0,25 с и никогда не раньше конца
# выброшенного куска («кхм», «э», команда «заново»), который стоит перед словом.
LEAD = float(os.environ.get('LEAD', '0.05'))
def floor_before(t):
    return max([c['b'] for c in plan if not c.get('keep') and c['b'] <= t + 0.01], default=0.0)
def onset(t, limit=0.25):
    # самое раннее место перед t (не дальше limit), где ещё идёт звук этого слова; дальше — тишина
    if _DB is None: return t - LEAD
    k = min(int(t * 100), len(_DB)); k0 = max(0, k - int(limit * 100)); thr = _FLOOR + 8   # 10.11.2026: слово у самого конца звука — не выходить за массив
    while k > k0 and _DB[k - 1] > thr: k -= 1
    return k / 100 - LEAD
if kept_edges and kept:
    f0 = kept[0]
    if f0['words']: f0['a'] = max(0.0, floor_before(f0['words'][0]['s']), min(f0['words'][0]['s'] - LEAD, onset(f0['words'][0]['s'])))
    for p_ in kept[1:]:
        if p_['words']: p_['a'] = max(0.0, floor_before(p_['words'][0]['s']), min(p_['a'], onset(p_['words'][0]['s'])))
    for i_ in range(1, len(kept)):   # куски не должны залезать друг на друга
        kept[i_]['a'] = max(kept[i_]['a'], kept[i_ - 1]['b'])
    l0 = kept[-1]
    if l0['words']: l0['b'] = min(l0['b'], l0['words'][-1]['e'] + 0.25)
    print('lead', LEAD, 'start', round(f0['a'], 3))
    print('slova', json.dumps(PROBA, ensure_ascii=False))
    print('slova', json.dumps(PROBA, ensure_ascii=False))

# 4. таймлайн результата
t = 0.0
for p in kept:
    p['o'] = t
    for w in p['words']:
        w['os'] = (t + w['s'] - p['a']) / SPEED
        w['oe'] = (t + w['e'] - p['a']) / SPEED
    t += p['b'] - p['a']
total = t / SPEED
json.dump(plan, open(f'{OUT}/plan.json', 'w'), ensure_ascii=False, indent=1)
if os.environ.get('ASR_ONLY'):   # облако, этап 1: только распознать и разложить на куски, без рендера (04.10.2026)
    with open(f'{OUT}/текст.txt', 'w') as f_:
        for p in plan:
            f_.write(f"{p['a']:.3f}-{p['b']:.3f}\t{'+' if p['keep'] else '-'}\t{p['text']}\n")
    sys.exit(0)
words = [w for p in kept for w in p['words']]
words = [w for w in words if w['w'].strip() not in ('-', '—', '–')]   # тире в субтитрах не показываем


# 4б. где лицо: глаза, центр, подбородок (медиана по кадрам)
import cv2, statistics as st_
HAAR = os.environ.get('HAAR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'haar.xml'))
cc = cv2.CascadeClassifier(HAAR)
fx = []
allf = []   # все находки по кадрам (04.10.2026)
for tt in [x / 10 for x in range(10, int(dur * 10) - 10, 25)]:
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{tt:.2f}', '-i', RAW, '-frames:v', '1', '-vf',
        f'{TM}scale={W//2}:{H//2}:force_original_aspect_ratio=increase,crop={W//2}:{H//2}', f'{OUT}/fr.png'])
    g = cv2.cvtColor(cv2.imread(f'{OUT}/fr.png'), cv2.COLOR_BGR2GRAY)
    f = cc.detectMultiScale(g, 1.1, 5, minSize=(30, 30))   # 04.10.2026: шортсы в полный рост
    allf.append([((x + w / 2) / (W / 2), (y + 0.42 * h) / (H / 2), (y + h) / (H / 2), h / (H / 2)) for x, y, w, h in f])
for fr in allf:
    if fr: fx.append(max(fr, key=lambda d: d[3]))   # самое крупное, как было; при ошибке — подсказка FACE
if os.environ.get('FACE'):   # ручная подсказка «CX,EYE» (доли кадра), если детектор всё же ошибся
    _cx, _ey = map(float, os.environ['FACE'].split(','))
    fx = [d for fr in allf for d in fr if abs(d[0] - _cx) < 0.08 and abs(d[1] - _ey) < 0.05] or [(_cx, _ey, _ey + 0.06, 0.08)]
if fx:
    CX = st_.median(a[0] for a in fx); EYE = st_.median(a[1] for a in fx); CHIN = st_.median(a[2] for a in fx) + 0.02
else:
    CX, EYE, CHIN = 0.5, 0.40, 0.55
HN = st_.median(a[3] for a in fx) if fx else 0.25   # высота лица в долях кадра
EYE_T = 0.40                                  # куда ставим глаза
# 28.10.2026 (Евгений): базового увеличения нет — кадр как снят, лицо не двигаем насильно (NATURAL).
# Увеличение только по просьбе для конкретного ролика: ZMAX / "zoom" в novyj — тогда по-старому, глаза на 40%.
NATURAL = not os.environ.get('ZMAX')
ZB = 1.0 if NATURAL else min(float(os.environ['ZMAX']), max(1.0, (1 - 0.45) / max(0.05, 1 - EYE)))   # больше 1.15 — мыло
ANC = min(CHIN + 0.02, 0.95)   # NATURAL: приближаем к точке под подбородком — лицо растёт вверх, субтитры не наезжают
# 04.11.2026 (Евгений): покачивание влево-вправо убрано для всех новых роликов — «как будто я шатаюсь». Зум больше-меньше остаётся.
# Было 0.03 (доля ширины при полном приближении). Вернуть — только по слову Евгения.
SWAY = float(os.environ.get('SWAY', '0'))
LEVELS = [ZB, ZB * 1.06, ZB * 1.12]
def ycrop(z): return min(max((ANC * (z - 1)) if NATURAL else (EYE * z - EYE_T), 0), z - 1)
chin_out = max(CHIN * z - ycrop(z) for z in LEVELS)
SUB_MV = int(max(int(H * 0.25), H * (1 - chin_out - 0.03) - 110))   # низ субтитров не ниже 75% высоты: ниже надписи TikTok
json.dump({'chin_px': round((CHIN * ZB - ycrop(ZB)) * H), 'natural': NATURAL}, open(f'{OUT}/sub.json', 'w'))   # overlay.py ставит субтитры под подбородок
HEAD_PX = (max(0.0, EYE - 0.72 * HN) * ZB - ycrop(ZB)) * H   # макушка С ВОЛОСАМИ в первом кадре, px (04.10.2026: было 0.54 — надпись садилась на волосы)
CTA_Y = int(os.environ.get('CTA_Y', '250'))   # центр плашки-призыва: высоко над головой, лоб и очки не закрывать
json.dump({'CX': float(CX), 'EYE': float(EYE), 'HN': float(HN), 'n': len(fx)}, open(f'{OUT}/face.json', 'w'))   # для cover.py, если там лицо не найдётся
if os.environ.get('FACE_ONLY'): sys.exit(0)
print('face', dict(CX=round(CX, 3), EYE=round(EYE, 3), CHIN=round(CHIN, 3), ZB=round(ZB, 2), SUB_MV=SUB_MV, CTA_Y=CTA_Y, n=len(fx)))

# 5. зумы: смена крупности на каждой склейке после конца предложения + плавный наезд на хуке
cuts = []
z = 1.0
segs_z = []
for i, p in enumerate(kept):
    st = p['o'] / SPEED
    if i == 0:
        segs_z.append((st, 'hook'))
    elif re.search(r'[.?!]$', kept[i - 1]['text'].strip()):
        z = 1.14 if z == 1.0 else 1.0
        segs_z.append((st, z))
zexpr = '1.0'
for st, zz in reversed(segs_z):
    if zz == 'hook':
        continue
    zexpr = f'if(gte(t,{st:.3f}),{zz},{zexpr})'
hook_end = segs_z[1][0] if len(segs_z) > 1 else 3
zexpr = f'if(lt(t,{hook_end:.3f}),1+0.10*t/{hook_end:.3f},{zexpr})'

# 6. субтитры
def ts(x):
    x = max(0, x); h = int(x // 3600); mi = int(x % 3600 // 60); s = x % 60
    return f'{h}:{mi:02d}:{s:05.2f}'

def clean(w):
    # 02.11.2026: запятую и точку между цифрами оставляем (28,87 евро; 6,5; 14,5%) — раньше выходило «2887»
    # точку между буквами тоже оставляем (Hotels.com, Booking.com) — раньше выходило «Hotelscom»
    w = re.sub(r'(?<!\d),|,(?!\d)|(?<!\w)\.|\.(?!\w)', '', w).replace('…', '')
    return w

HDR = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{FONT},74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,6,2,2,90,90,{SUB_MV},1
Style: Kar,{FONT},84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,3,0,1,7,3,2,150,150,{SUB_MV},1
Style: Credit,{FONT},30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,3,6,0,1,0,0,0,1
Style: Num,{FONT},150,&H0000E1FF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,10,5,8,40,40,250,1
Style: TitleY,{FONT},92,&H000C0C0C,&H000C0C0C,&H0000D6FF,&H0000D6FF,0,0,0,0,100,100,0,0,3,20,0,8,50,50,110,1
Style: TitleW,{FONT},92,&H000C0C0C,&H000C0C0C,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,3,20,0,8,50,50,110,1
Style: Cta,{FONT},82,&H00FFFFFF,&H00FFFFFF,&H00000000,&HC8000000,0,0,0,0,100,100,0,0,3,26,0,5,90,90,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

# фразы: режем по знакам препинания и по длине
phr, curp = [], []
for w in words:
    curp.append(w)
    txt = ' '.join(clean(x['w']) for x in curp)
    if re.search(r'[.?!,]$', w['w']) or len(txt) > 30 or len(curp) >= 6:
        phr.append(curp); curp = []
if curp: phr.append(curp)

def two_lines(ws):
    s = [clean(x['w']) for x in ws]
    if len(' '.join(s)) <= 18 or len(s) < 2:
        return ' '.join(s)
    best = min(range(1, len(s)), key=lambda i: abs(len(' '.join(s[:i])) - len(' '.join(s[i:]))))
    return ' '.join(s[:best]) + r'\N' + ' '.join(s[best:])

# Утверждено 05.10.2026: слова по смыслу красным/зелёным всё время, пока на экране (не больше 6 за ролик)
COLW = {}
if True:
    def _hit(w, stems): return any(clean(w['w']).lower().strip('?!«»"').startswith(s) for s in stems)
    for w in words:
        if len(COLW) >= 6: break
        if w['os'] < (TITLE_SEC if COVER else 0): continue
        if _hit(w, PROBA.get('red', [])): COLW[id(w)] = r'&H00303BFF&'
        elif _hit(w, PROBA.get('green', [])): COLW[id(w)] = r'&H0050D82E&'
    print('colored', [clean(w['w']) for w in words if id(w) in COLW])
evA, evB = [], []
for i, ws in enumerate(phr):
    st = ws[0]['os']; en = phr[i + 1][0]['os'] if i + 1 < len(phr) else ws[-1]['oe'] + 0.3
    en = min(en, ws[-1]['oe'] + 0.6)
    evA.append(f'Dialogue: 0,{ts(st)},{ts(en)},Sub,,0,0,0,,{{\\fad(60,0)}}{two_lines(ws).upper()}')
    # по словам: короткие группы по 3 слова, активное слово жёлтое и чуть крупнее
    groups, cg = [], []
    for x in ws:
        if cg and (len(' '.join(clean(y['w']) for y in cg + [x])) > 17 or len(cg) >= 3):
            groups.append(cg); cg = []
        cg.append(x)
    if cg: groups.append(cg)
    for gi, g in enumerate(groups):
        gend = groups[gi + 1][0]['os'] if gi + 1 < len(groups) else en
        for j, w in enumerate(g):
            ws_ = w['os']; we_ = g[j + 1]['os'] if j + 1 < len(g) else gend
            parts = []
            gl = sum(len(clean(x['w'])) * (1.3 if id(x) in COLW else 1) for x in g) + len(g) - 1   # цветное слово крупнее — шире строка
            fz = min(100, int(1200 / gl)) if gl > 12 else 100
            for jj, x in enumerate(g):
                tx = clean(x['w']).upper()
                cc_ = COLW.get(id(x))
                big = 130 if cc_ else 100   # цветное слово на 30% крупнее (Евгений 05.10.2026)
                if jj == j:
                    sz = fz * (big + 12) // 100
                    parts.append(r'{\c' + (cc_ or r'&H0000E1FF&') + r'\fscx%d\fscy%d}' % (sz, sz) + tx + r'{\c&H00FFFFFF&\fscx%d\fscy%d}' % (fz, fz))
                elif cc_:
                    sz = fz * big // 100
                    parts.append(r'{\c' + cc_ + r'\fscx%d\fscy%d}' % (sz, sz) + tx + r'{\c&H00FFFFFF&\fscx%d\fscy%d}' % (fz, fz))
                else:
                    parts.append(tx)
            fit = r'{\fscx%d\fscy%d}' % (fz, fz) if fz < 100 else ''
            pop = r'{\fscx92\fscy92\t(0,90,\fscx100\fscy100)}' if j == 0 and not fit else ''
            line = ' '.join(parts)
            evB.append(f'Dialogue: 0,{ts(ws_)},{ts(we_)},Kar,,0,0,0,,{fit}{pop}' + line)


# 5б. зум волнами: плавно приблизил за N секунд, плавно вернул за M (как ключи в CapCut)
WAVES = [(5, 1.09), (3, 1.0), (8, 1.12), (4, 1.0), (6, 1.08), (3, 1.0), (7, 1.11), (4, 1.0)] if not NATURAL else [(4, 1.10), (3, 1.02), (6, 1.13), (3, 1.0), (5, 1.08), (3, 1.03), (6, 1.12), (4, 1.0)]   # кадрирование как в утверждённом стиле (Евгений 03.10.2026: «верни кадрирование»); чёткость держит CRF 16
keys = [(0.0, ZB)]   # (время, крупность)
k = 0
while keys[-1][0] < total:
    d, m_ = WAVES[k % len(WAVES)]
    keys.append((keys[-1][0] + d, ZB * m_)); k += 1

# Утверждено 05.10.2026: резкий наезд +8% за 0,15 с на 3–5 ключевых словах, держится до конца фразы (~1 с), потом плавно назад
PUNCH = []
if words and words[0]['os'] < 1.0 and os.environ.get('FIRST_PUNCH', '1') != '0':   # 28.10.2026: резкий наезд на первом слове хука
    PUNCH.append((words[0]['os'] + 0.02, words[0]['os'] + 0.9))
if PROBA.get('punch'):
    pend = {id(w): ws[-1]['oe'] for ws in phr for w in ws}
    for w in words:
        if len(PUNCH) >= 5: break
        if w['os'] < (TITLE_SEC + 0.3 if COVER else 0.5) or w['os'] > total - 3: continue
        if not _hit(w, PROBA.get('punch', [])): continue
        if PUNCH and w['os'] - PUNCH[-1][0] < 5: continue
        PUNCH.append((w['os'], min(max(w['os'] + 0.8, pend[id(w)]), w['os'] + 1.4)))
    print('punch', [(round(a, 1), round(b, 1)) for a, b in PUNCH])
json.dump([round(a, 3) for a, b in PUNCH], open(f'{OUT}/punch.json', 'w'))   # для звуков «вжух» в overlay.py
def punch_at(t):
    for a, b in PUNCH:
        if a <= t <= b: return 1 + 0.08 * WSCALE * min(1, (t - a) / 0.15)
        if b < t < b + 0.45: return 1 + 0.08 * WSCALE * (1 - ease((t - b) / 0.45))
    return 1.0

# картинка в картинке: PIP=pip.json {"from": raw_t, "to": raw_t, "segs": [{"file","ss","crop","credit"}]}
PIP = json.load(open(os.environ['PIP'])) if os.environ.get('PIP') else None
def raw2out(rt):
    for p in kept:
        if p['a'] - 0.01 <= rt <= p['b'] + 0.01:
            return (p['o'] + rt - p['a']) / SPEED
    nxt = [p for p in kept if p['a'] >= rt]
    return nxt[0]['o'] / SPEED if nxt else total
PIP_S = PIP_E = -1
PW, PH, PB, PX, PY = 588, 441, 6, (W - 600) // 2, 24
if PIP:
    PIP_S, PIP_E = raw2out(PIP['from']), raw2out(PIP['to'])
    if COVER: PIP_S = max(PIP_S, TITLE_SEC + 0.15)   # не накладывать на надпись обложки
    print('pip', round(PIP_S, 2), round(PIP_E, 2))

# плашки (06.10.2026, проба на «АВТО Срок украинских номеров»): slova.json "cards": [{"file": "plashki/<ключ>/a1.png", "from": raw_t, "to": raw_t}]
# PNG рисует scripts/plashki.py. Плашка сверху над головой, подряд идущие — без мигания (затухание только на краях группы).
CARDS = []
if PROBA.get('cards'):
    from PIL import Image as _Im
    # макушка при самом крупном плане (волна + наезд) — голова выше всего, px
    HEAD_MIN = min((EYE * z - ycrop(z) - 0.72 * HN * z) * H for z in LEVELS[:2])   # самая крупная волна (+12%) и наезд короткие — их не считаем (07.10.2026)
    _avail = HEAD_MIN - 30 - 110
    for c in PROBA['cards']:
        w_, h_ = _Im.open(c['file']).size
        a_, b_ = raw2out(c['from']), raw2out(c['to'])
        if COVER: a_ = max(a_, TITLE_SEC + 0.15)
        if b_ - a_ < 0.3: continue
        CARDS.append({'file': c['file'], 's': a_, 'e': b_, 'w': w_, 'h': h_})
    CS = 1.0
    for i, c in enumerate(CARDS):
        c['fi'] = i == 0 or CARDS[i - 1]['e'] < c['s'] - 0.05
        c['fo'] = i == len(CARDS) - 1 or CARDS[i + 1]['s'] > c['e'] + 0.05
        cs_ = min(1.0, max(float(PROBA.get('card_min', 0.6)), _avail / c['h']))   # своя крупность: высокая плашка уменьшается, чтобы не залезть на голову
        c['sw'], c['sh'] = int(c['w'] * cs_) // 2 * 2, int(c['h'] * cs_) // 2 * 2
        c['x'], c['y'] = (W - c['sw']) // 2, 110
    print('cards', len(CARDS), 'w', [c['sw'] for c in CARDS], 'head_min', int(HEAD_MIN), [(round(c['s'], 1), round(c['e'], 1)) for c in CARDS])
def in_card(t, pad=0.5):
    return any(c['s'] - pad <= t <= c['e'] + 0.3 for c in CARDS)

# всплывающие цифры
NUM = {'один': 1, 'одна': 1, 'два': 2, 'две': 2, 'три': 3, 'четыре': 4, 'пять': 5, 'шесть': 6, 'семь': 7,
       'восемь': 8, 'девять': 9, 'десять': 10, 'двадцать': 20, 'тридцать': 30, 'сто': 100, 'тысяча': 1000}
UNITS = re.compile(r'^(месяц|год|лет|раз|евро|дн|недел|час|минут|процент|тысяч|сот)', re.I)
pops = []
lw = [clean(w['w']).lower().strip('?!') for w in words]
for i, w in enumerate(lw):
    label = None
    if re.fullmatch(r'[abвб][12]', w, re.I):
        label = w.upper().replace('В', 'B').replace('Б', 'B')
    elif re.fullmatch(r'\d+([.,]\d+)?%?', w):
        unit = lw[i + 1] if i + 1 < len(lw) and UNITS.match(lw[i + 1]) else ''
        label = (w + ' ' + unit).strip()
    elif w in NUM:
        unit = ''
        if i + 1 < len(lw) and UNITS.match(lw[i + 1]): unit = lw[i + 1]
        elif i >= 2 and UNITS.match(lw[i - 2]) and lw[i - 1] in ('на', 'по', 'за'): unit = lw[i - 2]
        elif i >= 1 and UNITS.match(lw[i - 1]): unit = lw[i - 1]
        if unit: label = f'{NUM[w]} {unit}'
    elif w == 'год' and i >= 1 and lw[i - 1] in ('через', 'прошёл', 'прошел'):
        label = '1 год'
    if label:
        st = words[i]['os']
        if COVER and st < TITLE_SEC + 0.2:
            continue
        if PIP_S - 0.5 <= st <= PIP_E + 0.3:   # сверху окошко с видео
            continue
        if in_card(st):   # сверху плашка
            continue
        if pops and (st - pops[-1][0] < 0.5 or (pops[-1][1] == label and st - pops[-1][0] < 3)):
            continue
        pops.append((st, label))
evN = []
for st, label in pops:
    evN.append(f'Dialogue: 1,{ts(st)},{ts(st + 1.2)},Num,,0,0,0,,'
               r'{\fscx40\fscy40\t(0,140,\fscx115\fscy115)\t(140,240,\fscx100\fscy100)\fad(0,200)}' + label.upper())

# призыв в конце: на последних словах перед «Всё, пошёл работать»
CTA = os.environ.get('CTA', 'Было так же?\\NНапишите в комментариях')
CTA_SEC = 5.0 if 'описани' in CTA.lower() else 2.6   # призыв «полное видео, ссылка в описании» — 5 с, чтобы успели прочитать (04.10.2026)
evC = [f'Dialogue: 2,{ts(max(0, total - CTA_SEC))},{ts(total)},Cta,,0,0,0,,'
       r'{\an5\pos(540,'+str(CTA_Y)+r')\fscx60\fscy60\t(0,160,\fscx100\fscy100)}' + CTA]

evT = []
nT = len(COVER.split('|')) if COVER else 0
TBLK = (nT - 1) * 132 + 115                    # высота блока надписи, px
TSC = min(1.0, max(0.7, (HEAD_PX - 30 - 110) / TBLK)) if nT else 1.0   # не влезает над головой — уменьшаем шрифт (не ниже 70%)
TTOP = int(max(110, min(HEAD_PX - 30 - TBLK * TSC, 640 - TBLK * TSC)))   # над волосами; голова высоко — можно задеть волосы; голова низко — надпись остаётся в верхней трети (низ не ниже ~640 px), с пробелом до головы (04.10.2026)
print('ttop', TTOP, 'scale', round(TSC, 2), 'head', int(HEAD_PX))
if COVER:   # как обложка: жёлтые плашки, строка с ключевым словом — на белой, текст чёрный, ровно
    for i, ln in enumerate(COVER.split('|')):
        st_name = 'TitleW' if COVER_HL and any(w.strip('?!.,') == COVER_HL for w in ln.split()) else 'TitleY'
        evT.append(f'Dialogue: 3,{ts(0)},{ts(TITLE_SEC)},{st_name},,0,0,0,,' + r'{\an8\pos(540,' + str(int(TTOP + i * 132 * TSC)) + r')\fscx' + str(int(TSC * 100)) + r'\fscy' + str(int(TSC * 100)) + r'\fad(0,250)}' + ln)
# плашка-призыв в середине ролика (06.10.2026, серия СК): slova.json "mid": "СТРОКА1|СТРОКА2|…", последняя строка — на белой
MID = PROBA.get('mid', '')
if MID:
    MID_SEC = float(PROBA.get('mid_sec', 4.0))
    _lm = MID.split('|'); _bm = (len(_lm) - 1) * 132 + 115
    _sm = min(1.0, max(0.7, (HEAD_PX - 30 - 110) / _bm)); _tm = int(max(110, min(HEAD_PX - 30 - _bm * _sm, 640 - _bm * _sm)))
    _want = total * float(PROBA.get('mid_at', 0.45))
    _starts = [ws[0]['os'] for ws in phr if TITLE_SEC + 2 < ws[0]['os'] < total - CTA_SEC - MID_SEC - 2]
    _free = [x for x in _starts if not any(c['s'] - 1 < x + MID_SEC and x < c['e'] + 1 for c in CARDS)]   # не на плашку по тексту (07.10.2026)
    _starts = _free or _starts
    mst = min(_starts, key=lambda x: abs(x - _want)) if _starts else _want
    print('mid', round(mst, 2), MID_SEC)
    def _t0(e):   # начало события ASS в секундах
        h, m, x = e.split(',')[1].split(':'); return int(h) * 3600 + int(m) * 60 + float(x)
    evN = [e for e in evN if not (mst - 1.3 < _t0(e) < mst + MID_SEC)]   # всплывающие цифры не налезают на плашку
    for i, ln in enumerate(_lm):
        evT.append(f'Dialogue: 3,{ts(mst)},{ts(mst + MID_SEC)},{"TitleW" if i == len(_lm) - 1 else "TitleY"},,0,0,0,,' + r'{\an8\pos(540,' + str(int(_tm + i * 132 * _sm)) + r')\fscx' + str(int(_sm * 100)) + r'\fscy' + str(int(_sm * 100)) + r'\fad(200,250)}' + ln)
evP = []
if PIP:
    t0_ = PIP_S
    for sg in PIP['segs']:
        d_ = sg['dur']
        evP.append(f'Dialogue: 4,{ts(t0_)},{ts(min(PIP_E, t0_ + d_))},Credit,,0,0,0,,' + r'{\an1\pos(' + f'{PX + PB + 8},{PY + PH + PB - 8}' + r')}' + sg['credit'])
        t0_ += d_
        if t0_ >= PIP_E: break
    evT += evP
for name, ev in (('A', evA), ('B', evB)):
    open(f'{OUT}/subs_{name}.ass', 'w').write(HDR + '\n'.join(ev + evN + evC + evT) + '\n')

# srt на всякий случай
with open(f'{OUT}/subs.srt', 'w') as f:
    for i, ws in enumerate(phr, 1):
        st, en = ws[0]['os'], ws[-1]['oe']
        def st_(x): return f'{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(x*1000%1000):03d}'
        f.write(f"{i}\n{st_(st)} --> {st_(en)}\n{' '.join(clean(x['w']) for x in ws)}\n\n")


# 7. сборка видео: каждый кадр отдельно — лицо по центру, плавный зум
import numpy as np, math
FPS = 30   # входное видео тоже приводится к 30 кадрам/с (fps= перед select): 22.10.2026 сырые с r_frame_rate=120 при реальных 30 давали ускоренное видео и стоп-кадр
TRANS = 0.5   # длительность плавного перехода крупности, сек
def ease(x):
    x = min(1, max(0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)
def zoom_at(t):
    return 1 + (_zoom_at(t) - 1) * WSCALE
def _zoom_at(t):
    for (t0, z0), (t1, z1) in zip(keys, keys[1:]):
        if t <= t1:
            return z0 + (z1 - z0) * ease((t - t0) / (t1 - t0))
    return keys[-1][1]
sel = '+'.join(f'between(t,{p["a"]:.3f},{p["b"]:.3f})' for p in kept)
# проход 1: лицо на каждом 3-м кадре в маленьком размере, потом сильное сглаживание (~2 с)
SW, SH_ = W // 4, H // 4
def fq(p):   # путь в фильтре ffmpeg: запятая в имени ролика ломала граф (04.10.2026, «13 Facebook молчал, а потом…»)
    return "'" + p.replace('\\', '/').replace("'", "'\\\\''") + "'"
p1 = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', RAW, '-filter_complex',
    f"[0:v]fps={FPS},select='{sel}',setpts=N/FRAME_RATE/TB,setpts=PTS/{SPEED},fps={FPS},"
    f"{TM}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},scale={SW}:{SH_}[v]", '-map', '[v]',
    '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
det = []
n = 0
_prev = None; _mv = [(0.0, 0.0)]   # 28.10.2026: стабилизация — сдвиг кадра к кадру (фазовая корреляция по маленьким кадрам)
_win = None
while True:
    buf = p1.stdout.read(SW * SH_)
    if len(buf) < SW * SH_: break
    _g32 = np.frombuffer(buf, np.uint8).reshape(SH_, SW).astype(np.float32)
    if _prev is not None:
        if _win is None: _win = cv2.createHanningWindow((SW, SH_), cv2.CV_32F)
        (_dx, _dy), _resp = cv2.phaseCorrelate(_prev, _g32, _win)
        if _resp < 0.05 or abs(_dx) > SW * 0.08 or abs(_dy) > SH_ * 0.08: _dx = _dy = 0.0   # не верим: смена сцены, блик
        _mv.append((_mv[-1][0] + _dx * 4, _mv[-1][1] + _dy * 4))
    _prev = _g32
    if n % 3 == 0:
        g = np.frombuffer(buf, np.uint8).reshape(SH_, SW)
        f = cc.detectMultiScale(g, 1.1, 5, minSize=(20, 20))
        if len(f):   # ближайшее к найденному лицу, а не самое крупное; далёкие находки — листва (04.10.2026)
            x, y, w, h = min(f, key=lambda r: abs((r[0] + r[2] / 2) * 4 - CX * W) + abs((r[1] + 0.42 * r[3]) * 4 - EYE * H))
            if abs((x + w / 2) * 4 - CX * W) < W * 0.2 and abs((y + 0.42 * h) * 4 - EYE * H) < H * 0.12:
                det.append((n, (x + w / 2) * 4, (y + 0.42 * h) * 4))
    n += 1
p1.wait()
NF = n
fxs = np.full(NF, CX * W); fys = np.full(NF, EYE * H)
# стабилизация (Евгений 28.10.2026: включена всегда, нужна — сглаживаем): тряска = путь камеры минус плавный путь (~1,2 с)
STX = np.zeros(NF); STY = np.zeros(NF); STAB_Z = 1.0
if os.environ.get('STAB', '1') != '0' and len(_mv) == NF and NF > FPS * 2:
    _tr = np.array(_mv)
    _s = FPS * 1.2; _k = np.exp(-0.5 * (np.arange(-3 * int(_s), 3 * int(_s) + 1) / _s) ** 2); _k /= _k.sum(); _p = len(_k) // 2
    _sm = np.stack([np.convolve(np.pad(_tr[:, i], _p, mode='edge'), _k, mode='valid') for i in (0, 1)], 1)
    _c = _sm - _tr
    _jit = float(np.sqrt((_c ** 2).sum(1)).mean())
    if _jit > 2.0:   # пикселей полного кадра: штатив ~0,5, с рук на ходу 4–15
        _c = np.clip(_c, -W * 0.02, W * 0.02)
        STX, STY = _c[:, 0], _c[:, 1]
        STAB_Z = 1 + min(0.04, 2 * float(np.percentile(np.abs(_c), 98)) / W + 0.004)
    print('stab', round(_jit, 1), 'px', 'вкл' if STAB_Z > 1 else 'не нужна', round(STAB_Z, 3))
if det:
    dn = np.array([d[0] for d in det]); dx = np.array([d[1] for d in det]); dy = np.array([d[2] for d in det])
    # выбрасываем выбросы (ошибки детектора)
    ok = (abs(dx - np.median(dx)) < W * 0.2) & (abs(dy - np.median(dy)) < H * 0.12)
    dn, dx, dy = dn[ok], dx[ok], dy[ok]
    fxs = np.interp(np.arange(NF), dn, dx); fys = np.interp(np.arange(NF), dn, dy)
    sig = FPS * 1.0
    kx = np.exp(-0.5 * (np.arange(-3 * int(sig), 3 * int(sig) + 1) / sig) ** 2); kx /= kx.sum()
    pad = len(kx) // 2
    fxs = np.convolve(np.pad(fxs, pad, mode='edge'), kx, mode='valid')
    fys = np.convolve(np.pad(fys, pad, mode='edge'), kx, mode='valid')

# 28.10.2026: баланс белого и яркость — по 8 кадрам ролика, мягко (в разумных пределах), COLOR=0 — выключить
CLUT = None
if os.environ.get('COLOR', '1') != '0':
    try:
        _sw, _sh = 216, 384
        _pc = subprocess.run(['ffmpeg', '-v', 'error', '-i', RAW, '-vf', f"fps={8 / max(dur, 1):.4f},{TM}scale={_sw}:{_sh}:force_original_aspect_ratio=increase,crop={_sw}:{_sh}",
                              '-frames:v', '8', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        _a = np.frombuffer(_pc, np.uint8).reshape(-1, 3).astype(np.float32)
        _l = _a.mean(1); _m = (_l > 30) & (_l < 225)
        if _m.sum() > 1000:
            _mean = _a[_m].mean(0); _gray = _mean.mean()
            _gain = np.clip(1 + 0.5 * (_gray / _mean - 1), 0.94, 1.06)        # серый мир наполовину, не больше ±6%
            _L = float(np.clip(_l[_m].mean() / 255, 0.05, 0.95))
            _gm = float(np.clip(np.log(0.47) / np.log(_L), 0.88, 1.12))       # яркость к середине, мягко
            _x = np.arange(256, dtype=np.float32) / 255
            CLUT = np.stack([np.clip(255 * np.clip(_x * _gain[c], 0, 1) ** _gm, 0, 255) for c in range(3)], 1).astype(np.uint8).reshape(256, 1, 3)
            print('color', [round(float(g), 3) for g in _gain], 'gamma', round(_gm, 3))
    except Exception as e_:
        print('color skip', e_)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', RAW, '-filter_complex',
    f"[0:v]fps={FPS},select='{sel}',setpts=N/FRAME_RATE/TB,setpts=PTS/{SPEED},fps={FPS},"
    f"{TM}scale={W}:{H}:force_original_aspect_ratio=increase:in_color_matrix=bt709,crop={W}:{H}[v]", '-map', '[v]',
    '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
# 28.10.2026: ветер и гул — срез ниже 70 Гц всегда. Шумодав — см. 13.12.2026 ниже
_nf = None
try:
    _st = subprocess.run(['ffmpeg', '-v', 'info', '-i', RAW, '-vn', '-af', 'astats=measure_overall=Noise_floor:measure_perchannel=none', '-f', 'null', '-'], capture_output=True, text=True).stderr
    _nf = float(re.findall(r'Noise floor dB: (-?[\d.]+)', _st)[-1])
except Exception: pass
# 13.12.2026 (Евгений): сырые приходят НЕчищеные (шумодав Samsung ставит в файл метку «Video_AI_Generated»),
# поэтому шумодав — В КАЖДОМ ролике. Проба на 20261209_012839: фон в паузе −58,5 → −68 дБ (как у Samsung −69,5),
# речь и верхние частоты (сибилянты) не меняются. Шумнее фон (улица) — сильнее nr. Выключить только DENOISE=0
_nfd = max(-70.0, min(-35.0, (_nf if _nf is not None else -50.0) - 5))
_nr = 18 if (_nf is not None and _nf > -42) else 12
DENOISE = f'anlmdn=s=4:p=0.002:r=0.002,afftdn=nr={_nr}:nf={_nfd:.0f}:tn=1,' if os.environ.get('DENOISE', '1') != '0' else ''
# 18.12.2026 (Евгений): главный шумодав — DeepFilterNet (scripts/shumodav.py), старая цепочка — запасная, если он не сработал. DFN=0 — по-старому
AUDSRC, _lim = RAW, 0
if DENOISE and os.environ.get('DFN', '1') != '0':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from shumodav import chistka
    # Проба на ролике с Серхио (ресторан): при 12 дБ тихий голос второго человека проседает, при 6 слова целые.
    # Дома 12, в шуме 6. Свой предел для ролика — поле "dfn_db" в novyj/<ключ>.json или переменная DFN_DB
    _lim = 6 if (_nf is not None and _nf > -42) else 12
    try:
        if os.environ.get('DFN_DB'): _lim = float(os.environ['DFN_DB'])
        elif os.path.exists(_nj): _lim = float(json.load(open(_nj, encoding='utf-8')).get('dfn_db', _lim))
    except Exception: pass
    _cw = chistka(RAW, os.path.normpath(OUT) + '.dfn.wav', _lim)
    if _cw: AUDSRC, DENOISE = _cw, ''
print('шум: фон', _nf, f'→ шумодав DeepFilterNet, предел {_lim} дБ' if AUDSRC != RAW else '→ шумодав' if DENOISE else '→ без шумодава (DENOISE=0)', DENOISE.rstrip(','))
aud = f"[1:a]aselect='{sel}',asetpts=N/SR/TB,atempo={SPEED},highpass=f=70,{DENOISE}loudnorm=I=-14:TP=-1.5:LRA=11[a]"
CRF = os.environ.get('CRF', '16')   # сжатие по качеству (~15-20 Мбит/с, как Edits/CapCut), Евгений одобрил 03.10.2026; 5-8 Мбит/с размазывали кожу
VBR = os.environ.get('VBR', '8000k')   # постоянное качество; большой файл режется на куски (send_parts.py), склейщик собирает на компьютере
print('crf', CRF)
pin, pfc, n_ = [], '', 0
if PIP:
    D = PIP_E - PIP_S; acc = 0; parts_ = []
    for i, sg in enumerate(PIP['segs']):
        d_ = min(sg['dur'], D - acc)
        if d_ <= 0: break
        img_ = sg['file'].lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))   # фото: держим кадр dur секунд (04.10.2026)
        pin += (['-loop', '1', '-framerate', str(FPS), '-t', f'{d_ + 0.5:.3f}'] if img_ else []) + ['-i', sg['file']]
        k_ = len(parts_)
        parts_.append(f"[{2 + k_}:v]trim=start={0 if img_ else sg['ss']}:duration={d_:.3f},setpts=PTS-STARTPTS,fps={FPS},crop={sg['crop']},scale={PW}:{PH}:flags=lanczos,setsar=1,pad={PW + 2 * PB}:{PH + 2 * PB}:{PB}:{PB}:color=white,format=yuv420p[p{k_}]")
        acc += d_
    n_ = len(parts_)
    pfc = ';'.join(parts_) + ';' + ''.join(f'[p{i}]' for i in range(n_)) + f"concat=n={n_}:v=1:a=0,format=yuva420p,fade=t=in:st=0:d=0.3:alpha=1,fade=t=out:st={max(0, D - 0.3):.3f}:d=0.3:alpha=1,setpts=PTS+{PIP_S:.3f}/TB[pip];"
# плашки поверх видео (и окошка вставки), под субтитрами
cin, cfc = [], ''
if CARDS:
    base_i = 2 + (n_ if PIP else 0)
    for k, c in enumerate(CARDS):
        cin += ['-loop', '1', '-framerate', str(FPS), '-t', f'{total + 1:.3f}', '-i', c['file']]
        fl = f"[{base_i + k}:v]format=rgba,scale={c['sw']}:{c['sh']}:flags=lanczos"
        if c['fi']: fl += f",fade=t=in:st={c['s']:.3f}:d=0.25:alpha=1"
        if c['fo']: fl += f",fade=t=out:st={max(c['s'], c['e'] - 0.25):.3f}:d=0.25:alpha=1"
        cfc += fl + f"[c{k}];"
    prev = 'cb'
    for k, c in enumerate(CARDS):
        nxt = f'co{k}'
        cfc += f"[{prev}][c{k}]overlay={c['x']}:{c['y']}:enable='between(t,{c['s']:.3f},{c['e']:.3f})'[{nxt}];"
        prev = nxt
    CARD_OUT = prev
def vchain(name):
    sub = f"subtitles={fq(f'{OUT}/subs_{name}.ass')}"
    pre = "[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,unsharp=5:5:0.5:5:5:0"
    if PIP: head = pfc + pre + "[bs];[bs][pip]overlay=" + f"{PX}:{PY}" + ":eof_action=pass,format=yuv420p"
    else: head = pre
    if os.environ.get('NOSUBS'):   # новый стиль (21.10.2026): субтитры и плашки накладывает scripts/overlay.py
        return head + "[v];" + aud
    if CARDS: return head + "[cb];" + cfc + f"[{CARD_OUT}]format=yuv420p," + sub + "[v];" + aud
    return head + "," + sub + "[v];" + aud
outs = []
for name in os.environ.get('VARIANTS', 'B').split(','):
    out = f'{OUT}/ролик_{name}.mp4'
    outs.append(subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', AUDSRC] + pin + cin + ['-filter_complex',
        vchain(name), '-map', '[v]', '-map', '[a]',
        *(['-c:v', 'libx265', '-preset', 'medium', '-crf', CRF, '-x265-params', 'aq-mode=3:vbv-maxrate=20000:vbv-bufsize=40000:log-level=error', '-tag:v', 'hvc1'] if os.environ.get('CODEC') == 'hevc' else ['-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'slow'), '-crf', os.environ.get('CRF264', '15'), '-profile:v', 'high', '-maxrate', '25M', '-bufsize', '50M']),   # H.264 по умолчанию (03.10.2026): играет везде, в т.ч. в просмотре Google Диска
        '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
        '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out],
        stdin=subprocess.PIPE))
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    ex, ey = fxs[min(n, NF - 1)], fys[min(n, NF - 1)]
    t = n / FPS
    z = zoom_at(t) * punch_at(t) * STAB_Z
    if CLUT is not None: fr = cv2.LUT(fr, CLUT)
    _i = min(n, NF - 1); sx_, sy_ = STX[_i] * z, STY[_i] * z
    if NATURAL:   # лицо остаётся где снято; при приближении растёт вверх от подбородка и чуть «ходит» вбок
        ay = ey + (ANC - EYE) * H
        sw = SWAY * W * math.sin(2 * math.pi * t / 9.0) * min(1.0, (z - 1) / 0.12)
        tx = min(0, max(W - z * W, ex - z * ex + sw + sx_))
        ty = min(0, max(H - z * H, ay - z * ay + sy_))
    else:
        tx = min(0, max(W - z * W, W / 2 - z * ex + sx_))
        ty = min(0, max(H - z * H, EYE_T * H - z * ey + sy_))
    M = np.float32([[z, 0, tx], [0, z, ty]])
    o = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    if n == 0:
        cv2.imwrite(f'{OUT}/cover_base.png', o)
    b = o.tobytes()
    for pr in outs: pr.stdin.write(b)
    n += 1
for pr in outs:
    pr.stdin.close(); pr.wait()
dec.wait()

print(json.dumps({'raw': dur, 'out': round(total, 2), 'first_word': round(words[0]['os'], 2) if words else None, 'tail': round(total - words[-1]['oe'], 2) if words else None, 'chunks': len(plan), 'kept': len(kept),
                  'dropped': [(round(p['a'], 2), p['text'], p['why']) for p in plan if not p['keep']],
                  'pops': pops}, ensure_ascii=False))
print(' '.join(clean(w['w']) for w in words))
# время слов в готовом ролике — для scripts/overlay.py (новый стиль, 21.10.2026)
json.dump([{'w': clean(w['w']), 's': round(w['os'], 3), 'e': round(w['oe'], 3)} for w in words], open(f'{OUT}/words_out.json', 'w'), ensure_ascii=False)
