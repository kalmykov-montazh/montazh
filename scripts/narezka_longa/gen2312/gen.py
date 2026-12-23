import sys,re,json,runpy,wave,difflib,os,pprint,numpy as np
sys.path[:0]=['/home/claude/w','/home/claude/w/g23']
from pok import syr,N
from cards import G,CUT
P='/home/claude/montazh/scripts/narezka_longa/primery/'; O=P+'konfigi_23.12/'
T={}
for bl in open('/home/claude/w/g23/teksty.txt').read().split('@')[1:]:
    h,t=bl.split('\n',1); n,a,b=h.split(); T[n]=(float(a),float(b),t.strip())
WAV={}
KON={'p38':723.45,'k02':124.33,'k09':617.79,'k10':659.59,'p60':963.06,'p30':609.85,'l19':2056.22}   # хвосты последних слов до тишины
def wav(k):
    if k not in WAV:
        f=f'/home/claude/r/L_{k}_mix.wav'; f=f if os.path.exists(f) else f'/home/claude/r/L_{k}.wav'
        w=wave.open(f); WAV[k]=(np.frombuffer(w.readframes(w.getnframes()),'<i2'),w.getframerate())
    return WAV[k]
def lev(k,t0,t1):
    x,sr=wav(k); y=x[int(t0*sr):int(t1*sr)].astype(float); h=sr//100; m=len(y)//h; e=20*np.log10(np.sqrt((y[:m*h].reshape(-1,h)**2).mean(1))+1); return np.convolve(e,np.ones(5)/5,'same')
def tiho(k,t,d=.4):   # самое тихое место рядом
    e=lev(k,t-d,t+d); i=int(np.argmin(e[5:-5])+5); return round(t-d+i/100,2)
def slova(n):
    W,off,r=syr(n); g=[(w,t+off) for w,t in r['g'] if N(w)]; g=[(w,t,min(t+.6,(g[i+1][1] if i+1<len(g) else t+.5))) for i,(w,t) in enumerate(g)]
    out=[]
    for o,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[N(x[0]) for x in g],[N(x[0]) for x in W],autojunk=False).get_opcodes():
        dig=any(re.search(r'\d',W[j][0]) for j in range(j1,j2))
        if o=='equal' or dig:
            for q,j in enumerate(range(j1,j2)):
                w,a,b,p=W[j]
                if o=='equal' and abs(a-g[i1+q][1])>.8: a,b=g[i1+q][1],g[i1+q][2]   # распознавалки разошлись: верим точной
                if o=='equal' and b-a>1.3: a=max(a,g[i1+q][1]-.1); b=min(b,a+1.2)   # слово растянуто: берём точное начало
                if N(w): out.append([w,round(a,2),round(b,2)])
        else: out+=[[w,round(a,2),round(b,2)] for w,a,b in g[i1:i2]]
    return sorted(out,key=lambda q:q[1])
