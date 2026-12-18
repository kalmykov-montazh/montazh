# python3 pauza.py file.wav t1 t2 ... — для каждой точки ищет самое тихое место ±0.35 с (окно 0.06 с), печатает время и дБ
import sys,numpy as np;sys.path.insert(0,'/home/claude/p2');import rezy
_,db=rezy.load(sys.argv[1]);w=6
for t in map(float,sys.argv[2:]):
    a,b=int((t-0.35)*100),int((t+0.35)*100);m=[db[i:i+w].mean() for i in range(a,b)];i=int(np.argmin(m))
    print(t,'->',round((a+i+w/2)/100,2),round(m[i]))
