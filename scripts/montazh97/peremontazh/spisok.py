# spisok.py N… — собрать «_НОВЫЙ МОНТАЖ - список.txt» из сданных (w/sdano.txt копит номера)
import json,sys,os,time
M=json.load(open('w/papki_spisok.json')); p='w/sdano.txt'; s=open(p).read().split() if os.path.exists(p) else []
for n in sys.argv[1:]:
    if n not in s: s.append(n)
open(p,'w').write(' '.join(s)); D={}
for n in s:
    d=M[n][0] if n in M else None
    if not d: print('нет в карте',n); continue
    a,b=d.split('\\',1); D.setdefault(a,[]).append(b)
# дописываем к тому, что уже в файле на Диске (его правят и другие чаты): перед запуском свежую копию взять с Диска
_f='/mnt/user-data/uploads/Монтаж!/Брокер/Готовые/Шортсы/_НОВЫЙ МОНТАЖ - список.txt'; _a=None
if os.path.exists(_f):
    for _l in open(_f).read().split('\n'):
        if _l.startswith('Папка «'): _a=_l[7:-2]
        elif _l.strip() and _a and not _l.startswith(('97-106','Всё остальное')) and _l not in D.setdefault(_a,[]): D[_a].append(_l)
t='РОЛИКИ В НОВОМ МОНТАЖЕ (дописывает Claude после каждой партии)\nОбновлено: '+time.strftime('%d.%m.%Y, %H:%M')+'\n'
for a in D: t+=f'\nПапка «{a}»:\n'+'\n'.join(sorted(D[a]))+('\n97-106 и новее (их делал другой чат)' if a=='Шортс Склейки' else '')+'\n'
t+='\nВсё остальное пока в старом монтаже.\n'; open('/mnt/user-data/outputs/spisok.txt','w').write(t); print(len(s)); print(t)