if __name__=='__main__':
  for n in (sys.argv[1:] or list(T)):
    a,b,t=T[n]; old=runpy.run_path(P+f'konfigi_22.12/{n}.py',init_globals={'D':''}); S=slova(n); k=re.search(r'L_(\w+)_mix',old['snd']).group(1)
    last=[q for q in S if q[1]<b][-1]; bo=old['parts']; ob=max(p['b'] for p in bo)
    if abs(b-ob)>.05: b=tiho(k,max(last[2]+.12,b-.15),.35)
    b=KON.get(n,b)
    if n=='p59': a=tiho(k,1181.75,.3)
    vy=[]; 
    for u,v,_ in CUT.get(n,()): vy+=[(u,v)] if v else []
    cards,(pw,pd)=G[n]
    c={'cam':old['cam'],'snd':old['snd'],'sync':old['sync'],'parts':[dict(a=a,b=b,t=t,z=1.0,tochno=1,**({'vyrez':vy} if vy else {}))],
       'mozhno':[(w,'неудачный дубль, он сам сказал «заново»') for w in {x[2] for x in CUT.get(n,())}],
       'title':old['title'],'title_end':(0,'~'),'cards':cards,'nosub':(),'key':old['key'],'plate':((0,pw),old['plate'][1],pd)}
    for q in ('end_snd','end_seg','end_txt','end_bg','cover','blur','brk','shift','sub_y','okno'):
        if q in old: c[q]=old[q]
    c['kart_ok']=1; pl={'p30':'yuristy','p57':'yuristy','p38':'yuristy','k07':'polet'}.get(n)   # плашка в конце = то, что звучит
    if pl: c['end_pl']=pl
    # время слов в ролике
    ws=t.split(); X=[N(q) for q in ws]; Y=[N(q[0]) for q in S]; tm={}
    I=[i for i,q in enumerate(S) if a-.25<(q[1]+q[2])/2<b+.25 and not any(u<(q[1]+q[2])/2<v for u,v in vy)]
    for i,j,z in difflib.SequenceMatcher(None,X,[Y[i] for i in I],autojunk=False).get_matching_blocks():
        for e in range(z): tm[i+e]=S[I[j+e]][1]
    K=sorted(tm); f=lambda i: tm.get(i) or np.interp(i,K,[tm[q] for q in K]); R=lambda x:(x-a-sum(min(x,v)-u for u,v in vy if x>u))/1.2
    def ref(w):
        w,_,z=w.partition('#'); z=int(z or 1)
        for i,q in enumerate(ws):
            if (q.lower().strip('.,?!')==w[1:].lower()) if w[0]=='=' else q.lower().strip('.,').startswith(w.lower()):
                z-=1
                if z==0: return R(f(i))
        raise SystemExit(f'{n}: нет слова {w}')
    # заголовок: слово около 3-й секунды, не раньше чем 2,6
    fe=min(ref(q[0][1]) for q in cards); ti=max(i for i in range(len(ws)) if R(f(i))<=min(3.0,fe-.02)); w0='='+ws[ti].lower().strip('.,?!'); nn=sum(1 for q in ws[:ti+1] if q.lower().strip('.,?!')==w0[1:]); c['title_end']=(0,w0+(f'#{nn}' if nn>1 else ''))
    # соседние карточки: держится до следующей, если близко
    cc=sorted(cards,key=lambda q:ref(q[0][1])); new=[]
    for i,q in enumerate(cc):
        q=list(q); x=ref(q[0][1]); nx=ref(cc[i+1][0][1]) if i+1<len(cc) else None; q=tuple(q)
        if nx is not None and nx-x-q[1]<.6 and nx-x<=q[1]+.6: q=(q[0],(0,cc[i+1][0][1]))+q[2:]
        elif nx is None and x+q[1]>R(b)-.1: q=(q[0],round(R(b)-x-.15,1))+q[2:]
        new.append(q)
    cards=new; c['cards']=cards; en=lambda q: ref(q[1][1]) if isinstance(q[1],tuple) else ref(q[0][1])+q[1]
    ev=[('заголовок',0,R(f(ti)))]+[(q[2]+' '+str(q[0][1]),ref(q[0][1]),en(q)) for q in cards]+[('ПЛАШКА '+pw,ref(pw),ref(pw)+pd)]; ev.sort(key=lambda q:q[1]); L=R(b)
    pok=len(tm)/len(ws); print(f"\n{n}: {L:.0f}+5 с, слов {len(ws)}, привязано {pok:.0%}, вырез {vy}, конец {b}")
    for p,q in zip(ev,ev[1:]+[('конец',L,L)]):
        z='' if q[1]-p[2]>=(.35 if 'ПЛАШКА' in p[0]+q[0] else 0) else f'   !!! НАЕЗД {q[1]-p[2]:.1f}'; z+=f'   пусто {q[1]-p[2]:.0f}' if q[1]-p[2]>9 else ''; print(f"  {p[1]:5.1f}-{p[2]:5.1f} {p[0]}{z}{'   КОРОТКО' if p[2]-p[1]<1.75 else ''}")
    print('  не привязаны:',' '.join(ws[i] for i in range(len(ws)) if i not in tm)[:300])
    open(O+n+'.py','w').write(f'# {n}: полный текст, вырезаны только дубли «заново» (Евгений 23.12.2026)\n'+'\n'.join(f'{q}={pprint.pformat(v,width=100000,sort_dicts=False) if not isinstance(v,set) else repr(v)}' for q,v in c.items())+'\n')
    json.dump(S,open(O+n+'.slova.json','w'),ensure_ascii=False)
