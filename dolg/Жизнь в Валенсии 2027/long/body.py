import numpy as np, json
db=np.load('db.npy'); FR=0.02; ws=json.load(open('words.json'))
CUT=[[0,7.6],[133.0,140.2],[147.5,163.6],[185.65,200.75],[361.85,364.36],[398.0,400.45],[402.8,411.85],[563.5,576.65],[603.38,617.3]]
sp=db>-40
# close short holes (<0.1 s)
i=0;n=len(sp)
isl=[];s=None
for k in range(n):
    if sp[k] and s is None: s=k
    if not sp[k] and s is not None: isl.append([s,k]); s=None
if s is not None: isl.append([s,n])
m=[]
for a,b in isl:
    if m and a-m[-1][1]<=5: m[-1][1]=b
    else: m.append([a,b])
isl=[[a*FR,b*FR] for a,b in m]
def incut(a,b):
    for c,d in CUT:
        if a<d and b>c: return True
    return False
def has_word(a,b):
    return any(s<b and e>a and not w.startswith(('(','[','*')) for s,e,w in ws)
keep=[]
for a,b in isl:
    if incut(a,b):
        # split: keep parts outside cuts
        parts=[[a,b]]
        for c,d in CUT:
            nw=[]
            for x,y in parts:
                if y<=c or x>=d: nw.append([x,y])
                else:
                    if x<c: nw.append([x,c])
                    if y>d: nw.append([d,y])
            parts=nw
        for x,y in parts:
            if y-x>=0.12 and has_word(x,y): keep.append([x,y])
    else:
        if b-a<0.12 and not has_word(a,b): continue
        if not has_word(a-0.1,b+0.1) and b-a<0.4: continue
        keep.append([a,b])
# pad and merge
B=[]
for a,b in keep:
    a2=max(0,a-0.08); b2=b+0.14
    for c,d in CUT:
        if c<a<=d+0.08 and a2<d: a2=d
        if c-0.14<=b<c and b2>c: b2=c
    if B and a2<=B[-1][1]: B[-1][1]=max(B[-1][1],b2)
    else: B.append([round(a2,3),round(b2,3)])
json.dump(B,open('body.json','w'))
L=sum(e-s for s,e in B); print(len(B),'raw kept',round(L,1),'out',round(L/1.2,1))
# report dropped islands with words (sanity)
for a,b in isl:
    if not any(x<b and y>a for x,y in B) and has_word(a,b): print('dropped w/ words',a,b,[w for s,e,w in ws if s<b and e>a])
