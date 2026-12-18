import wave,numpy as np,runpy,sys,os
K={}
def load(f):
    if f not in K:
        w=wave.open(f);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),'i2').reshape(-1,w.getnchannels()).mean(1)/32768;n=r//100;d=20*np.log10(np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1))+1e-6);d=np.convolve(d,np.ones(3)/3,'same');K[f]=(d,max(-64,np.percentile(d,5)+10),max(-64,np.percentile(d,90)-32))
    return K[f]
def old(rd,thr,v,lim=22):
    i=i0=int(round(v*100));lo=rd[i];il=i
    while abs(i-i0)<lim:
        if rd[i]<thr:return (i+1)/100
        if rd[i]<lo:lo,il=rd[i],i
        elif rd[i]>lo+9 and lo<-42:return il/100
        i+=1
    return il/100
out=[]
for id in sys.argv[1:]:
    C=runpy.run_path(f'/home/claude/kl/{id}/cfg.py');rd,thr,thk=load(C['snd'].replace('_mix',''))
    for k,p in enumerate(C['parts']):
        i0=int(round(p['b']*100)); s=[j for j in range(i0,i0+17) if (rd[j:j+4]<thk).all()]; o=old(rd,thr,p['b']); n=(s[0]+4)/100 if s else o
        if p.get('tochno'): tail='ТОЧНО'; n=o=p['b']
        else: tail='' if n-o<=.07 else 'ДОЛЬШЕ'
        if tail or (not s): print(id,k,p['b'],o,n,tail,'тишины нет' if not s else '',p['t'][-22:], 'после:',rd[i0:i0+30:3].round().astype(int))
