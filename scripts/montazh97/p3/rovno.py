# rovno.py — чинит сбитое время слов: слишком длинное слово рядом с пачкой «мгновенных» — раздаём время по длине слов
def fix(W):
    n=0; bad=lambda w:(w['e']-w['s'])<0.028*len(w['w'].strip('.,?!«»—'))
    for i,w in enumerate(W):
        if w['e']-w['s']<1.3 or w['e']-w['s']<0.16*len(w['w']): continue
        a=i
        while a>0 and bad(W[a-1]) and bool(W[a-1].get('hook'))==bool(w.get('hook')): a-=1
        # одно нормальное слово между «мгновенными» и длинным допускаем
        if a==i:
            k=i-1
            while k>0 and i-k<=4 and not bad(W[k]): k-=1
            if i-k<=4 and bad(W[k]):
                a=k
                while a>0 and bad(W[a-1]): a-=1
        b=i
        if a==i:
            while b+1<len(W) and bad(W[b+1]): b+=1
        if b-a<3: continue
        G=W[a:b+1]; t0,t1=G[0]['s'],G[-1]['e']; L=[len(x['w'])+1.5 for x in G]; s=t0
        for x,l in zip(G,L): d=(t1-t0)*l/sum(L); x['s']=round(s,2); s+=d; x['e']=round(s,2)
        n+=1
    # пачка «мгновенных» слов после дырки (слова сказаны, а время не нашлось) — раскладываем на дырку (18.12.2026)
    i=0
    while i<len(W):
        j=i
        while j<len(W) and bad(W[j]) and bool(W[j].get('hook'))==bool(W[i].get('hook')): j+=1
        if j-i>=3 and i>0 and j<len(W):
            t0,t1=W[i-1]['e'],W[j]['s']; G=W[i:j]; L=[len(x['w'])+1.5 for x in G]
            if 0.8<t1-t0<6 and t1-t0>0.035*sum(L):
                s=t0
                for x,l in zip(G,L): d=(t1-t0)*l/sum(L); x['s']=round(s,2); s+=d; x['e']=round(s,2)
                n+=1
        i=max(j,i+1)
    return n
if __name__=='__main__':
    import json,sys,glob
    for f in sorted(glob.glob('/home/claude/p3/v*/words_final.json')):
        W=json.load(open(f)); long=[(x['w'],x['s'],round(x['e']-x['s'],2)) for x in W if x['e']-x['s']>1.3]
        if long: print(f.split('/')[-2],long,'починено',fix(W))
