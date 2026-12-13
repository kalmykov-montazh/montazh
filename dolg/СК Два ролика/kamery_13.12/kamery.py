"""Новый план камер для интервью СК (13.12.2026). Кто говорит — по голосу (реземблайзер, центроиды по вопросам Евгения,
отдельно по комнатам), сверено с ртом и текстом. Крупно — только подтверждённый говорящий; чужой голос внутри крупного
от 0,6 с — общий; показывает руками (вот это, здесь видно...) — общий; смена плана каждые 3–8 с."""
import sys, json, numpy as np, re
sys.path.insert(0,'/home/claude/work')
from wo import words, E as EDL
W=words(); Z=np.load('emb.npz'); T=Z['t']; marg=np.load('marg.npy')
OFF=EDL['off']; BODY=EDL['body']; STEP=0.25
N=int(BODY/STEP)+1; lab=np.array(['-']*N,dtype='<U1')
speech=np.zeros(N,bool)
for a,b,*_ in W: speech[int(a/STEP):int(np.ceil(b/STEP))]=True
for t,m in zip(T,marg):
    i=int(round(t/STEP))
    if i<N and speech[i]: lab[i]='E' if m>0.02 else 'S' if m<-0.02 else 'U'
for i in range(N):
    if speech[i] and lab[i]=='-': lab[i]='U'
# сглаживание: медиана по 5 окнам среди речи
lab2=lab.copy()
for i in range(N):
    if lab[i]=='-': continue
    w=[x for x in lab[max(0,i-2):i+3] if x!='-']
    c={k:w.count(k) for k in 'ESU'}; lab2[i]=max(c,key=c.get)
lab=lab2
# показывает руками -> общий план
PT=re.compile(r'(вот это|вот эта|вот этой|вот этот|вот здесь|здесь видно|видно там|этой стене|эта часть|этот санузел|вот тут|сверху идет|этой вот)',re.I)
force=np.zeros(N,bool)
txt=' '.join(f'\x00{i}\x00{w[2]}' for i,w in enumerate(W))
for i in range(len(W)):
    s=' '.join(x[2] for x in W[i:i+4]).lower()
    if PT.match(s) or PT.search(' '.join(x[2] for x in W[i:i+2]).lower()):
        a=W[i][0]-1.0; b=W[min(i+3,len(W)-1)][1]+2.5
        force[max(0,int(a/STEP)):int(b/STEP)]=True
gaps=sorted((W[i][1]+W[i+1][0])/2 for i in range(len(W)-1) if W[i+1][0]-W[i][1]>0.12)
G=np.array(gaps)
def snap(t,lo,hi):
    c=G[(G>=lo)&(G<=hi)]
    return float(c[np.argmin(abs(c-t))]) if len(c) else t
# реплики: подряд один говорящий, паузы до 1.2 с внутри; чужие вставки короче 0,6 с не рвут реплику
runs=[]
i=0
while i<N:
    if lab[i] in 'ES':
        j=i
        while j<N and lab[j]==lab[i]: j+=1
        runs.append([i*STEP,j*STEP,lab[i]]); i=j
    else: i+=1
turns=[]
for a,b,s in runs:
    if turns and turns[-1][2]==s and a-turns[-1][1]<1.5: turns[-1][1]=b
    elif b-a<0.6 and turns: continue   # короткий «да» не рвёт
    else: turns.append([a,b,s])
# границы реплик: начало новой — чуть раньше первого слова
rng=np.random.default_rng(13)
SIDE={'S':'L','E':'R'}
def ok_close(a,b,s):
    """крупно s можно, если в [a,b) нет чужой речи от 0,6 с подряд, нет «показывает руками», неуверенных < 25 %"""
    i0,i1=int(a/STEP),int(b/STEP)
    seg=lab[i0:i1]; fr=force[i0:i1]
    if fr.any(): return False
    other='E' if s=='S' else 'S'; run=0
    for x in seg:
        run=run+1 if x==other else 0
        if run*STEP>=0.6: return False
    sp=[x for x in seg if x!='-']
    if sp and sum(x=='U' for x in sp)/len(sp)>0.25: return False
    return True
