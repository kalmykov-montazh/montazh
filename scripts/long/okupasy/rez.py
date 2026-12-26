# лонг «Окупасы 2027»: одна запись, один неудачный дубль («заново со слов разрешение», 405.0–418.2)
import soundfile as sf,numpy as np,json
A,sr=sf.read('ch.wav',dtype='float32');h=sr//100;SP=1.2
LA=20*np.log10(np.sqrt((A[:len(A)//h*h].reshape(-1,h)**2).mean(1))+1e-9)
def kuski(L,a,b,zap=(.09,.14),mn=.36):
    r=L[int(a*100):int(b*100)]>-46;o=[];idx=np.flatnonzero(r);s=p=idx[0]
    for k in idx[1:]:
        if k-p>mn*100:o.append((s,p));s=k
        p=k
    o.append((s,p));return [(float(max(a,a+s/100-zap[0])),float(min(b,a+(e+1)/100+zap[1]))) for s,e in o if e-s>3]
P=[(6.4,405.05),(417.6,716.6)];HP=json.load(open('hk.json')) if __import__('os').path.exists('hk.json') else []
if __name__=='__main__':
    body=[q for a,b in P for q in kuski(LA,a,b)];hk=[kuski(LA,a,b) for a,b in HP]
    json.dump(dict(hk=hk,body=body),open('rez.json','w'));print(len(body),'кусков, тело',round(sum(b-a for a,b in body)/SP/60,2),'мин, начало',[round(sum(b-a for a,b in k)/SP,1) for k in hk])
    d=json.load(open('b.json'))
    for nm in 'gw':print(nm,'не вошло:',[(x[0],x[1]) for x in d[nm] if not any(a-.12<=x[1]<=b-.04 for a,b in body)])
    for t in(405.05,418.2,716.2):print(t,' '.join(f'{v:.0f}' for v in LA[int(t*100)-50:int(t*100)+50:4]))
    for a,b in body:
        if b-a<.35:print('короткий',round(a,2),round(b,2))
