import json,runpy,re,sys
from collections import Counter
P='/home/claude/montazh/scripts/narezka_longa/primery/konfigi_22.12/'
N=lambda s:re.sub(r'[^\wа-я]','',s.lower().replace('ё','е'))
def syr(n):
    r=json.load(open(f'/home/claude/w/res/r_{n}.json')); w=r['w']; S=json.load(open(P+n+'.slova.json'))
    d=[round(a-x[1],2) for q,a,b in S for x in w if N(x[0])==N(q) and len(N(q))>5]
    c=Counter(round(x,1) for x in d).most_common(1)[0][0]; e=sorted(x for x in d if abs(x-c)<.25); off=e[len(e)//2]
    return [(x[0],x[1]+off,x[2]+off,x[3]) for x in w],off,r
if __name__=='__main__':
    for n in sys.argv[1:]:
        W,off,r=syr(n); C=runpy.run_path(P+n+'.py',init_globals={'D':''}); 
        print(f"\n=== {n} сдвиг {off:.2f} | {C['title']} | плашка {C['plate']} | конец {C['end_snd'][-6:]} {C['end_txt'][1]} | карт {[(c[2],str(c[3]).split('/')[-1],c[0]) for c in C['cards']]}")
        pr=None;o=''
        for q,a,b,p in W:
            inn=any(x['a']-.1<=(a+b)/2<=x['b']+.1 for x in C['parts'])
            if pr is None or a-pr>.45: o+=f"\n[{a:.1f}] "
            o+=('' if inn else '_')+q+('?' if p<.45 else '')+' '; pr=b
        print(o)
