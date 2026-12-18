# Точные таймкоды слов: распознавание кусками ~7 с (на длинном файле whisper уплывает). python3 wcchunk.py v97
import json, sys, subprocess, numpy as np, rezy
d=sys.argv[1]; S=json.load(open(f'{d}/segs.json'))['body'] if len(sys.argv)<3 else json.load(open(f'{d}/segs_body.json'))
a,db=rezy.load(f'{d}/osn.wav'); out=[]
for s0,s1 in S:
    t=s0
    while t<s1-0.05:
        e=min(s1,t+7.0)
        if e<s1-1.0:
            i0,i1=int((e-1.5)*100),int(e*100); e=(i0+int(np.argmin(db[i0:i1])))/100
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.3f}','-to',f'{e:.3f}','-i',f'{d}/osn.wav','-af','adelay=300,apad=pad_dur=0.5','/tmp/wc.wav'])
        subprocess.run([rezy.W_CLI,'-m',rezy.MODEL,'-f','/tmp/wc.wav','-l','ru','-t','2','-ml','1','-sow','-oj','-of','/tmp/wc','-bs','1','-bo','1','-ac','768'],capture_output=True)
        for x in json.load(open('/tmp/wc.json'))['transcription']:
            w=x['text'].strip()
            if not w: continue
            ws=t+x['offsets']['from']/1000-0.3; we=t+x['offsets']['to']/1000-0.3
            if ws<e+0.05: out.append({'w':w,'s':round(max(t,ws),3),'e':round(min(e,we),3)})
        t=e
json.dump({'transcription':[{'text':' '+x['w'],'offsets':{'from':int(x['s']*1000),'to':int(x['e']*1000)}} for x in out]},open(f'{d}/osn_wc2.json','w'),ensure_ascii=False)
print(len(out),'слов')
