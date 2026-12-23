import json,re,difflib,sys
S=json.load(open('/home/claude/montazh/scripts/montazh97/peremontazh/spec.json'))
nz=lambda t:[re.sub(r'[^\wё%]','',x.lower()).replace('ё','е') for x in t.replace('-',' ').replace('–',' ').split() if re.sub(r'[^\w%]','',x)]
def ops(T,A):
    o=[]
    for op,a,b,c,d in difflib.SequenceMatcher(None,T,A,autojunk=False).get_opcodes():
        if op!='equal': o.append((a,b,c,d))
    return o
for n in (sys.argv[1:] or open('vse.txt').read().split()):
    R=json.load(open(f'sobr2/f_{n}.wav')); T=nz(S[n]['text']); G=[(nz(x[0]) or [''])[0] for x in R['g']]; W=[(nz(x[0]) or [''])[0] for x in R['w']]
    iw={}
    for a,b,c,d in ops(T,W):
        iw.setdefault(a,set()).update(W[c:d]); 
        for k in range(a,b+1): iw.setdefault(k,set()).add('§')
    for a,b,c,d in ops(T,G):
        if a==0 and c==0 or a>=len(T): continue
        x,y=T[a:b],G[c:d]
        if not set(range(a-1,b+2))&set(iw): continue
        sx,sy=''.join(x),''.join(y)
        if sx and sy and (difflib.SequenceMatcher(None,sx,sy).ratio()>.55 or re.search('[a-z0-9]',sx)): continue
        if not (set(y)&set().union(*[iw.get(k,set()) for k in range(a-1,b+2)]) or (x and not y)): continue
        print(n,f"{R['g'][c][1]:.0f}с" if c<len(G) else '',' '.join(T[max(0,a-4):a]),f"[{' '.join(x)} → {' '.join(y)}]",' '.join(T[b:b+4]))
