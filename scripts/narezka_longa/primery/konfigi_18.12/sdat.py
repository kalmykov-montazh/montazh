# python3 sdat.py p01 p31 … → папки в outputs и json для отправки на Диск
import sys,shutil,os,json
sys.path.insert(0,'/home/claude/up')
from up import D,txt
O='/mnt/user-data/outputs/nz'; R='G:\\Мой диск\\Монтаж!\\Брокер\\На проверке\\Нарезки из лонгов — новый формат 18.12\\'
L=[]
for i in sys.argv[1:]:
    n=D[i][0].replace('°',' градуса').replace(',','.') if '°' in D[i][0] else D[i][0]
    d=f'{O}/{i}'; os.makedirs(d,exist_ok=True); k=f'/home/claude/kl/{i}/'
    shutil.copy(k+'final.mp4',d+'/v.mp4'); shutil.copy(k+'oblozhka.jpg',d+'/o.jpg')
    open(d+'/u.txt','w').write(txt(i)); open(d+'/p.txt','w').write(D[i][1])
    for a,b in (('v.mp4',f'!!! {n}.mp4'),('o.jpg','обложка.jpg'),('u.txt','упаковка.txt'),('p.txt','плейлист.txt')): L.append(dict(stagedPath=f'{d}/{a}',devicePath=f'{R}{n}\\{b}'))
print(json.dumps(L,ensure_ascii=False))
