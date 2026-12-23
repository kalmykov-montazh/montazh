import json,re,sys,difflib
S=json.load(open('/home/claude/montazh/scripts/montazh97/peremontazh/spec.json'))
nz=lambda t:[re.sub(r'[^\wё%]','',x.lower()).replace('ё','е') for x in t.replace('-',' ').replace('–',' ').split() if re.sub(r'[^\w%]','',x)]
D='/mnt/user-data/uploads/Монтаж!/Брокер/работа/Срочно 22.12/proverka/'
num=re.compile(r'\d|тысяч|сот|дцат|десят|перв|втор|трет|четв|пят|шест|семь|седьм|восьм|восем|девят|один|одн|два|две|дву|три|тре|процент|ноль')
import os
for n in sys.argv[1:]:
    if not os.path.exists(D+f'f_{n}.wav'): print('НЕТ',n); continue
    R=json.load(open(D+f'f_{n}.wav')); T=nz(S[n].get('text',''))
    if not T: print(n,'нет text', len(R['w']), ' '.join(x[0] for x in R['w'][-14:])); continue
    out={}
    for z in 'wg':
        A=[(nz(x[0]) or [''])[0] for x in R[z]]; tm=[x[1] for x in R[z]]; o=[]
        for op,a,b,c,d in difflib.SequenceMatcher(None,T,A,autojunk=False).get_opcodes():
            if op=='equal': continue
            x,y=' '.join(T[a:b]),' '.join(A[c:d])
            if num.search(x) and op=='replace' or (num.search(y) and num.search(x)): continue
            if difflib.SequenceMatcher(None,x.replace(' ',''),y.replace(' ','')).ratio()>0.6: continue
            o.append((a,f"[{tm[c] if c<len(tm) else tm[-1]:.0f}] {x[:90]} → {y[:110]}"))
        out[z]=o
    g={a//4 for a,_ in out['g']}|{a//4+1 for a,_ in out['g']}|{a//4-1 for a,_ in out['g']}
    print(n,'; '.join(t for a,t in out['w'] if a//4 in g))
