import sys, json, numpy as np
sys.path.insert(0,'/home/claude/work')
exec(open('cam.py').read().split('# реплики:')[0])   # lab, W
C=json.load(open('cam.json')); bad=0
for a,b,v in C:
    if v in ('W','WZ'): continue
    s='S' if v[0]=='L' else 'E'; o='E' if s=='S' else 'S'
    seg=[x for x in lab[int(a/STEP):int(b/STEP)]]
    sp=[x for x in seg if x in 'ESU']
    run=mx=0
    for x in seg:
        run=run+1 if x==o else 0; mx=max(mx,run)
    share=sp.count(s)/max(1,len(sp))
    txt=' '.join(w[2] for w in W if a<=w[0]<b)
    if mx*STEP>=0.6 or share<0.75:
        bad+=1; print('ПЛОХО',round(a,1),round(b,1),v,'доля',round(share,2),'чужой подряд',mx*STEP,txt[:120])
print('крупных', sum(v not in ('W','WZ') for a,b,v in C),'плохих',bad)
