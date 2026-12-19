# karty_imena.py файл.json:от-до … — картинки Мус по подписи (aria-label «Открыть сгенерированное изображение <подпись>») раскладывает по именам карточек заказов от…до (номера пачек в w/zakaz.json) -> w/karty_vse.json {имя:data}; печатает, чего нет
import json,re,sys,collections
norm=lambda t:re.sub(r'[^\w€%+?]','',t.lower().replace('ё','е').replace(' и ','').replace('/',''))
Z=json.load(open('/home/claude/w/zakaz.json')); R={}; miss=[]; dub=[]
for arg in sys.argv[1:]:
    f,r=arg.rsplit(':',1); a,b=map(int,r.split('-')); D=collections.defaultdict(list)
    for lab,d in json.load(open(f)): D[norm(lab)].append((lab,d))
    used=set()
    for z in Z[a:b+1]:
        for n,p in zip(z['n'],re.split(r';\s(?=\d\) \(ролик)',z['t'])):
            p=p.split('») ',1)[1]; q=re.findall(r'«([^»]+)»',p)
            k=norm(''.join(q[0:3:2]) if p.startswith('сравнение') else ''.join(q[0::2]) if p.startswith('срок') else q[0])
            c=[x for x in D if x==k] or [x for x in D if len(x)>4 and (x.startswith(k) or k.startswith(x))]
            if c: R[n]=D[c[0]][0]; (dub.append((n,c[0])) if c[0] in used else None); used.add(c[0])
            else: miss.append((n,k))
    print(f[-12:],'лишние подписи:',[D[x][0][0] for x in D if x not in used])
json.dump({n:v[1] for n,v in R.items()},open('/home/claude/w/karty_vse.json','w')); print('есть',len(R),'нет:',miss,'повтор:',dub)