shots=[]
pieces=list(zip(OFF,OFF[1:]+[BODY]))
for pa,pb in pieces:
    tr=[[max(a,pa),min(b,pb),s] for a,b,s in turns if a<pb and b>pa]
    loc=[]; cur=pa
    for j,(a,b,s) in enumerate(tr):
        a=max(cur, a-0.15 if a-0.15>cur else cur)
        e=pb if j==len(tr)-1 else max(a,(b+tr[j+1][0])/2)
        if e-a<0.3: continue
        if cur<a: loc.append([cur,a,'W'])
        t=a; close=True; zz=0
        if e-a<3.0: loc.append([a,e,'W']); cur=e; continue
        while t<e-0.01:
            du=rng.uniform(5,8) if close else rng.uniform(3,4.5)
            en=e if e-(t+du)<2.5 else snap(t+du,t+du-1.2,t+du+1.2)
            kind=(SIDE[s]+('2' if zz%2 else '')) if close else 'W'
            if close: zz+=1
            loc.append([t,en,kind]); t=en; close=not close
        cur=e
    if cur<pb: loc.append([cur,pb,'W'])
    loc[0][0]=pa; loc[-1][1]=pb
    # проверка каждого крупного: не прошёл — общий
    for x in loc:
        if x[2]!='W' and not ok_close(x[0],x[1],'S' if x[2][0]=='L' else 'E'): x[2]='W'
    m=[]
    for x in loc:
        if m and (m[-1][2]==x[2] or (x[1]-x[0]<1.2 and x[2]=='W')): m[-1][1]=x[1]
        elif m and x[1]-x[0]<1.2 and m[-1][2]=='W': m[-1][1]=x[1]
        else: m.append(list(x))
    shots+=m
# длинные планы дробим (правило Евгения 13.12.2026: картинка меняется часто): общий / общий ближе / средний говорящего / крупно
def who(a,b):
    sp=[x for x in lab[int(a/STEP):int(b/STEP)] if x in 'ES']
    if not sp: return None
    s=max('ES',key=sp.count)
    if sp.count(s)/len(sp)<0.9 or not ok_med(a,b,s): return None
    return s
def ok_med(a,b,s):
    other='E' if s=='S' else 'S'; run=0
    for x in lab[int(a/STEP):int(b/STEP)]:
        run=run+1 if x==other else 0
        if run*STEP>=0.6: return False
    return True
out=[]
for a,b,v in shots:
    MX=8.5 if v!='W' else 6.5
    if b-a<=MX: out.append([a,b,v]); continue
    t=a; n=0
    while t<b-0.01:
        du=rng.uniform(4,6)
        en=b if b-(t+du)<2.5 else snap(t+du,t+du-1,t+du+1)
        if v=='W':
            s=who(t,en)
            last=out[-1][2] if out else ''
            if s and n%2==1:
                k=(SIDE[s]+'2') if ok_close(t,en,s) else SIDE[s]+'M'
                if k.endswith('M') and not ok_med(t,en,s): k='WZ' if last=='W' else 'W'
            else: k='WZ' if last=='W' else 'W'
        else:
            k=[v,'W',v[0]+('2' if len(v)==1 else '')][n%3]
            if k!='W' and not ok_close(t,en,'S' if v[0]=='L' else 'E'): k='W'
        out.append([t,en,k]); t=en; n+=1
for x in out:
    if x[2] in ('L','L2','R','R2') and not ok_close(x[0],x[1],'S' if x[2][0]=='L' else 'E'): x[2]='W'
    if x[2] in ('LM','RM') and not ok_med(x[0],x[1],'S' if x[2][0]=='L' else 'E'): x[2]='W'
m=[]
for x in out:
    if m and m[-1][2]==x[2] and not any(abs(x[0]-o)<0.05 for o in OFF): m[-1][1]=x[1]
    else: m.append(x)
m2=[]
for a,b,v in m:
    if v in ('W','WZ') and b-a>7:
        t=a; k=v
        while t<b-0.01:
            en=b if b-(t+4.5)<2.5 else snap(t+4.5,t+3.5,t+5.5)
            m2.append([t,en,k]); t=en; k='WZ' if k=='W' else 'W'
    else: m2.append([a,b,v])
m=m2
CAM=[[round(a,3),round(b,3),v] for a,b,v in m]
json.dump(CAM,open('cam.json','w'))
from collections import Counter
c=Counter(); [c.update({v:b-a}) for a,b,v in CAM]
L=[b-a for a,b,v in CAM]
print('планов',len(CAM),{k:round(v/BODY*100) for k,v in c.items()},'% ; длина плана: медиана',round(float(np.median(L)),1),'макс',round(max(L),1))
print('длиннее 9 с:',[(round(a),round(b),v) for a,b,v in CAM if b-a>9])
