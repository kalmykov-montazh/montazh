import json,sys,numpy as np,rezy
def wc(f):
    D=json.load(open(f)); return [{'w':s['text'].strip(),'s':s['offsets']['from']/1000} for s in D['transcription'] if s['text'].strip()]
for n in sys.argv[1:]:
    d=f'v{n}'; ew=wc(f'{d}/end_wc.json'); a,db=rezy.load(f'{d}/end.wav')
    k=max(i for i,x in enumerate(ew) if x['w'].lower().startswith('сайт'))
    s0=ew[k]['s']; nx=ew[k+1]['s'] if k+1<len(ew) else s0+0.8
    i0,i1=int((s0+0.15)*100),int((max(nx,s0+0.3)+0.15)*100)
    e1=(i0+int(np.argmin(db[i0:i1])))/100
    old=json.load(open(f'{d}/in.json')).get('end_seg')
    print(n,'старый',old,'новый',e1,'|',rezy.tr(f'{d}/end.wav',max(0,e1-2.2),e1))
