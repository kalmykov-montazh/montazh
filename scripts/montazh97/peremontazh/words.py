# words.py файл.wav -> слова с временем, кусками ~7 с по тихим местам; печать и json
import sys,json,subprocess,numpy as np
sys.path.insert(0,'/home/claude/p2'); import rezy
f=sys.argv[1]; _,db=rezy.load(f); L=len(db)/100; t=0; out=[]
while t<L-0.1:
    e=min(L,t+7)
    if e<L-1: i0,i1=int((e-1.5)*100),int(e*100); e=(i0+int(np.argmin(np.convolve(db,np.ones(9)/9,'same')[i0:i1])))/100
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.3f}','-to',f'{e:.3f}','-i',f,'-af','adelay=300,apad=pad_dur=0.5','/tmp/ww.wav'])
    subprocess.run([rezy.W_CLI,'-m',rezy.MODEL,'-f','/tmp/ww.wav','-l','ru','-t','2','-ml','1','-sow','-oj','-of','/tmp/ww','-bs','1','-bo','1','-ac','768'],capture_output=True)
    for x in json.load(open('/tmp/ww.json'))['transcription']:
        w=x['text'].strip(); s=t+x['offsets']['from']/1000-.3; z=t+x['offsets']['to']/1000-.3
        if w and s<e+.05: out.append([w,round(max(t,s),2),round(min(e,z),2)])
    t=e
json.dump(out,open(f[:-4]+'_w.json','w'),ensure_ascii=False)
sm=np.convolve(db,np.ones(5)/5,'same'); fl=np.percentile(sm,10); print('фон',round(fl),' тихие места:')
i=0;q=[]
while i<len(sm):
    if sm[i]<fl+7:
        j=i
        while j<len(sm) and sm[j]<fl+7: j+=1
        if j-i>=12: q.append(f'{i/100}-{j/100}')
        i=j
    else: i+=1
print(' '.join(q)); print(' '.join(f'{w}[{s}]' for w,s,e in out))
