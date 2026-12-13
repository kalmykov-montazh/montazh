import sys, json, numpy as np
sys.path.insert(0,'/home/claude/work')
from wo import words, E as EDL
W=words(); Z=np.load('emb.npz'); T=Z['t']; marg=np.load('marg.npy')
SK='/home/claude/sk'; SP=EDL['speed']
FC={k:json.load(open(f'{SK}/int/{k}.faces.json'))['f'] for k in set(e[0] for e in EDL['edl'])}
def act(k,si,ts):
    fs=FC[k]; i0=max(0,int((ts-0.6)*10)); i1=int((ts+0.6)*10)+1
    v=[f[si][4] for f in fs[i0:i1] if f[si] is not None and f[si][4] is not None]
    return float(np.std(v)) if len(v)>=4 else np.nan
# фразы: пауза > 0.3
P=[]
for w in W:
    if P and w[0]-P[-1]['b']<0.3 and w[5]==P[-1]['i']: P[-1]['b']=w[1]; P[-1]['t'].append(w[2]); P[-1]['sb']=w[4]
    else: P.append(dict(a=w[0],b=w[1],t=[w[2]],i=w[5],k=w[3],sa=w[4],sb=w[4]))
for p in P:
    m=marg[(T>=p['a']+0.2)&(T<=p['b']-0.2)]
    if len(m)==0: m=marg[(T>=p['a'])&(T<=p['b'])]
    p['v']=float(np.median(m)) if len(m) else 0.0
    ts=np.arange(p['sa'],p['sb']+0.01,0.25)
    p['mo']=float(np.nanmedian([act(p['k'],1,t)-act(p['k'],2,t) for t in ts])) if len(ts) else np.nan  # >0 рот слева (Сергей)
json.dump(P,open('ph.json','w'),ensure_ascii=False)
for p in P:
    v='Е' if p['v']>0.02 else 'С' if p['v']<-0.02 else '?'
    mo='с' if p['mo']>0.01 else 'е' if p['mo']<-0.01 else '·'
    print(f"{int(p['a']//60):02d}:{p['a']%60:04.1f} {p['b']-p['a']:4.1f} {v}{mo} {p['v']:+.2f} {' '.join(p['t'])}")
