# sostav_narezka.py <папка ролика с cfg.py, log, slova.json, final.mp4> — ПРОВЕРКА НАРЕЗКИ ПЕРЕД СДАЧЕЙ (Евгений 23.12.2026: «наведём порядок один раз и навсегда»)
# 1) СЛОВА: всё, что он сказал между первым и последним словом ролика, должно быть в ролике. Вырезано можно только то, что записано в cfg:
#    mozhno=[('начало фразы','почему')] — причина «заново» (неудачный дубль) или его слово «вырезай» с датой.
# 2) СОСТАВ: шум, вдохи, кадрирование, заголовок, плашка в паузе, субтитры, обложка, большая плашка в конце, «ссылка в шапке профиля», числа beg, качество.
# Новое в формате появилось — дописать пункт сюда. Убирать пункт можно только по слову Евгения. Ошибка — код 1, ролик не сдавать.
import sys,os,re,json,runpy,subprocess
D=os.path.abspath(sys.argv[1]); tolko_slova='slova' in sys.argv[2:]; C=runpy.run_path(f'{D}/cfg.py',init_globals={'D':D}); L=open(f'{D}/log').read() if os.path.exists(f'{D}/log') else ''; bad=[]; vni=[]
n=lambda s: re.sub(r'[^а-яa-z0-9 ]','',s.lower().replace('ё','е')).strip()
S=json.load(open(f'{D}/slova.json')); P=C['parts']; A,B=min(p['a'] for p in P),max(p['b'] for p in P); M=C.get('mozhno',())
def v_rolike(m): return any(p['a']-.06<=m<=p['b']+.06 and not any(u<m<v and v-u>.02 for u,v in p.get('vyrez',())) for p in P)
if not S or S[0][1]>A+.6 or S[-1][2]<B-1.2: bad.append('slova.json не покрывает весь кусок, проверить слова нечем')
G=[]
for q in S:
    m=(q[1]+q[2])/2
    if A<=m<=B and not v_rolike(m):
        if G and q[1]-G[-1][-1][2]<1.5 and not any(v_rolike((z[1]+z[2])/2) for z in S if G[-1][-1][2]<=z[1]<q[1]): G[-1].append(q)
        else: G.append([q])
for g in G:
    t=' '.join(q[0] for q in g); ok=[w for f,w in M if n(f) and n(f) in n(t)]
    if ok: print(f'вырезано с разрешения {g[0][1]:.1f}–{g[-1][2]:.1f}: «{t}» — {ok[0]}')
    else: bad.append(f'ПРОПАЛИ СЛОВА {g[0][1]:.1f}–{g[-1][2]:.1f}: «{t}»')
vs=sum(1 for q in S if A<=(q[1]+q[2])/2<=B); vr=sum(1 for q in S if A<=(q[1]+q[2])/2<=B and v_rolike((q[1]+q[2])/2)); print(f'СЛОВА: в записи {vs}, в ролике {vr}')
# субтитры не должны терять слова: текст кусков против записи
import difflib
for i,p in enumerate(P):
    x=[n(w) for w in p['t'].split() if n(w)]; y=[n(q[0]) for q in S if p['a']-.06<=(q[1]+q[2])/2<=p['b']+.06 and v_rolike((q[1]+q[2])/2) and n(q[0])]
    r=difflib.SequenceMatcher(None,''.join(x),''.join(y),autojunk=False).ratio()
    if r<.86: vni.append(f'кусок {i}: субтитры расходятся с речью, совпало {r:.0%}')
if not tolko_slova:
    if 'шум: тело почищено' not in L or 'ПОЧИСТИТЬ НЕ ВЫШЛО' in L: bad.append('звук НЕ ПОЧИЩЕН от шума')
    if 'вдохи: убавлено' not in L or 'НЕ УБРАНЫ' in L: bad.append('ВДОХИ не убраны')
    if not re.search(r'кадрирование: волн \d+',L) and not C.get('okno'): bad.append('нет КАДРИРОВАНИЯ')
    if C.get('okno') and C.get('lico') and 'плашки встык' not in L: bad.append('лицо в рамке, а плашки НЕ ВСТЫК')
    if 'заголовок до' not in L: bad.append('нет ЗАГОЛОВКА в начале')
    if 'плашка в паузе' not in L: bad.append('нет рекламной ПЛАШКИ или она не искала паузу')
    if C.get('end_cam'):
        if 'концовка: лицо и плашка' not in L: bad.append('концовка в камеру без ПЛАШКИ с адресом')
    elif 'концовка: крупная плашка' not in L: bad.append('концовка без БОЛЬШОЙ плашки')
    m=re.search(r'субтитров (\d+)',L)
    if not m or int(m.group(1))<8: bad.append('нет СУБТИТРОВ')
    m=re.search(r'концовка плашка (\w+)',L)
    if m and m.group(1)==C['plate'][1]: bad.append('плашка в середине и в конце про одну услугу')
    for c in C['cards']:
        if c[2] in('num','srok','bars','mes') or (c[2]=='png' and re.search(r'_(c\d?|o|v)\.png$',str(c[3])) and not C.get('kart_ok')): vni.append(f'старая неподвижная карточка {str(c[3])[-14:]}: если на ней число, нужна beg')
    f=f'{D}/final.mp4'
    if os.path.exists(f):
        import cv2,numpy as np
        c=cv2.VideoCapture(f); fps=c.get(5) or 30; N=int(c.get(7)); w,h=int(c.get(3)),int(c.get(4))
        if (w,h)!=(1080,1920): bad.append(f'размер {w}x{h}')
        _,a=c.read(); c.set(1,int(fps*.6)); _,b=c.read()
        if a is None or b is None or np.abs(cv2.resize(a,(90,160)).astype(int)-cv2.resize(b,(90,160))).mean()<8: bad.append('нет ОБЛОЖКИ первыми кадрами')
        mb=os.path.getsize(f)*8/1e6/max(1,N/fps); print(f'длина {N/fps:.0f} с, качество {mb:.1f} Мбит/с')
        if mb<2.5: vni.append(f'слабое качество {mb:.1f} Мбит/с')
    else: bad.append('нет final.mp4')
if not tolko_slova:   # СМЫСЛ (Евгений 23.12.2026 03:48): текст прочитан целиком Claude и вторым читателем
    sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../smysl')); import smysl; q=smysl.proverit(os.path.basename(D),cfg=C); bad+=[q] if q else []
if os.path.exists(D+'.json') and not tolko_slova:   # слово по живому на стыке кусков лонга (26.12.2026: «маршрут» → «марш»)
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rez_tiho; J=json.load(open(D+'.json'))
    if J.get('kuski') and os.path.exists(J['long']+'/g2.wav'): bad+=rez_tiho.proverit(J)
for q in vni: print('внимание:',q)
print('СОСТАВ',os.path.basename(D),'ОК' if not bad else 'НЕ СДАВАТЬ: '+'; '.join(bad)); sys.exit(1 if bad else 0)
