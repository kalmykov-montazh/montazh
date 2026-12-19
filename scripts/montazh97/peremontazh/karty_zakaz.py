# karty_zakaz.py — из белых карточек spec.json (num/list/vs/srok/vopros) делает заказы Мус по 4 штуки: w/zakaz.json; имена png:<ролик>_<номер> (зад — spec_new.json)
import json,copy
s=json.load(open('/home/claude/spec.json')); S=copy.deepcopy(s); T=('num','srok','vs','bars','list','vopros'); Q=[]
g=lambda t:t.replace('‚',',').strip()
def op(c):
    k,r=c.split(':',1); A=[g(x) for x in r.split('|')]
    if k=='num': return f'цифра «{A[0]}»'+(f' / «{A[1]}»' if len(A)>1 and A[1] else '')+', фото справа по смыслу'
    I=[x.split(',') for x in r.split(';')] if k in('vs','srok') else None
    if k=='vs': return 'сравнение двух фото: слева «{}» / «{}», справа «{}» / «{}»'.format(*[g(x) for i in I for x in i[:2]])
    if k=='srok': return f'срок, {len(I)} фото слева направо, между ними тонкая золотая линия: '+', '.join(f'«{g(i[0])}» / «{g(i[1])}»' for i in I)
    it=[g(x) for x in A[1].split(';')]; return f'список «{A[0]}», {len(it)} фото с подписями '+', '.join(f'«{x}»' for x in it)
for n,v in S.items():
    i=0
    for b in v['br']:
        k=b[1].split(':')[0]
        if ':' not in b[1] or k not in T: continue
        i+=1; nm=f'{n}_{i}'; tema=' '.join(v['title']+v['sub']).lower().strip()
        if k=='vopros':
            q=b[1][7:].split('=>'); Q+= [(nm+'v',tema,op('num:'+q[0].rsplit('|',1)[0])),(nm+'o',tema,op('num:'+q[1].rsplit('|',1)[0])+', то же фото, что у предыдущей')]
            b[1]=f'vopros:png={nm}v=>png={nm}o=>'+q[2]; continue
        Q.append((nm,tema,op(b[1]))); b[1]='png:'+nm
PL={'v3':'shkoly','56':'shkoly','j2':'perevod_ua','46':'oteli','d2':'dubai','b1':'avtonomo','d1':'avtonomo','c1':'avtonomo','69':'avtonomo','70':'nalogi','k3':'perevod','a1':'avto','a2':'arenda_avto','a3':'arenda_avto','45':'arenda_avto','62':'arenda_avto','55':'zashita_vnzh','v1':'yuristy','v2':'yurist','84':'zashita_vnzh','j6':'pitomets','j3':'bilety','k1':'oteli','j1':'vpn','j4':'shpargalki','j5':'pereezd','k2':'shpargalki','o1':'esim','76':'transfer','81':'polet','96':'ipoteka','c2':'pereezd','54':'pereezd','80':'perevod','48':'shpargalki','03':'yuristy','02':'yurist','50':'dogovor','n1':'dogovor','n5':'dogovor','n7':'dogovor','c4':'upravlenie','47':'arenda','82':'arenda','91':'arenda','89':'perevod','c6':'remont','13':'yurist','14':'kalkulyator','16':'kalkulyator','17':'ipoteka','21':'kalkulyator','26':'yurist','11':'kalkulyator','92':'yurist','c3':'yurist','n4':'yurist','71':'yurist','c7':'yurist','c8':'kalkulyator','72':'ipoteka','n6':'ipoteka','uz':'shpargalki'}
for n,p in PL.items(): S[n]['pl']=p
B=[]
for i in range(0,len(Q),4):
    q=Q[i:i+4]; t='; '.join(f'{j+1}) (ролик «{x[1]}») {x[2]}' for j,x in enumerate(q))
    B.append({'n':[x[0] for x in q],'t':f'Ещё {len(q)} карточки в том же виде, отдельными картинками по порядку. После косой черты вторая строка, белая, жирная, не мельче половины главной. Тема ролика в скобках, её на карточке не писать, она только для фото. Лиц крупно не показывать. {t}. Текст буква в букву.'})
json.dump(B,open('/home/claude/w/zakaz.json','w'),ensure_ascii=False); open('/home/claude/w/zakaz.txt','w').write(json.dumps(B,ensure_ascii=False)); json.dump(S,open('/home/claude/w/spec_new.json','w'),ensure_ascii=False,indent=1)
print(len(Q),len(B)); print(B[0]['t']); print(B[7]['t'])
