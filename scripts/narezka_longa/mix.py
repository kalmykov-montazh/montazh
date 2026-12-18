# python3 mix.py L_kli … : L_x.wav + L_x_clean.wav → L_x_mix.wav
# Шумодав обнуляет тихие хвосты слов («Валенсии», «двадцать»). Здесь хвосты берём из сырой записи: 0,35 с после голоса и 0,06 с перед ним.
import sys,wave,numpy as np
R='/home/claude/r/'
def rd(f):
    w=wave.open(f); c=w.getnchannels(); return np.frombuffer(w.readframes(w.getnframes()),'i2').reshape(-1,c)[:,0].astype(np.float32),w.getframerate()
for n in sys.argv[1:]:
    a,r=rd(R+n+'.wav'); b,_=rd(R+n+'_clean.wav'); m=min(len(a),len(b)); h=r//100; m=m//h*h; a,b=a[:m],b[:m]
    L=lambda x: 20*np.log10(np.sqrt((x.reshape(-1,h)**2).mean(1))+1)
    la,lb=L(a),L(b); sp=lb>np.percentile(lb,90)-22; g=10**((np.median(lb[sp]-la[sp]))/20)
    k=len(sp); near=np.zeros(k,bool); c=99
    for i in range(k):
        c=0 if sp[i] else c+1; near[i]|=0<c<=35
    c=99
    for i in range(k-1,-1,-1):
        c=0 if sp[i] else c+1; near[i]|=0<c<=6
    w=np.convolve(near.astype(np.float32),np.ones(3)/3,'same'); W=np.interp(np.arange(m),np.arange(k)*h+h/2,w).astype(np.float32)
    o=np.clip(b*(1-W)+a*g*W,-32768,32767).astype('i2'); f=wave.open(R+n+'_mix.wav','wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(r); f.writeframes(o.tobytes()); f.close(); print(n,'усиление',round(float(g),2),'восстановлено',round(near.mean()*100),'%')
