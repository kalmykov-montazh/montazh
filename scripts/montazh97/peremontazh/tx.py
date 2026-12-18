# tx.py "имя" … — короткий текст записи: метка времени каждые ~5 с, | — тишина длиннее 0,5 с (начало-конец)
import sys,re
for n in sys.argv[1:]:
    L=open(f'/home/claude/w/raw/{n}.txt').read().split('\n'); T=re.findall(r'(\S+?)\[([\d.]+)\]',L[-2] if L[-1]=='' else L[-1]); Q=[tuple(map(float,q.split('-'))) for l in L for q in re.findall(r'\b[\d.]+-[\d.]+\b',l) if not '[' in l and re.match(r'^[\d.]+-[\d.]+( |$)',l)]
    Q=[q for q in Q if q[1]-q[0]>.5]; print('\n==',L[0]); o=[]; last=-9; qi=0
    for w,t in T:
        t=float(t)
        while qi<len(Q) and Q[qi][0]<=t: o.append(f'|{Q[qi][0]}-{Q[qi][1]}|'); qi+=1
        if t-last>=5: o.append(f'[{t:.0f}]'); last=t
        o.append(w)
    print(' '.join(o))
