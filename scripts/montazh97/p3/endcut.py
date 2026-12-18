import rezy,json,sys,subprocess,numpy as np
W={97:(4.79,5.0),99:(5.94,6.48),100:(3.96,4.70),101:(3.96,4.59),102:(4.10,4.74),103:(4.62,5.29),104:(4.66,5.34),105:(4.70,5.56),106:(4.22,5.00)}
res={}
for n,(s,l) in W.items():
    a,db=rezy.load(f'v{n}/end.wav'); db=np.array(db)
    lo=int((s+0.25)*100); hi=int((l+0.35)*100)
    fl=np.percentile(db[:len(db)],8)
    th=max(fl+10,-50); cut=None
    for i in range(lo,hi):
        if (db[i:i+5]<th).all(): cut=i/100;break
    if cut is None:
        sm=np.convolve(db[lo:hi],np.ones(5)/5,'same'); cut=(lo+int(np.argmin(sm)))/100
    cut=round(cut+0.06,2)
    t=rezy.tr(f'v{n}/end.wav',max(0,cut-1.6),cut)
    res[n]=cut; print(n,'cut',cut,'было',json.load(open(f'v{n}/in.json'))['end_seg'][1],'|',t)
json.dump(res,open('endcuts.json','w'))
