import json,sys,numpy as np,rezy
def wc(f):
    D=json.load(open(f)); return [{'w':s['text'].strip(),'s':s['offsets']['from']/1000} for s in D['transcription'] if s['text'].strip()]
for n in sys.argv[1:]:
    d=f'v{n}'; ew=wc(f'{d}/end_wc.json'); a,db=rezy.load(f'{d}/end.wav'); fl=float(np.percentile(db,8))
    k=max(i for i,x in enumerate(ew) if x['w'].lower().startswith('сайт'))
    i=int((ew[k]['s']+0.3)*100); res=None
    while i<len(db)-10:
        if (db[i:i+8]<max(fl+8,-48)).all(): res=(i+4)/100; break
        i+=1
    print(n,'тишина после «сайте» с',res,'пол',round(fl),'|',rezy.tr(f'{d}/end.wav',res-1.6,res),'| дальше:',rezy.tr(f'{d}/end.wav',res,res+1.2))
