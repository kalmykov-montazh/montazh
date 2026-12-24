# раскладка: куски сырой записи -> время ролика (скорость 1.2)
import soundfile as sf,numpy as np,json
x,sr=sf.read('ch.wav');x=x if x.ndim==1 else x[:,0]
h=sr//100;L=20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1))+1e-9)
SP=1.2
def tiho(t,w=.25):                       # самая тихая точка рядом
    a,b=int((t-w)*100),int((t+w)*100);s=np.convolve(L[a:b],np.ones(5)/5,'same');return (a+int(s.argmin()))/100
def kuski(a,b,zap=(.09,.14),mn=.36):      # паузы длиннее mn укоротить
    r=L[int(a*100):int(b*100)]>-46;o=[];i=0
    idx=np.flatnonzero(r);s=idx[0];p=idx[0]
    for k in idx[1:]:
        if k-p>mn*100:o.append((s,p));s=k
        p=k
    o.append((s,p));return [(max(a,a+s/100-zap[0]),min(b,a+(e+1)/100+zap[1])) for s,e in o]
H=[(93.2,96.72),(171.15,177.0),(238.65,244.5)]
hk=[]
for a,b in H:
    a=tiho(a,.18);b=tiho(b,.14);hk.append(kuski(a,b))
print('хук',hk,[round(sum(q-p for p,q in k)/SP,2) for k in hk])
body=[k for a,b in((11.3,147.85),(159.5,194.25)) for k in kuski(a,b)]
print(len(body),'кусков, тело',round(sum(b-a for a,b in body)/SP,1),'с')
json.dump(dict(hk=[[(float(p),float(q)) for p,q in k] for k in hk],body=[(float(p),float(q)) for p,q in body]),open('rez.json','w'))
