# Общий лист с номерами для Евгения (номер = поле n в плане). Запускать там, где лежат листы тем; пути D и вывода поправить.
import json,textwrap
from PIL import Image,ImageDraw,ImageFont
D='/mnt/user-data/uploads/Опись/_ревизия 28.12/listy6/'
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
P=json.load(open('scripts/bank_kadrov/plan_2026-12-29_архив.json'));P.sort(key=lambda x:(x['src'],x['s']));T={}
for x in P:T.setdefault(x['tema'],[]).append(x)
O=['Город Валенсия','Дорога и машина','Рынок и магазин','Море и пляж','Фальяс','Горы и река','Рождество в Валенсии','Самолёт и дорога в Испанию','Харьков и война']
R=[t for t in ('Жильё и переезд','Ремонт и стройка','Затмение','Закат','Митинги и толпа','Погода')]
C=8;num=0;pages=[[],[],[]]
G=[(t,[(t,i,x) for i,x in enumerate(T[t])]) for t in O]+[('Жильё, ремонт улиц, затмение, закат, забастовка, дождь',[(t,i,x) for t in R for i,x in enumerate(T[t])])]
where={0:0,1:0,2:1,3:1,4:1,5:2,6:2,7:2,8:2,9:2}
for g,(n,L) in enumerate(G):
    H=Image.new('RGB',(C*180+20,44),(20,30,60));ImageDraw.Draw(H).text((12,8),f'{n} — {len(L)}',fill='white',font=F(24));pages[where[g]].append(H)
    for r in range(0,len(L),C):
        S=Image.new('RGB',(C*180+20,366),'white');d=ImageDraw.Draw(S)
        for k,(t,i,x) in enumerate(L[r:r+C]):
            num+=1;src=Image.open(f'{D}{t} 2026-12-29_архив.jpg');S.paste(src.crop((340,i*326+25,508,i*326+324)),(10+k*180,4))
            d.rectangle((10+k*180,4,48+k*180,28),fill=(200,20,30));d.text((14+k*180,8),str(num),fill='white',font=F(15))
            for j,l in enumerate(textwrap.wrap(x['name'],20)[:3]):d.text((10+k*180,308+j*17),l,fill='black',font=F(12))
        pages[where[g]].append(S)
for i,L in enumerate(pages):
    S=Image.new('RGB',(C*180+20,sum(b.height for b in L)),'white');y=0
    for b in L:S.paste(b,(0,y));y+=b.height
    S.save(f'/home/claude/Кадры из архива - лист {i+1}.jpg',quality=88)
print(num)
