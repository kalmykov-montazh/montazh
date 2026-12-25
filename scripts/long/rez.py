# куски тела: часть А (лицо, секунды как есть) и часть Б (экран, секунды +10000)
import soundfile as sf,numpy as np,json
def rd(f):
    x,sr=sf.read(f,dtype='float32');return (x if x.ndim==1 else x[:,0]),sr
A,sr=rd('ch.wav');B,_=rd('ch2.wav');h=sr//100;SP=1.2
lv=lambda x:20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1))+1e-9)
LA,LB=lv(A),lv(B)-1
def kuski(L,a,b,zap=(.09,.14),mn=.36):
    r=L[int(a*100):int(b*100)]>-46;o=[];idx=np.flatnonzero(r);s=p=idx[0]
    for k in idx[1:]:
        if k-p>mn*100:o.append((s,p));s=k
        p=k
    o.append((s,p));return [(float(max(a,a+s/100-zap[0])),float(min(b,a+(e+1)/100+zap[1]))) for s,e in o if e-s>3]
P=[('a',11.3,46.4),('b',12.0,196.86),('a',46.4,147.85),('a',159.5,295.2),('a',317.3,459.65),('a',475.22,668.3),('b',196.86,2019.1),('a',668.3,683.75),('b',2019.1,2064.6)]
body=[]
for w,a,b in P:body+=[(x+(10000 if w=='b' else 0),y+(10000 if w=='b' else 0)) for x,y in kuski(LA if w=='a' else LB,a,b)]
json.dump(dict(hk=json.load(open('rez1.json'))['hk'],body=body),open('rez.json','w'))
print(len(body),'кусков, тело',round(sum(b-a for a,b in body)/SP/60,2),'мин')
for w,f in(('a','../sait_long/b.json'),('b','../chast2/b.json')):
    d=json.load(open(f));o=10000 if w=='b' else 0;R=[(a,b) for q,a,b in P if q==w];C=[(a-o,b-o) for a,b in body if (a>=10000)==(w=='b')]
    for nm in('g','w'):print(w,nm,[(x[0],x[1]) for x in d[nm] if any(a<=x[1]<b-.05 for a,b in R) and not any(a-.12<=x[1]<=b-.04 for a,b in C)])
for L,t in((LA,46.4),(LB,197.2),(LB,12),(LB,2064.6)):print(t,' '.join(f'{v:.0f}' for v in L[int(t*100)-40:int(t*100)+40:4]))
g=[(round(a2-b1,1),round(b1)) for (a1,b1),(a2,b2) in zip(body,body[1:]) if 1.5<a2-b1<9];print('паузы длиннее 1,5 с подрезаны:',g)
