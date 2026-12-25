import soundfile as sf,numpy as np,json
x,sr=sf.read('ch.wav');x=x if x.ndim==1 else x[:,0]
h=sr//100;L=20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1))+1e-9);SP=1.2
def kuski(a,b,zap=(.09,.14),mn=.36):
    r=L[int(a*100):int(b*100)]>-46;o=[];idx=np.flatnonzero(r);s=p=idx[0]
    for k in idx[1:]:
        if k-p>mn*100:o.append((s,p));s=k
        p=k
    o.append((s,p));return [(float(max(a,a+s/100-zap[0])),float(min(b,a+(e+1)/100+zap[1]))) for s,e in o if e-s>3]
# единственные вырезанные места — неудачные дубли, после которых Евгений сам сказал «заново»
D=[(147.85,159.5),(295.2,317.3),(459.65,475.22)]
P=[];a=11.3
for u,v in D:P.append((a,u));a=v
P.append((a,683.75))
body=[k for a,b in P for k in kuski(a,b)]
json.dump(dict(hk=json.load(open('/home/claude/proba/rez.json'))['hk'],body=body),open('rez.json','w'))
print(len(body),'кусков, тело',round(sum(b-a for a,b in body)/SP,1),'с')
W=json.load(open('/home/claude/sait_long/b.json'))
for nm in('g','w'):print(nm,[(w[0],w[1]) for w in W[nm] if any(a<=w[1]<b-.05 for a,b in P) and not any(a-.12<=w[1]<=b-.04 for a,b in body)])
for t in(147.85,159.5,295.2,317.3,459.65,475.22,683.75):print(t,' '.join(f'{v:.0f}' for v in L[int(t*100)-30:int(t*100)+30:4]))
