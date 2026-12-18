# kraya_chk.py — на роботе: у каждого реза из spec.json проверить, стоит ли он в тишине сырой записи (иначе слово обрезано)
import json,sys,os,subprocess,numpy as np
S=json.load(open('spec.json')); me,tot=int(sys.argv[1]),int(sys.argv[2]); R={}
for n,v in S.items():
    if not isinstance(v,dict): continue
    for p in (v.get('parts') or [v]):
        if p.get('raw'): R.setdefault(p['raw'],[]).extend((n,c[0],c[1]) for c in p.get('cuts',[]))
for r in sorted(R)[me::tot]:
    f=os.path.normpath('Архив Google Фото/'+r+'.mp4'); subprocess.run(['rclone','copyto','montazh:Брокер/'+f,'x.mp4'])
    q=subprocess.run(['ffmpeg','-v','error','-i','x.mp4','-vn','-ac','1','-ar','16000','-af','highpass=f=100','-f','s16le','-'],capture_output=True).stdout
    x=np.frombuffer(q,np.int16).astype(float)/32768
    if len(x)<16000: print('НЕТ',r); continue
    k=len(x)//160; d=20*np.log10(np.sqrt((x[:k*160].reshape(k,160)**2).mean(1))+1e-6)
    lo,hi=np.percentile(d,8),np.percentile(d,90); th=lo+(hi-lo)*.35
    for n,a,b in R[r]:
        for nm,t in (('начало',a),('конец',b)):
            i=int(t*100)
            if i<15 or i>k-15: continue
            w=d[i-12:i+12]<th; run=m=0
            for z in w: run=run+1 if z else 0; m=max(m,run)
            if m<7:
                pre=(d[i-12:i]>th).mean(); post=(d[i:i+12]>th).mean()
                print(f'? {n} {nm} {t} тишина {m*10}мс до {pre:.2f} после {post:.2f} {r}')
    os.remove('x.mp4')
print('готово')
