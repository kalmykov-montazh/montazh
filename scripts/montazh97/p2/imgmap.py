# Картинка для подсказки i лежит в файле подсказки i+1 (сдвиг очереди с 100_3)
import os,shutil,sys
U='/mnt/user-data/uploads/Downloads'
NAMES={100:['ulica','terrasa','parkovka','turisty','gruzovik'],101:['noutbuk','ochered','sms','fleshka'],102:['perevod','uzhin','nalogovaya','master'],
103:['uvedomlenie','kupyury','kalendar','kabinet'],104:['trassa','povorotnik','patrul','gorod'],105:['kotel','truba','plesen','lampochka','stiralka'],106:['perevod','notarius','klyuchi','bank','papka']}
P=['yuristy','vnzh','zashita_vnzh','ipoteka','pokupka','arenda','nalogi','avto','upravlenie','shpargalki','gid_valensiya','kalkulyator','shkoly','strahovka','oteli']
order=[f'p2_{n}_{k+1}.png' for n in NAMES for k in range(len(NAMES[n]))]+[f'plashka_{p}.png' for p in P]+['zz_extra.png']
dest=[(n,NAMES[n][k]) for n in NAMES for k in range(len(NAMES[n]))]+[('pl',p) for p in P]
for i,(n,name) in enumerate(dest):
    if (n,name) in [(100,'ulica'),(100,'terrasa')]: src=order[i]
    else: src=order[i+1]
    f=f'{U}/{src}'
    if not os.path.exists(f): continue
    out=f'v{n}/img/{name}.png' if n!='pl' else f'plashki/{name}.png'
    os.makedirs(os.path.dirname(out),exist_ok=True); shutil.copy(f,out)
print('ok')
