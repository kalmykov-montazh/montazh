# dobav.py — фото к карточкам и порядок вставок по тексту
import json,re,os
f='/home/claude/spec.json'; s=json.load(open(f))
def pos(t,a):
    W=[w.lower().strip('«»"(—') for w in t.split()]; a=a.lower().rstrip('.,?')
    return next((i for i,w in enumerate(W) if w.startswith(a)),None)
A=dict(a2=[('крышу','mashina')],a3=[('Закончится','papka'),('исп','pismo')],b1=[('считается','uchrezhdenie'),('пенсии','kupyury')],
v1=[('приехал','klass'),('школы','klass')],v2=[('банке','kupyury'),('магистратуре','klass')],v3=[('Сервантеса','klass'),('консульстве','uchrezhdenie'),('страховка','papka')],
d1=[('девается','kupyury'),('чеками','papka')],d2=[('сдаёте','okno'),('отчёт','papka')],d3=[('купюрами','kupyury'),('договоры','papka')],
j1=[('обычный','gorod'),('фото','sms')],j2=[('счёта','notarius'),('переводы','sms'),('происхождении','papka')],j3=[('автобусы','gorod'),('сайте','sms')],
j4=[('многоквартирном','fasad'),('хозяину','sms'),('фото','plesen')],j5=[('родителей','papka'),('договором','papka')],j6=[('балконе','terrasa'),('присмотра','sobaka')],
k1=[('Малага','plyazh'),('холодная','naberezhnaya_bary')],k2=[('банковский','kupyury')],k3=[('приложение','sms'),('продаж','notarius'),('запрос','pismo')],
k4=[('мебель','divan'),('улице','naberezhnaya_bary')],n1=[('платите','perila'),('письменно','pismo')],n2=[('негде','perila'),('судья','uchrezhdenie')],
n3=[('ночам','okno'),('соседи','perila'),('посуточно','terrasa')],n4=[('сын','notarius'),('наследством','papka')],n5=[('письмом','pismo'),('условиях','fasad')],
n6=[('многоквартирном','fasad'),('лифт','perila'),('покупаете','notarius')],n7=[('Ремонт','master'),('течёт','stiralka')],o1=[('светофоры','ulica'),('телефоны','sms'),('вода','uzhin')])
for k,L in A.items():
    t=s[k]['text']; b=s[k]['br']; old=[x for x in b if not(x[1] in os.listdir('bank') or ':' not in x[1])]
    X=old+[list(x) for x in L]; R=[]
    for a,i in X:
        p=pos(t,a)
        if p is None: print('НЕТ СЛОВА',k,a); continue
        if ':' not in i and not os.path.exists(f'bank/{i}.png'): print('НЕТ ФОТО',i); continue
        R.append((p,a,i))
    R.sort(); s[k]['br']=[[a,i] for p,a,i in R]
    print(k,len(t.split()),[(p,i.split(':')[0]) for p,a,i in R])
v=[x for x in s['j6']['br']]; s['j6']['br']=[['собака','sobaka'],['штраф','vopros:??? €|какой штраф?|gray=>от 500 €|если одна дольше суток|red=>500']]+[x for x in v if x[1]!='sobaka' and not x[1].startswith('num:500')]+[]
s['n5']['br']=[x for x in s['n5']['br']]
s['47']['cuts'][0][0]=75.1
json.dump(s,open(f,'w'),ensure_ascii=False,indent=1); print(s['j6']['br'])
s['n4']['br']=[['остаётся' if a=='Договор' else a,i] for a,i in s['n4']['br']]
for k in A:
    t=s[k]['text']; X=sorted((pos(t,a),a,i) for a,i in s[k]['br']); C=[p for p,a,i in X if ':' in i]
    Y=[x for x in X if ':' in x[2] or all(abs(x[0]-c)>8 for c in C)]; s[k]['br']=[[a,i] for p,a,i in Y]
    print(k,len(Y),'выпали',[x[2] for x in X if x not in Y])
json.dump(s,open(f,'w'),ensure_ascii=False,indent=1)
