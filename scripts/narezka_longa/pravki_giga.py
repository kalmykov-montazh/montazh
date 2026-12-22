# pravki_giga.py ролик… : конфиг 19.12 + ручные правки (pravki_2212.py) + автоправки по слогам GigaAM -> konfigi_22.12 (22.12.2026)
# 1) начало куска к первому звуку первого слова, 2) конец куска после последнего слога, 3) «э» и длинные паузы внутри вырезаны, 4) время слов для субтитров
import json,sys,re,wave,os,difflib,numpy as np
N=os.path.dirname(os.path.abspath(__file__)); G=json.load(open(sys.argv[1])); RA=sys.argv[2]; sys.path.insert(0,N); import pravki_2212 as H
norm=lambda q: re.sub(r'[^а-яa-z0-9]','',q.lower().replace('ё','е'))
for n in sys.argv[3:]:
    src=open(f'{N}/primery/konfigi_19.12/{n}.py').read().rstrip(); C={}; exec(src,C); P=[dict(p) for p in C['parts']]; M=H.P.get(n,{}); S=json.load(open(f'{N}/primery/konfigi_19.12/{n}.slova.json')); w=wave.open(RA+'/'+C['snd'].split('/')[-1]); sr=w.getframerate(); W=[]; print('==',n)
    for k,p in enumerate(P):
        o=M.get(k,{}); T=[]
        for t,v in G[n][k]:
            s=t.startswith((' ','▁')); c=t.strip(' ▁')
            if s or not T: T.append({'w':'','s':v,'l':[]})
            if c: T[-1]['w']+=c; T[-1]['l'].append(v)
        T=[q for q in T if q['l']]; A=p['a']-.6; w.setpos(int(A*sr)); x=np.frombuffer(w.readframes(int((p['b']+.6-A)*sr)),'<i2')/32768; h=sr//100; L=20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1))+1e-6); L=np.convolve(np.pad(L,1,'edge'),np.ones(3)/3,'valid'); v9=np.percentile(L,90)
        lv=lambda a,b: L[max(0,int((a-A)*100)):max(1,int((b-A)*100))]
        def dno(a,b): q=lv(a,b); return round(a+int(np.argmin(q))/100,2) if len(q) else round(a,2)
        if 'a' in o: p['a']=o['a']
        I=[q for q in T if q['l'][0]>=p['a']-.06 and q['l'][0]<(o.get('b',p['b'])-.02)]
        if 'a' not in o and I and I[0]['l'][0]-p['a']>.2: a=dno(I[0]['l'][0]-.16,I[0]['l'][0]-.05); print(f" к{k} начало {p['a']} -> {a} ({I[0]['w']})"); p['a']=a
        if 'b' in o: p['b']=o['b']
        elif I:
            e=I[-1]['l'][-1]; nx=[q['l'][0] for q in T if q['l'][0]>e+.01]; lim=min(e+.34,(nx[0]-.04) if nx else 9e9); b=None; t=e+.05
            while t<lim-.03:
                q=lv(t,t+.05)
                if len(q) and q.max()<v9-22: b=round(t+.03,2); break
                t+=.01
            if b is None: b=dno(e+.06,lim) if lim>e+.08 else p['b']
            if abs(b-p['b'])>.035: print(f" к{k} конец {p['b']} -> {b} ({I[-1]['w']}, дальше {nx[0] if nx else '-'})"); p['b']=b
        vz=list(o.get('vyrez',[]))
        for q0,q1 in zip(I,I[1:]):
            e,s=q0['l'][-1],q1['l'][0]
            if s-e<.42 or any(u<s and v>e for u,v in vz): continue
            q=lv(e+.2,s-.14); go=(q>v9-16).sum() if len(q) else 0
            if go>=6: u,v=dno(e+.07,e+.2),dno(s-.16,s-.05); z='ЭЭ'
            elif s-e>.62: u,v=round(e+.26,2),round(s-.2,2); z='пауза'
            else: continue
            if v-u>.05: vz.append((u,v)); print(f" к{k} {z} {u}-{v} ({q0['w']} | {q1['w']})")
        if vz: p['vyrez']=vz
        for z in ('t','gap','v','tiho'):
            if z in o: p[z]=o[z]
        # время слов
        R=[list(q) for q in S if p['a']-.25<(q[1]+q[2])/2<p['b']+.25 and norm(q[0])]; J=[q for q in T if p['a']-.06<=q['l'][0]<p['b'] and not any(u<=q['l'][0]<v for u,v in vz)]; txt=[q for q in p['t'].split()]
        gx=[norm(q['w']) for q in J]; tx=[norm(q) for q in txt]; en=lambda j: min(J[j]['l'][-1]+.1,J[j+1]['l'][0]-.03) if j+1<len(J) else min(J[j]['l'][-1]+.12,p['b']); st=lambda j: max(p['a'],J[j]['l'][0]-.05)
        for op,i0,i1,j0,j1 in difflib.SequenceMatcher(None,tx,gx,autojunk=False).get_opcodes():
            if op=='equal':
                for z in range(i1-i0): W.append([txt[i0+z],round(st(j0+z),2),round(en(j0+z),2)])
            elif i1>i0:
                if j1>j0:
                    u,v=st(j0),en(j1-1)
                else:
                    u=W[-1][2] if W else p['a']; v=u+.2
                m=i1-i0
                if j1-j0==m:
                    for z in range(m): W.append([txt[i0+z],round(st(j0+z),2),round(en(j0+z),2)])
                else:
                    for z in range(m): W.append([txt[i0+z],round(u+(v-u)*z/m,2),round(u+(v-u)*(z+1)/m,2)])
                if [re.sub(r'\d','',q) for q in tx[i0:i1]]!=['']*m and not (j1-j0==m and all(difflib.SequenceMatcher(None,a_,b_).ratio()>.6 for a_,b_ in zip(tx[i0:i1],gx[j0:j1]))): print(f"   к{k} текст «{' '.join(txt[i0:i1])}» / голос «{' '.join(gx[j0:j1])}»")
            elif j1>j0: print(f"   к{k} в голосе лишнее «{' '.join(gx[j0:j1])}» {J[j0]['l'][0]}")
    out=src+'\n# --- правки 22.12.2026 (прослушка GPT-6.3 Astra, слоги GigaAM)\nparts='+repr(P)+'\n'
    e=C['end_snd'][-6:-4]; e1=H.KON.get(e)
    if e1: out+=f"end_seg=({C['end_seg'][0]},{e1})\n"
    if n in H.PL: out+=f"plate=({C['plate'][0]!r},{H.PL[n]!r},{C['plate'][2]})\n"
    out+=H.X.get(n,'')
    open(f'{N}/primery/konfigi_22.12/{n}.py','w').write(out); json.dump(W,open(f'{N}/primery/konfigi_22.12/{n}.slova.json','w'),ensure_ascii=False)
