import kartochki as K,json,subprocess,numpy as np,soundfile as sf
R=json.load(open('rez.json'));x,sr=sf.read('ch.wav',dtype='float32');x=x if x.ndim==1 else x[:,0];xb,_=sf.read('ch2.wav',dtype='float32');xb=(xb if xb.ndim==1 else xb[:,0])*.891
def skl(ks):
    o=[]
    for a,b in ks:
        q=x if a<10000 else xb;o0=0 if a<10000 else 10000;y=q[int((a-o0)*sr):int((b-o0)*sr)].copy();n=int(.006*sr);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);o.append(y)
    return np.concatenate(o)
def tempo(y,f):
    sf.write('_a.wav',y,sr);subprocess.run(f'ffmpeg -v error -y -i _a.wav -af atempo=1.2 {f}',shell=True,check=True);return sf.read(f)[0]
P=[tempo(skl(k),'_h.wav') for k in R['hk']];B=tempo(skl(R['body']),'_b.wav')
JP,RW=.30,1.0;t=0;ev=[];seg=[];S=lambda s:int(round(s*sr))
for i,p in enumerate(P):
    d=np.ceil(len(p)/sr*30)/30;seg.append((t,d));ev+=[(t+h[0],'karta',.45) for h in K.HK[i]];t+=d
    if i<2:ev.append((t-.03,'vzhik',.55));t+=JP
rw=t+.12;ev.append((rw,'nazad',.5));body=rw+RW;ev.append((body-.05,'shchelk',.7))
tot=np.zeros(S(body+len(B)/sr+.4))
for (a,_),p in zip(seg,P):tot[S(a):S(a)+len(p)]+=p
tot[S(body):S(body)+len(B)]+=B
sf.write('golos.wav',tot,sr)
json.dump(dict(seg=seg,JP=JP,rw=rw,RW=RW,body=body,total=len(tot)/sr),open('tl.json','w'));print(seg,rw,body,len(tot)/sr)
subprocess.run('ffmpeg -v error -y -i golos.wav -af "highpass=f=75,equalizer=f=3000:t=o:w=1.5:g=2.5,equalizer=f=250:t=o:w=1:g=-1.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=2" -ar 48000 g2.wav',shell=True,check=True)
def zv(k):
    r=np.random.default_rng(3);n=S({'karta':.16,'vzhik':.26,'nazad':1.0,'shchelk':.08}[k]);u=np.arange(n)/sr;w=r.standard_normal(n)
    def bp(z,f1,f2):
        F=np.fft.rfft(z);f=np.fft.rfftfreq(len(z),1/sr);F*=np.exp(-(np.log((f+1)/np.sqrt(f1*f2))/np.log(f2/f1)*1.6)**2);z=np.fft.irfft(F,len(z));return z/np.abs(z).max()
    if k=='karta':return bp(w,500,3200)*np.exp(-u*42)*np.minimum(1,u*900)+.5*np.sin(2*np.pi*150*u)*np.exp(-u*38)
    if k=='vzhik':return (bp(w,500,1500)*(1-u/u[-1])+bp(w,1800,6000)*(u/u[-1]))*np.sin(np.pi*u/u[-1])**2
    if k=='shchelk':return bp(w,1500,5000)*np.exp(-u*170)+.4*np.sin(2*np.pi*1100*u)*np.exp(-u*130)
    tr=(np.sin(2*np.pi*(9+22*u)*u)>.1)*1.;tr=np.convolve(tr,np.ones(200)/200,'same')
    v=P[2][::-1][::6];v=np.pad(v,(0,max(0,n-len(v))))[:n]
    return (bp(w,900,5200)*(.35+.65*tr)*.7+np.sin(2*np.pi*np.cumsum(700+1500*u)/sr)*.1+v*1.5)*np.minimum(1,np.minimum(u*20,(1-u)*14))
for t0,k,g in K.zvuki(body):ev.append((t0,k,g))
y,_=sf.read('g2.wav');rms=np.sqrt(np.mean(y[np.abs(y)>.02]**2))
for t0,k,g in ev:
    z=zv(k);z=z/np.abs(z).max();a=S(t0);y[a:a+len(z)]+=z[:len(y)-a]*g*rms*1.5
sf.write('mix.wav',y,sr)
subprocess.run('ffmpeg -v error -y -i mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11,volume=2.4dB,alimiter=limit=0.84:level=disabled" -ar 48000 mixf.wav',shell=True,check=True)
print(subprocess.run('ffmpeg -hide_banner -i mixf.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2',shell=True,capture_output=True,text=True).stdout)
