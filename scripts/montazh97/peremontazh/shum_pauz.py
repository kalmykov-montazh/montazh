# shum_pauz.py N… — остался ли в паузах ГОТОВОГО ролика шум: скрип кресла, стук, щелчок (Евгений 31.12.2026 17:28). После raspoznat_gotovoe.sh, берёт /home/claude/w/got/pics
# Пауза — место без слов по обеим программам распознавания. Громче −24 дБ от голоса — «СКРИП?», послушать это место. Скрип прямо под словом программа не видит, его слушать ушами
import json,sys,subprocess,numpy as np
P='/home/claude/w/got/pics/'; bad=0
for n in sys.argv[1:]:
    r=json.load(open(f'{P}r_f_{n}.json')); x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-nostdin','-i',f'{P}f_{n}.opus','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,check=True).stdout,'i2').astype(float)
    h=160; k=len(x)//h; d=20*np.log10(np.sqrt((x[:k*h].reshape(k,h)**2).mean(1))+1); d-=np.percentile(d,80); b=np.zeros(k,bool)
    for w in r['w']: b[max(0,int((w[1]-.06)*100)):int((w[2]+.10)*100)]=1
    for g in r['g']: b[max(0,int((g[1]-.08)*100)):int((g[1]+.063*len(g[0])+.08)*100)]=1
    i=0; o=[]; t=[]
    while i<k:
        if b[i]: i+=1; continue
        j=i
        while j<k and not b[j]: j+=1
        t+=list(d[i:j])
        if j-i>=5 and np.sort(d[i:j])[-3:].min()>-24: o.append(f'{i/100:.1f} с')
        i=j
    bad+=len(o); print(n,'в паузах',round(float(np.median(t))) if t else '-','дБ от голоса,','СКРИП? '+', '.join(o) if o else 'чисто')
sys.exit(1 if bad else 0)
