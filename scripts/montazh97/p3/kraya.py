# python3 kraya.py file.wav '[[a,b],...]' — тишина в начале и в конце каждого куска (речь > -40 дБ), чтобы куски начинались прямо перед словом
import sys,json,numpy as np;sys.path.insert(0,'/home/claude/p2');import rezy
_,db=rezy.load(sys.argv[1]);R=json.loads(sys.argv[2])
for r in R:
    a,b=int(r[0]*100),int(r[1]*100);sp=np.where(np.convolve(db[a:b]>-40,np.ones(8),'same')>=5)[0]
    if not len(sp): print(r,'НЕТ РЕЧИ');continue
    h,t=sp[0]/100,(b-a-sp[-1])/100
    print(r,'тишина в начале',h,'в конце',t,'ПЛОХО' if h>0.35 or t>0.45 else 'ок', '-> начало',round(r[0]+h-0.12,2))
