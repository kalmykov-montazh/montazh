import sys, json, numpy as np
sys.path.insert(0,'/home/claude/work')
from wo import words, E as EDL
W=words(); Z=np.load('emb.npz'); T=Z['t']; X=Z['e']; X=X/np.linalg.norm(X,axis=1,keepdims=True)
OFF=EDL['off']+[EDL['body']]
# вопросы Евгения: от начала куска до первого '?'
q=[]
for i in range(len(EDL['edl'])):
    ws=[w for w in W if w[5]==i]
    if not ws or not ws[0][2].lower().startswith('сергей'): continue
    for w in ws:
        q.append((w[0],w[1]))
        if w[2].endswith('?') and w[1]-ws[0][0]>4: break
qm=[]
for a,b in sorted(q):
    if qm and a-qm[-1][1]<0.6: qm[-1][1]=b
    else: qm.append([a,b])
q=qm
def inq(t): return any(a+0.5<=t<=b-0.5 for a,b in q)
room=lambda t: 0 if t<OFF[9] else 1
ev=np.array([inq(t) for t in T])
print('окон в вопросах',ev.sum(), 'сек вопросов', round(sum(b-a for a,b in q)))
for r in (0,1):
    m=np.array([room(t)==r for t in T])
    ce=X[ev&m].mean(0); ce/=np.linalg.norm(ce)
    s=X[m]@ce
    print('комната',r,'сходство с Евгением: квантили', np.round(np.quantile(s,[.05,.25,.5,.75,.95]),3), 'в вопросах', np.round(np.quantile(X[ev&m]@ce,[.05,.5]),3))

# итерации 2 центроида по комнатам
lab=np.zeros(len(T),int); marg=np.zeros(len(T))
for r in (0,1):
    m=np.array([room(t)==r for t in T]); idx=np.where(m)[0]
    ce=X[ev&m].mean(0); ce/=np.linalg.norm(ce)
    s=X[idx]@ce; cs=X[idx[s<np.quantile(s,0.3)]].mean(0); cs/=np.linalg.norm(cs)
    for it in range(6):
        d=X[idx]@ce - X[idx]@cs
        thr=np.quantile(np.abs(d),0.4)
        ce=X[idx[d>thr]].mean(0); ce/=np.linalg.norm(ce); cs=X[idx[d<-thr]].mean(0); cs/=np.linalg.norm(cs)
    d=X[idx]@ce - X[idx]@cs
    marg[idx]=d
    print('комната',r,'Евгений/Сергей сходство центроидов',round(float(ce@cs),3),'доля Евгения',round(float((d>0).mean()),2),'в вопросах доля Евг',round(float((d[ev[idx]]>0).mean()),2))
np.save('marg.npy',marg)
def show(a,b):
    s=''.join('E' if marg[i]>0.03 else 'S' if marg[i]<-0.03 else '.' for i in range(len(T)) if a<=T[i]<b)
    print(round(a),round(b),s)
show(258.9,310); show(396,420); show(534,560)
