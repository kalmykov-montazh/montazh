# hvosty.py — концы кусков: рез попал в короткую паузу внутри слова («да|ты»)? печатает подозрительные места и уровни
import subprocess,numpy as np,os,sys,json
def lev(S,t0,d):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(d),'-i',S,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,'<i2')/32768
    n=160; return np.array([20*np.log10((x[i*n:(i+1)*n]**2).mean()**.5+1e-6) for i in range(len(x)//n)])
for i in sys.argv[1:] or sorted(d for d in os.listdir('kl') if os.path.exists(f'kl/{d}/cfg.py')):
    C={}; exec(open(f'kl/{i}/cfg.py').read(),C); P=C['parts']
    for k,p in enumerate(P):
        b=p['b']
        if k+1<len(P) and abs(P[k+1]['a']-b)<0.05: continue
        L=lev(C['snd'],b-.5,1.0); m=np.percentile(L,90)-14; 
        pre=0
        while pre<50 and L[49-pre]<m: pre+=1
        post=0
        while post<45 and L[50+post]<m: post+=1
        gap=(pre+post)*10
        if gap<170: print(i,k,'рез',b,'тишина до',pre*10,'после',post*10,'мс |',p['t'][-32:],'|',' '.join(f'{v:.0f}' for v in L[30:80:2]))
