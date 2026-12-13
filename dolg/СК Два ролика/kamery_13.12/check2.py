import json, numpy as np, sys
sys.path.insert(0,'/home/claude/work')
from wo import E as EDL
SK='/home/claude/sk'; SP=EDL['speed']; OFF=EDL['off']
FC={k:json.load(open(f'{SK}/int/{k}.faces.json'))['f'] for k in set(e[0] for e in EDL['edl'])}
def src(T):
    i=max(j for j in range(len(OFF)) if OFF[j]<=T+1e-6); k,s,e=EDL['edl'][i]; return k,s+(T-OFF[i])*SP
def act(k,si,ts):
    fs=FC[k]; i0=max(0,int((ts-0.6)*10)); i1=int((ts+0.6)*10)+1
    v=[f[si][4] for f in fs[i0:i1] if f[si] is not None and f[si][4] is not None]
    return float(np.std(v)) if len(v)>=4 else np.nan
C=json.load(open('cam.json'))
res={'L':[],'R':[]}
for a,b,v in C:
    if v[0] not in 'LR' : continue
    d=[]
    for T in np.arange(a+0.3,b-0.3,0.5):
        k,ts=src(T); d.append(act(k,1,ts)-act(k,2,ts))
    md=float(np.nanmedian(d)) if d else np.nan
    res[v[0]].append(md)
    if (v[0]=='L' and md<0) or (v[0]=='R' and md>0.02): print('рот спорит',round(a,1),round(b,1),v,round(md,3))
for s in 'LR': print(s,'медиана рот L-R',round(float(np.nanmedian(res[s])),3),'шт',len(res[s]))
