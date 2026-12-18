import os,re,json,sys,time
N=sys.argv[1:]
for n in N:
    p=f'rob/{n}/log.txt'
    if not os.path.exists(p): print('НЕТ',n); continue
    L=open(p,errors='replace').read(); t=time.strftime('%H:%M',time.localtime(os.path.getmtime(p))); g=lambda s:(re.findall(s+r'[^\n]*',L) or [''])[-1]
    W=json.load(open(f'rob/{n}/words_final.json')); gap=[(a['w'],round(a['e'],1),b['w']) for a,b in zip(W,W[1:]) if b['s']-a['e']>.9]
    P=[x for x in re.findall(r'\(([\d.]+), ([\d.]+)\)',g('паузы >')) if float(x[1])>.7]
    print(n,t,g('длина')[:16],'| паузы>0.7',P,'| дырки',gap,'|',g('конец тела')[12:][-60:],'|',g('последнее')[-32:],'|',g('громкость хук')[-20:])
