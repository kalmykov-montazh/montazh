# Нарезка из лонга, новый формат (18.12.2026): Евгений на весь кадр из отдельной записи камеры, звук из записи экрана,
# карточки (фото, цифра, схема) над головой. python3 narezka.py <папка>/cfg.py [still t1 t2 …]
import sys,os,re,json,subprocess,wave,math
import numpy as np, cv2, kartochki, subs_mix, difflib
sys.path.insert(0,'/home/claude/p4'); import plashki_vybor
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import shumodav   # общий шумодав и глушитель вдохов, один на все виды роликов (23.12.2026)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,SP=1080,1920,30,1.2
R='/home/claude/repo/'; M9,M8=R+'fonts/montserrat-900.ttf',R+'fonts/montserrat-800.ttf'
NAVY,RED,GRN,GRY,YEL=(22,42,84),(206,44,46),(30,140,78),(105,105,115),(255,214,40)
F=lambda s,p=M9: ImageFont.truetype(p,s)
C={}; D=os.path.dirname(os.path.abspath(sys.argv[1])); C['D']=D; exec(open(sys.argv[1]).read(),globals(),C)
SP=C.get('sp',SP)   # нарезка из готового лонга (iz_longa.py): голос уже на скорости 1,2, тогда sp=1
def run(*a): subprocess.run([str(x) for x in a],check=True)
# ---------- звук
def konec_zvuk(y):   # концовка голосом: меряем фон, шумную чистим тем же DeepFilterNet, вдохи убираем всегда (23.12.2026, как в montazh97/peremontazh/job.py)
    h=960; q=np.array([20*np.log10(np.sqrt((y[i:i+h]**2).mean())+1e-6) for i in range(0,len(y)-h,h)]); r_,f_=float(np.percentile(q,85)-np.percentile(q,5)),float(np.percentile(q,5))
    a_,b_=f'{D}/ek.wav',f'{D}/ekc.wav'; w=wave.open(a_,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); w.close()
    if r_<42:
        c_=shumodav.chistka(a_,b_,12); print('шум: концовка фон',round(f_),'дБ,','почищена' if c_ else 'ПОЧИСТИТЬ НЕ ВЫШЛО')
        if c_: w=wave.open(b_); z=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels()).mean(1).astype(np.float32)/32768; return np.pad(z,(0,max(0,len(y)-len(z))))[:len(y)]
    else: print('шум: концовка фон',round(f_),'дБ, чистая')
    z,o=shumodav.ubrat(y,48000); print('вдохи: концовка, убавлено',o['vdohov']); return z
def vy(p): return sorted(p.get('vyrez',()))   # вырезы внутри куска: [(начало,конец)] в секундах сырой записи (22.12.2026)
def kuda(p,r):  # время сырой записи -> секунды от начала куска (до ускорения)
    d=0
    for u,v in vy(p): d+=(max(0,min(r,v)-u) if v>u else v-u) if r>u else 0
    return r-p['a']-d
def otkuda(p,q):  # обратно
    r=p['a']+q
    for u,v in vy(p):
        if r>=u-1e-6: r+=v-u
    return r
def seg_audio():
    w=wave.open(C['snd']); ch=w.getnchannels(); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,ch).mean(1)/32768
    # концы и начала слов: дотянуть рез до настоящей тишины (Евгений 18.12.2026: «концовочка на миллисекунды срезана»)
    sn=C['snd'].replace('_clean.wav','.wav').replace('_mix.wav','.wav'); rf=C.get('raw') or (sn if os.path.exists(sn) else C['snd'])
    rw=wave.open(rf); rs=rw.getframerate(); rx=np.frombuffer(rw.readframes(rw.getnframes()),np.int16).reshape(-1,rw.getnchannels()).mean(1)/32768; rn=rs//100; rd=20*np.log10(np.sqrt((rx[:len(rx)//rn*rn].reshape(-1,rn)**2).mean(1))+1e-6); rd=np.convolve(rd,np.ones(3)/3,'same'); thr=max(-64,np.percentile(rd,5)+10); thk=max(thr,np.percentile(rd,90)-32)   # thk: на 32 дБ тише голоса, уже не слышно
    def tyan(v,sg,lim):
        i=i0=int(round(v*100)); lo=rd[i]; il=i
        if sg>0:   # настоящая тишина не короче 0,05 с: провал перед «ц», «т», «к» внутри слова за конец не считаем («двадЦАть» 18.12.2026)
            for j in range(i0,i0+17):
                if (rd[j:j+4]<thk).all(): return (j+4)/100
        while abs(i-i0)<lim and 0<i<len(rd)-1:
            if rd[i]<thr: return (i+(1 if sg>0 else 0))/100
            if rd[i]<lo: lo,il=rd[i],i
            elif rd[i]>lo+9 and lo<-42: return il/100   # дальше начинается соседнее слово
            i+=sg
        return il/100
    for p in C['parts']:
        if not p.get('tochno'):
            a0,b0=p['a'],p['b']; p['a'],p['b']=tyan(a0,-1,8),tyan(b0,1,22)
            if p['a']!=a0 or p['b']!=b0: print(f"рез {a0}-{b0} -> {p['a']}-{p['b']}")
    # ВДОХИ (Евгений 23.12.2026, обязательно): общий глушитель из scripts/shumodav.py, работает только в паузах между словами. Старый tihie задевал тихие звуки внутри слов
    w0,w1=max(0,int((min(p['a'] for p in C['parts'])-6)*sr)),min(len(x),int((max(p['b'] for p in C['parts'])+6)*sr)); GV=np.ones(len(x),np.float32)
    if C.get('avtotiho',1): GV[w0:w1],o_=shumodav.krivaya(x[w0:w1],sr); print('вдохи: убавлено',o_['vdohov'],'из',o_['pauz'],'пауз')
    else: print('вдохи: НЕ УБРАНЫ, выключено avtotiho=0')
    print('шум: тело почищено DeepFilterNet' if re.search('_(mix|clean)\\.wav$',C['snd']) else 'шум: тело НЕ ЧИЩЕНО')
    x=x*GV
    # ПАУЗЫ (23.12.2026): тишину длиннее 0,45 с укорачиваем до 0,28 с сами, слова не трогаем. Поэтому в cfg пишем кусок целиком «от первого слова до последнего», а не режем речь на обрывки
    if C.get('avtopauza',1):
        h_=sr//100; np_=0; dl_=0
        for p in C['parts']:
            y_=x[int(p['a']*sr):int(p['b']*sr)]; m_=len(y_)//h_; l_=20*np.log10(np.sqrt((y_[:m_*h_].reshape(-1,h_)**2).mean(1))+1e-7); tq=l_<np.percentile(l_,90)-32; v_,q_=shumodav.priznaki(y_,sr); k_=min(m_,len(v_)); tq[:k_]&=~shumodav.shipyaschie(q_[:k_],shumodav.golos(v_)[:k_]-v_[:k_]); i=0; V=[tuple(q) for q in p.get('vyrez',())]
            while i<m_:
                j=i
                while j<m_ and tq[j]: j+=1
                if j-i>=45 and i>0 and j<m_:
                    u,v=round(p['a']+i/100+.15,3),round(p['a']+j/100-.13,3)
                    if not any(u<q[1] and v>q[0] for q in V): V.append((u,v)); np_+=1; dl_+=v-u
                i=max(j,i+1)
            p['vyrez']=sorted(V)
        print('паузы: укорочено',np_,'на',round(dl_,1),'с')
    t=0; P=[]; fs=[]
    for k,p in enumerate(C['parts']):
        a,b=p['a'],p['b']; f=f'{D}/p{k}.wav'
        y=x[int(a*sr):int(b*sr)].astype(np.float32).copy(); r_=int(.012*sr); O=C.get('off',0)
        for q in p.get('tiho',()):   # вдохи и щелчки: (начало,конец[,дБ])
            i0,i1=int((q[0]-a)*sr),int((q[1]-a)*sr); i0,i1=max(0,i0),min(len(y),i1); g=np.full(i1-i0,10**((q[2] if len(q)>2 else -24)/20),np.float32); n_=min(r_,len(g)//2)
            if n_: g[:n_]=np.linspace(1,g[0],n_) if i0>0 else g[n_]; g[-n_:]=np.linspace(g[-1],1,n_) if i1<len(y) else g[-n_-1]
            y[i0:i1]*=g
        c_=int(.008*sr)
        for u,v in reversed(vy(p)):
            i0,i1=int((u-a)*sr),int((v-a)*sr); l_,r2=y[:i0].copy(),y[i1:].copy(); m_=min(c_,len(l_),len(r2)); w_=np.linspace(0,1,m_); l_[-m_:]*=1-w_; r2[:m_]*=w_; y=np.concatenate([l_,r2])
        fi=f'{D}/i{k}.wav'; q=wave.open(fi,'wb'); q.setnchannels(1); q.setsampwidth(2); q.setframerate(sr); q.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); q.close(); du=len(y)/sr
        run('ffmpeg','-v','error','-y','-i',fi,'-af',f'afade=t=in:d=0.012,afade=t=out:st={du-0.03:.3f}:d=0.03,atempo={SP},highpass=f=70,volume={p.get("v",0)}dB,apad=pad_dur={p.get("gap",0)}','-ac',1,'-ar',48000,f)
        ww=wave.open(f); L=ww.getnframes()/48000; s=y; n=sr//100; e=np.sqrt((s[:len(s)//n*n].reshape(-1,n)**2).mean(1)); v=(20*np.log10(e+1e-6)>-42).astype(float)
        cv=np.cumsum(v)/max(1,v.sum()); ws=p['t'].split(); tot=sum(len(q)+1 for q in ws); c=0; out=[]
        for q in ws:
            i0=int(np.searchsorted(cv,c/tot+1e-4)); c+=len(q)+1; i1=int(np.searchsorted(cv,min(1,c/tot)-1e-4)); out.append([q,t+i0/100/SP,t+i1/100/SP])
        tochnye(out,a,b,t,p); P.append(dict(p,t0=t,t1=t+L,words=out)); t+=L; fs.append(f)
    open(f'{D}/l.txt','w').write(''.join(f"file '{q}'\n" for q in fs)); run('ffmpeg','-v','error','-y','-f','concat','-safe',0,'-i',f'{D}/l.txt',f'{D}/body.wav')
    # Евгений 22.12.2026, ГЛАВНЕЕ: слова не срезать, «ссылка в шапке профиля» звучит целиком. Конец слова «профиля» в каждой концовке банка; в 31–41 этой фразы в записи нет
    POLN={'01': 6.46, '02': 6.5, '03': 6.08, '04': 6.22, '05': 6.86, '06': 8.76, '07': 6.84, '08': 8.52, '09': 6.58, '10': 6.34, '11': 6.36, '12': 6.5, '13': 5.92, '14': 6.26, '15': 7.26, '16': 5.58, '17': 6.92, '18': 5.6, '19': 6.32, '20': 6.2, '21': 5.68, '22': 7.22, '23': 5.9, '24': 7.2, '25': 7.72, '26': 6.0, '27': 5.82, '28': 5.92, '30': 6.76, '42': 7.36}
    if C.get('end_cam'): return zvuk_cam(P,t)
    e0,e1=C['end_seg']; _m=re.search(r'(\d\d)\.(?:mp4|wav)$',str(C['end_snd'])); e1=max(e1,POLN.get(_m.group(1),e1)) if _m else e1; C['end_seg']=(e0,e1)
    ez_=subprocess.run(['ffmpeg','-v','error','-ss',str(e0),'-to',str(e1),'-i',str(C['end_snd']),'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout; ez_=konec_zvuk(np.frombuffer(ez_,np.float32))
    q=wave.open(f'{D}/ei.wav','wb'); q.setnchannels(1); q.setsampwidth(2); q.setframerate(48000); q.writeframes((np.clip(ez_,-1,1)*32767).astype('<i2').tobytes()); q.close()
    run('ffmpeg','-v','error','-y','-i',f'{D}/ei.wav','-af',f'afade=t=in:d=0.02,afade=t=out:st={e1-e0-0.05}:d=0.05,atempo={SP},highpass=f=70','-ac',1,'-ar',48000,f'{D}/end.wav')
    def lufs(f): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
    gb,ge=-14.5-lufs(f'{D}/body.wav'),-14.5-lufs(f'{D}/end.wav'); G=0.22; TE=t+G; EL=wave.open(f'{D}/end.wav').getnframes()/48000; TT=TE+EL+0.5
    # ЗВУК ПЛАШКИ В ПАУЗУ (23.12.2026, как fin5.py): громкое место звука «дзынь» (0,28–0,68 с) ставим туда, где он молчит, в пределах −2,5…+2 с; на карточки не наезжаем
    t0=pt(P,C['plate'][0]); PD=C['plate'][2]; KV=[(pt(P,e[0]),pt(P,e[1]) if isinstance(e[1],tuple) else pt(P,e[0])+e[1]) for e in C['cards']]
    q=wave.open(f'{D}/body.wav'); bz=np.frombuffer(q.readframes(q.getnframes()),np.int16).astype(np.float32)/32768; bz=np.pad(bz,(0,480)); bd=np.array([20*np.log10(np.sqrt((bz[i:i+480]**2).mean())+1e-9) for i in range(0,len(bz)-480,480)])+gb
    lo=max([max(3.0,t0-2.5)]+[b_+.3 for a_,b_ in KV if a_<t0]); hi=min([t0+2,t-PD-.1]+[a_-PD-.2 for a_,b_ in KV if a_>=t0]); best=None
    for i in range(int(lo*100),max(int(hi*100),int(lo*100))+1):
        if i<0 or i+70>len(bd): continue
        m_=bd[i+28:i+68].mean()+abs(i/100+.18-t0)*1.5
        if best is None or m_<best[0]: best=(m_,i/100)
    ts=best[1] if best else max(0,t0-.18); C['plate_t']=ts+.18; TIHO=-1.5 if best and best[0]<-42 else -4.0; print('плашка в паузе',round(t0,2),'->',round(C['plate_t'],2),'громкость речи там',round(best[0],1) if best else '?','звук',TIHO,'дБ')
    fc=f"[0:a]volume={gb:.2f}dB,apad=whole_dur={TE:.3f}[b];[1:a]volume={ge:.2f}dB,apad=whole_dur={TT-TE:.3f}[e];[b][e]concat=n=2:v=0:a=1[v];[2:a]aresample=48000,aformat=channel_layouts=mono,adelay={int(ts*1000)}:all=1,volume={TIHO}dB[w];[v][w]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.82:level=0[a]"
    run('ffmpeg','-v','error','-y','-i',f'{D}/body.wav','-i',f'{D}/end.wav','-i','/home/claude/p4/vzhih.wav','-filter_complex',fc,'-map','[a]','-ar',48000,f'{D}/audio.wav')
    # ГРОМКОСТЬ ИТОГА -14 (23.12.2026): ограничитель пиков съедал около 2 дБ, готовый ролик выходил на -16,4. Поднимаем, пока не станет -14
    for _ in range(4):
        u_=-14-lufs(f'{D}/audio.wav')
        if u_<.25: break
        run('ffmpeg','-v','error','-y','-i',f'{D}/audio.wav','-af',f'volume={u_:.2f}dB,alimiter=limit=0.82:level=0:attack=5:release=60','-ar',48000,f'{D}/audio2.wav'); os.replace(f'{D}/audio2.wav',f'{D}/audio.wav')
    print('громкость итога',lufs(f'{D}/audio.wav'))
    print('тело',round(t,2),'конец',round(TE,2),'всего',round(TT,2),'громкость',round(gb,1),round(ge,1)); return P,t,TE,TT
def lufs_(f): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
def zvuk_cam(P,t):   # концовка в камеру (25.12.2026): лицо до последнего слова, отдельного голоса нет
    TT=t+.15; gb=-14.5-lufs_(f'{D}/body.wav'); q=wave.open(f'{D}/body.wav'); bz=np.frombuffer(q.readframes(q.getnframes()),np.int16).astype(np.float32)/32768; bz=np.pad(bz,(0,480)); bd=np.array([20*np.log10(np.sqrt((bz[i:i+480]**2).mean())+1e-9) for i in range(0,len(bz)-480,480)])+gb
    t0=pt(P,C['plate'][0]); best=min((bd[i+28:i+68].mean()+abs(i/100+.18-t0)*3,i/100) for i in range(int((t0-.9)*100),int((t0+.9)*100)) if i+70<len(bd)); ts=best[1]; C['plate_t']=ts+.18; TIHO=-1.5 if best[0]<-42 else -5.0; print('плашка в паузе',round(t0,2),'->',round(C['plate_t'],2),'звук',TIHO,'дБ')
    run('ffmpeg','-v','error','-y','-i',f'{D}/body.wav','-i','/home/claude/p4/vzhih.wav','-filter_complex',f"[0:a]volume={gb:.2f}dB,apad=whole_dur={TT:.3f}[v];[1:a]aresample=48000,aformat=channel_layouts=mono,adelay={int(ts*1000)}:all=1,volume={TIHO}dB[w];[v][w]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.82:level=0[a]",'-map','[a]','-ar',48000,f'{D}/audio.wav')
    for _ in range(4):
        u_=-14-lufs_(f'{D}/audio.wav')
        if u_<.25: break
        run('ffmpeg','-v','error','-y','-i',f'{D}/audio.wav','-af',f'volume={u_:.2f}dB,alimiter=limit=0.82:level=0:attack=5:release=60','-ar',48000,f'{D}/audio2.wav'); os.replace(f'{D}/audio2.wav',f'{D}/audio.wav')
    print('громкость итога',lufs_(f'{D}/audio.wav')); print('тело',round(t,2),'всего',round(TT,2)); return P,t,t,TT
def tochnye(out,a,b,t,p):  # время слов от большой распознавалки: slova.json рядом с cfg — [[слово,начало,конец],…] в секундах сырой записи (19.12.2026)
    f=f'{D}/slova.json'
    if not os.path.exists(f): return
    n=lambda q: re.sub(r'[^а-яa-z0-9]','',q.lower().replace('ё','е')); R=[q for q in json.load(open(f)) if a-.25<(q[1]+q[2])/2<b+.25 and n(q[0]) and not any(u<(q[1]+q[2])/2<v for u,v in vy(p))]
    X=[n(q[0]) for q in out]; Y=[n(q[0]) for q in R]; T={}
    for i,j,k in difflib.SequenceMatcher(None,X,Y,autojunk=False).get_matching_blocks():
        for z in range(k): T[i+z]=(t+kuda(p,max(a,R[j+z][1]))/SP,t+kuda(p,min(b,R[j+z][2]))/SP)
    if len(T)<len(out)*.5: return
    E=t+kuda(p,b)/SP; K=sorted(T)
    for i in range(len(out)):
        if i in T: out[i][1],out[i][2]=T[i]; continue
        p0=max([k for k in K if k<i],default=None); p1=min([k for k in K if k>i],default=None); u=T[p0][1] if p0 is not None else t; v=T[p1][0] if p1 is not None else E; i0=(p0 if p0 is not None else -1); i1=p1 if p1 is not None else len(out); st=(v-u)/(i1-i0-1); out[i][1]=u+st*(i-i0-1); out[i][2]=out[i][1]+st
def chisla(L):   # «10 000» — одно слово субтитра, строка внутри числа не рвётся (22.12.2026)
    o=[]
    for w in L:
        if o and re.fullmatch(r'\d{3}[.,?!]?',w['w']) and re.fullmatch(r'\d{1,3}( \d{3})*',o[-1]['w']): o[-1]['w']+=' '+w['w']; o[-1]['e']=w['e']
        else: o.append(w)
    return o
def pt(P,ref):  # ref=(кусок, слово с которого) -> время
    k,w=ref; w,_,z=w.partition('#'); z=int(z or 1)   # 'защиту#2' — второе такое слово в куске (23.12.2026: куски теперь длинные, слова повторяются)
    for q in P[k]['words']:
        if (q[0].lower().strip('.,?!')==w[1:].lower()) if w[0]=='=' else q[0].lower().strip('.,').startswith(w.lower()):
            z-=1
            if z==0: return q[1]
    raise Exception(f'нет слова {ref}')
# ---------- графика
def rgba(im): a=np.array(im.convert('RGBA')); return a[:,:,[2,1,0]].astype(np.float32),a[:,:,3:4].astype(np.float32)/255
def blit(fr,L,x,y,al=1.0):
    b,a=L; h,w=a.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or al<=0: return
    s=a[y0-y:y1-y,x0-x:x1-x]*al; r=fr[y0:y1,x0:x1].astype(np.float32); fr[y0:y1,x0:x1]=(r*(1-s)+b[y0-y:y1-y,x0-x:x1-x]*s).astype(np.uint8)
def shadowed(im,pad=34,al=125):
    o=Image.new('RGBA',(im.width+2*pad,im.height+2*pad),(0,0,0,0)); m=im.split()[3].point(lambda v:v*al//255); s=Image.new('RGBA',o.size,(0,0,0,0)); s.paste((0,0,0,255),(pad+4,pad+10),m); s=s.filter(ImageFilter.GaussianBlur(13)); s.alpha_composite(im,(pad,pad)); return s
S2=2
def card(w,h):
    im=Image.new('RGBA',(w*S2,h*S2),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w*S2-1,h*S2-1),28*S2,fill=(252,250,246,255),outline=NAVY+(255,),width=5*S2); return im,d
def T(d,x,y,t,sz,col,p=M9,an='mm',mx=None):
    f=F(sz*S2,p)
    while mx and d.textlength(t,font=f)>mx*S2: f=F(f.size-2,p)
    d.text((x*S2,y*S2),t,font=f,fill=col+(255,),anchor=an)
def fin(im): return shadowed(im.resize((im.width//S2,im.height//S2),Image.LANCZOS))
def c_num(a,b,col=NAVY):
    im,d=card(760,262); T(d,380,105,a,118,col,mx=700); T(d,380,208,b,46,(60,60,72),M8,mx=700); return fin(im)
def c_photo(p,bw=700):
    i=Image.open(p).convert('RGB'); mh=C['room']-70; r=min(bw/i.width,mh/i.height); i=i.resize((int(i.width*r),int(i.height*r)),Image.LANCZOS); b=11
    k=Image.new('RGBA',(i.width+2*b,i.height+2*b),(255,255,255,255)); k.paste(i,(b,b)); m=Image.new('L',k.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,k.width-1,k.height-1),16,fill=255); k.putalpha(m)
    return shadowed(k).rotate(C.get('ang',2),resample=Image.BICUBIC,expand=True)
def c_skr(spec):   # СКРИН САЙТА, СТАТЬИ, ВЕДОМСТВА НАД ГОЛОВОЙ (23.12.2026), как в montazh97: 'файл|x0,y0,x1,y1 золотой рамки|подпись|x0,y0,x1,y1 вырезки', доли картинки; лицо не закрывает
    q=(spec.split('|')+['','',''])[:4]; f=q[0] if os.path.exists(q[0]) else f'/home/claude/bank/skr/{q[0]}.png'; im=Image.open(f).convert('RGBA'); w,h=im.size
    if q[1]: a=[float(v) for v in q[1].split(',')]; ImageDraw.Draw(im).rounded_rectangle((a[0]*w,a[1]*h,a[2]*w,a[3]*h),max(6,w//120),outline=(235,170,40,255),width=max(4,w//200))
    if q[3]: a=[float(v) for v in q[3].split(',')]; im=im.crop((int(a[0]*w),int(a[1]*h),int(a[2]*w),int(a[3]*h))); w,h=im.size
    z=min(960/w,(C['room']-56)/h); im=im.resize((max(2,int(w*z)),max(2,int(h*z))),Image.LANCZOS); w,h=im.size
    if q[2]: ff=F(26,M8); d=ImageDraw.Draw(im); tw=d.textlength(q[2],font=ff); d.rounded_rectangle((w-tw-42,h-50,w-12,h-12),16,fill=(12,12,12,255)); d.text((w-tw/2-27,h-32),q[2],font=ff,fill=(244,196,72,255),anchor='mm')
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),44,fill=255); im.putalpha(m.resize((w,h),Image.LANCZOS)); ImageDraw.Draw(im).rounded_rectangle((0,0,w-1,h-1),22,outline=(214,170,84,255),width=5); print('скрин над головой',q[0],w,h); return shadowed(im,24)
def c_srok(step):
    im,d=card(920,312); y=96; xs=(160,460,760)
    d.line((xs[0]*S2,y*S2,xs[1]*S2,y*S2),fill=(170,170,178,255),width=11*S2)
    d.line((xs[1]*S2,y*S2,xs[2]*S2,y*S2),fill=(222,220,216,255),width=11*S2)
    if step>1: d.line((xs[1]*S2,y*S2,xs[2]*S2,y*S2),fill=GRN+(255,),width=15*S2); T(d,610,y-48,'213 дней',48,GRN)
    for k,(x,a,b,c,c2) in enumerate(((xs[0],'Въезд','не считают',(150,150,158),GRY),(xs[1],'Решение','старт срока',GRN,GRN),(xs[2],'Потом','риск штрафа',RED,RED))):
        if step<3 and k>0: d.ellipse([(x-20)*S2,(y-20)*S2,(x+20)*S2,(y+20)*S2],fill=(222,220,216,255)); continue
        d.ellipse([(x-27)*S2,(y-27)*S2,(x+27)*S2,(y+27)*S2],fill=c+(255,)); T(d,x,184,a,57,NAVY); T(d,x,254,b,46,c2,M8,mx=266)
    return fin(im)
def c_bars(p):
    im,d=card(820,336); T(d,410,46,'Дней под волной жары',46,(60,60,72),M8); base=274
    for x,yr,v,c in ((170,'2022',41,(140,140,150)),(410,'2025',36,(140,140,150)),(650,'2026',61,RED)):
        hh=int(v/61*182*p)+2; hh=max(hh,14); d.rounded_rectangle([(x-78)*S2,(base-hh)*S2,(x+78)*S2,base*S2],8*S2,fill=c+(255,)); T(d,x,base+31,yr,40,NAVY,M8)
        T(d,x,base-hh+34 if hh>60 else base-hh-22,str(v),52,(255,255,255) if hh>60 else c)
    return fin(im)
def c_mes(n):
    im,d=card(880,262); M=('Май','Июнь','Июль','Авг','Сен'); T(d,440,52,'Жара: 4 месяца' if n>=5 else 'Жара',50,NAVY)
    for k,m in enumerate(M):
        x=48+k*158; on=k<n; a0,a1=(0.5,1) if k==0 else (0,0.5) if k==4 else (0,1)
        d.rounded_rectangle([x*S2,98*S2,(x+150)*S2,168*S2],10*S2,fill=(226,224,220,255))
        if on: d.rounded_rectangle([(x+150*a0)*S2,98*S2,(x+150*a1)*S2,168*S2],10*S2,fill=RED+(255,) if 0<k<4 else (236,128,44,255))
        T(d,x+75,212,m,40,NAVY,M8)
    return fin(im)
def title(a,b):
    im=Image.new('RGBA',(W,330),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=F(94); 
    while d.textlength(a,font=f)>880: f=F(f.size-2)
    g=F(62,M8)
    while d.textlength(b,font=g)>900: g=F(g.size-2,M8)
    for t,ff,y,c in ((a,f,120,YEL),(b,g,230,(255,255,255))): d.text((500,y),t,font=ff,fill=c+(255,),anchor='mm',stroke_width=5,stroke_fill=(10,12,20,255))
    return shadowed(im,0)
def subs(P):
    out=[]
    for p in P:
        cur=[]
        def fl():
            nonlocal cur
            if cur: out.append([cur[0][1],cur[-1][2],cur]); cur=[]
        for w in p['words']:
            if cur and w[0].lower().strip('.,?!') in C.get('brk',()): fl()
            if cur and len(' '.join(x[0] for x in cur+[w]))>30:
                tail=[]
                while len(cur)>1 and cur[-1][0].lower() in ('до','от','в','на','с','и','за','не','во','под','это','чем','есть'): tail.insert(0,cur.pop())
                fl(); cur=tail
            cur.append(w)
            if re.search(r'[.,?!]$',w[0]) and len(' '.join(x[0] for x in cur))>9: fl()
        if 0 and out and len(cur[0][0])<5: out[-1][2]+=cur; out[-1][1]=cur[0][2]; cur=[]
        fl()
    for i in range(len(out)): out[i][1]=out[i+1][0] if i+1<len(out) and out[i+1][0]-out[i][1]<0.7 else out[i][1]+0.2
    return out
def sub_layer(ws):
    key=lambda w: w.lower().strip('.,?!') in C['key'] or re.search(r'\d',w)
    f=F(64); d=ImageDraw.Draw(Image.new('RGBA',(4,4))); lines=[[]]
    tot=' '.join(w[0] for w in ws); 
    if d.textlength(tot,font=f)<=940: lines=[ws]
    else:
        best=None
        for i in range(1,len(ws)):
            m=max(d.textlength(' '.join(w[0] for w in q),font=f) for q in (ws[:i],ws[i:]))
            if best is None or m<best[0]: best=(m,i)
        lines=[ws[:best[1]],ws[best[1]:]]
        while max(d.textlength(' '.join(w[0] for w in q),font=f) for q in lines)>960: f=F(f.size-2)
    lh=78; im=Image.new('RGBA',(W,lh*len(lines)+24),(0,0,0,0)); d=ImageDraw.Draw(im)
    for k,q in enumerate(lines):
        x=(W-d.textlength(' '.join(w[0] for w in q),font=f))/2
        for w in q:
            d.text((x,12+lh*k+lh/2),w[0],font=f,fill=(YEL if key(w[0]) else (255,255,255))+(255,),anchor='lm',stroke_width=6,stroke_fill=(14,14,20,255)); x+=d.textlength(w[0]+' ',font=f)
    return im
# ---------- кадр
det=cv2.FaceDetectorYN.create('/home/claude/tools/yunet.onnx','',(960,540),0.6)
cap=cv2.VideoCapture(C['cam'])
def camframe(t):
    cur=cap.get(cv2.CAP_PROP_POS_FRAMES); n=int(round(t*30))
    if n<cur or n>cur+60: cap.set(cv2.CAP_PROP_POS_FRAMES,n); cur=n
    while cur<n: cap.grab(); cur+=1
    ok,f=cap.read(); return f if ok else None
def faces():
    B=[]
    for p in C['parts']:
        for q in (0.2,0.5,0.8):
            f=camframe(p['a']+(p['b']-p['a'])*q+C['sync']); _,r=det.detect(cv2.resize(f,(960,540)))
            if r is not None: B.append(max(r,key=lambda z:z[2]*z[3])[:4]*2)
    return np.array(B)
lut=None
def warm(f):
    global lut
    if lut is None:
        x=np.arange(256)/255.; g=np.clip(x**C.get('gamma',0.9),0,1); g=g+0.06*np.sin(2*np.pi*(g-0.5))*0.5
        lut=np.stack([np.clip(g*k*255,0,255) for k in C.get('wb',(0.955,1.0,1.03))],1).astype(np.uint8)[:,None,:].transpose(1,0,2)
    return cv2.LUT(f,lut)
seg=None
def mask(f):
    global seg
    if seg is None:
        from ai_edge_litert.interpreter import Interpreter
        seg=Interpreter('/tmp/mp/mediapipe/modules/selfie_segmentation/selfie_segmentation.tflite',num_threads=2); seg.allocate_tensors()
    i,o=seg.get_input_details()[0],seg.get_output_details()[0]; h,w=i['shape'][1:3]
    seg.set_tensor(i['index'],(cv2.cvtColor(cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA),4).astype(np.float32)/255)[None]); seg.invoke(); m=seg.get_tensor(o['index'])[0,:,:,0]; return m
pm=None
OK_=None
def okno(f,z):
    global OK_
    x,y,w,h=C['okno']; c=f[y:y+h,x:x+w]
    if z>1: dw,dh=int(w*(1-1/z)/2),int(h*(1-1/z)); c=c[dh//2:h-dh+dh//2,dw:w-dw]
    Y0=C.get('okno_y',640); WW=1010; HH=int(round(WW*h/w))
    if OK_ is None:
        m=Image.new('L',(WW,HH),0); ImageDraw.Draw(m).rounded_rectangle((0,0,WW-1,HH-1),34,fill=255); OK_=(np.array(m).astype(np.float32)/255)[:,:,None]
        r=Image.new('L',(W,H),0); ImageDraw.Draw(r).rounded_rectangle(((W-WW)//2-7,Y0-7,(W+WW)//2+6,Y0+HH+6),40,fill=255); okno.ram=np.array(r)
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(c,(108,75)),(0,0),5)[:,20:88],(W,H),interpolation=cv2.INTER_CUBIC); b=cv2.convertScaleAbs(b,alpha=0.62,beta=14)
    b[okno.ram>127]=(252,250,246); v=cv2.resize(c,(WW,HH),interpolation=cv2.INTER_LANCZOS4); v=warm(cv2.addWeighted(v,1.5,cv2.GaussianBlur(v,(0,0),2.4),-0.5,0))
    X0=(W-WW)//2; q=b[Y0:Y0+HH,X0:X0+WW]; b[Y0:Y0+HH,X0:X0+WW]=(v*OK_+q*(1-OK_)).astype(np.uint8); return b
VOLNY=[(5,1.09),(3,1.0),(8,1.12),(4,1.0),(6,1.08),(3,1.0),(7,1.11),(4,1.0)]
def kadr(t):
    t=t%sum(d for d,_ in VOLNY); z0=1.0
    for d,z1 in VOLNY:
        if t<=d: return float(z0+(z1-z0)*(0.5-0.5*math.cos(math.pi*t/d)))
        t-=d; z0=z1
    return 1.0
def body(t,P):
    global pm
    k=max([i for i,p in enumerate(P) if p['t0']<=t+1e-6] or [0]); p=P[k]; st=min(p['b'],otkuda(p,(t-p['t0'])*SP))
    f=camframe(st+C['sync'])
    if C.get('lico'): return f
    if C.get('okno'): return okno(f,p.get('z',1.0))
    x0=C['cx']-304; f=f[:,x0:x0+608]
    if C.get('blur'):
        m=mask(f); pm=m if pm is None or body.k!=k else 0.5*pm+0.5*m; body.k=k
        g=cv2.cvtColor(f,6).astype(np.float32)/255; a=cv2.resize(pm,(608,1080),interpolation=cv2.INTER_LINEAR); r=(14,14); mg,ma=cv2.blur(g,r),cv2.blur(a,r); A=(cv2.blur(g*a,r)-mg*ma)/(cv2.blur(g*g,r)-mg*mg+2e-3); a=cv2.blur(A,r)*g+cv2.blur(ma-A*mg,r); a=np.clip((a-0.25)/0.5,0,1)[:,:,None]
        q=cv2.resize(f,(152,270),interpolation=cv2.INTER_AREA); aq=cv2.resize(a,(152,270))[:,:,None]; w=1-aq+0.02; num=cv2.GaussianBlur(q*w,(0,0),C['blur']); den=cv2.GaussianBlur(w.astype(np.float32),(0,0),C['blur'])
        bg=cv2.resize((num/den[:,:,None] if den.ndim==2 else num/den).astype(np.float32),(608,1080)); f=(f*a+bg*(1-a)).clip(0,255).astype(np.uint8)
    # КАДРИРОВАНИЕ (Евгений 22.12.2026 20:08, обязательно): лёгкое плавное увеличение и уменьшение, без движения вбок и без рывков, опора — макушка. Как в montazh97/p3/compose4.py; скачки крупности 1,07 на стыках убраны
    z=kadr(t) if C.get('kadr',1) else 1.0; sx,sy,SH=1080/608,1920/1080,C.get('shift',0); ax=(C['fx']-x0)*sx; ay=max(0,C['top'])
    f=cv2.warpAffine(f,np.float32([[sx*z,0,ax*(1-z)],[0,sy*z,SH*z+ay*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    f=cv2.addWeighted(f,1.35,cv2.GaussianBlur(f,(0,0),2.2),-0.35,0); return warm(f)
body.k=-1
def main():
    P,TB,TE,TT=seg_audio()
    if C.get('lico'): import vid_lico; return vid_lico.main(sys.modules['__main__'],P,TB,TT)   # лицо во весь экран из горизонтальной камеры лонга, 25.12.2026
    B=faces() if not C.get('okno') else np.array([[500,200,200,280]]*3,float); x,y,w,h=np.median(B,0); C['fx']=int(x+w/2); C.setdefault('cx',C['fx']); C['top_src']=int(np.min(B[:,1]-0.28*B[:,3])); C['top']=int(C['top_src']*1920/1080)+C.get('shift',0)
    chin=int(np.max(B[:,1]+B[:,3])*1920/1080)+C.get('shift',0); C['room']=C['top']-40
    if C.get('okno'): C['top']=C.get('okno_y',640)-10; C['room']=C['top']-30
    print('лицо',x,y,w,h,'верх головы',C['top'],'подбородок',chin)
    SY=C.get('sub_y',chin+95); SUB=subs_mix.timed(chisla([{'w':w[0],'s':w[1],'e':w[2]} for p in P for w in p['words']]),None); KEY={subs_mix.norm(k) for k in C['key']}; SC={}
    EV=[]
    for e in C['cards']: EV.append((pt(P,e[0]),pt(P,e[1]) if isinstance(e[1],tuple) else pt(P,e[0])+e[1],e[2],e[3:] ))
    cache={}
    def lay(kind,args,t,a,b):
        if kind=='num': k=(kind,)+args; mk=lambda:c_num(*args)
        elif kind=='photo': k=(kind,args[0]); mk=lambda:c_photo(args[0])
        elif kind=='srok': s=sum(t>=pt(P,r) for r in args); s=[0,1,3][min(2,s)] if len(args)==2 else 3; k=(kind,s); mk=lambda:c_srok(s)
        elif kind=='bars': p=max(0,min(1,(t-a)/0.9)); p=round((1-(1-p)**3)*20)/20; k=(kind,p); mk=lambda:c_bars(p)
        elif kind=='mes': n=max(1,min(5,1+int((t-a)/0.42))); k=(kind,n); mk=lambda:c_mes(n)
        elif kind=='kart':  # ('kart', spec, (кусок,слово) второго шага, третьего…)
            n=1+sum(t>=pt(P,r)-0.05 for r in args[1:]) if len(args)>1 else 99; k=(kind,args[0],n); mk=lambda:kartochki.make(args[0],n)
            if kartochki.beg_spec(args[0]): pr=min(1.0,max(0.0,round((t-a+0.05)/kartochki.BEG_T*60)/60)); k=(kind,args[0],pr); mk=lambda:kartochki.make(args[0],99,pr)   # бегущая цифра, рисует Claude (22.12.2026)
        elif kind=='skr': k=(kind,args[0]); mk=lambda:c_skr(args[0])
        elif kind=='png': k=(kind,args[0]); mk=lambda:kartochki.make('png:'+args[0])   # карточка Мус
        elif kind=='vopros':  # ('vopros', spec вопроса, spec ответа, (кусок,слово) ответа): «??? €» открывается суммой
            o=t>=pt(P,args[2])-0.05; k=(kind,args[int(o)]); mk=lambda:kartochki.make(args[int(o)])
            if kartochki.beg_spec(args[int(o)]): pr=min(1.0,max(0.0,round((t-(pt(P,args[2])-0.05 if o else a-0.05))/kartochki.BEG_T*60)/60)); k=(kind,args[int(o)],pr); mk=lambda:kartochki.make(args[int(o)],99,pr)
        if k not in cache: cache[k]=rgba(mk())
        return cache[k]
    logo=Image.open('/home/claude/p3/kg_big.png').convert('RGBA'); LS=rgba(logo.resize((84,84),Image.LANCZOS)); TL=rgba(title(*C['title'])); tt=pt(P,C['title_end']); tt=min([tt]+[e[0]-0.32 for e in EV if e[0]>0.8])   # заголовок уходит до первой карточки
    pl=Image.open(f"/home/claude/p4/plashki/plashka_new_{C['plate'][1]}.png").convert('RGBA'); pl=pl.crop(Image.fromarray((np.array(pl)[:,:,3]>30).astype(np.uint8)*255).getbbox()); pw=min(980,int(pl.width*(C['top']-62)/pl.height)); PL=rgba(pl.resize((pw,int(pl.height*pw/pl.width)),Image.LANCZOS)); t_pl=C['plate_t']; t_pe=min(TB-0.05,t_pl+C['plate'][2])
    gr=(np.clip(1-np.arange(H)/470,0,1)*0.72)[:,None,None].astype(np.float32)
    i=cv2.imread(C['end_bg']); s=max(W/i.shape[1],H/i.shape[0])*1.02; i=cv2.resize(i,None,fx=s,fy=s); i=i[(i.shape[0]-H)//2:][:H,(i.shape[1]-W)//2:][:,:W]; EB=(cv2.GaussianBlur(i,(0,0),8)*0.5).astype(np.uint8)
    E=Image.new('RGBA',(W,H),(0,0,0,0)); E.alpha_composite(logo.resize((240,240),Image.LANCZOS),(420,400)); d=ImageDraw.Draw(E); f=F(52,M8)
    while d.textlength(C['end_txt'][0],font=f)>980: f=F(f.size-2,M8)
    d.text((540,730),C['end_txt'][0],font=f,fill=(255,255,255,255),anchor='mm',stroke_width=4,stroke_fill=(10,10,12,255)); EK=C.get('end_pl') or plashki_vybor.po_tekstu(' '.join(C['end_txt']),C['plate'][1]); print('концовка плашка',EK); q=Image.open(plashki_vybor.png(EK)).convert('RGBA'); q=q.resize((980,int(q.height*980/q.width)),Image.LANCZOS); E.alpha_composite(q,(50,830))
    ves=f'/home/claude/p4/plashki_ves/{EK}.jpg'   # концовка только голосом: та же плашка Muse крупно на весь экран (Евгений 22.12.2026 23:49)
    if os.path.exists(ves):
        b_=Image.open(ves).convert('RGB'); q_=b_.crop((40,40,1040,740)).resize((2743,1920),Image.LANCZOS).crop((830,0,1910,1920)); EB=(cv2.GaussianBlur(cv2.cvtColor(np.array(q_),cv2.COLOR_RGB2BGR),(0,0),24)*0.5).astype(np.uint8)
        E=Image.new('RGBA',(W,H),(0,0,0,0)); h_=int(1600*1010/1080); m_=Image.new('L',(2020,h_*2),0); ImageDraw.Draw(m_).rounded_rectangle((0,0,2019,h_*2-1),104,fill=255); E.paste(b_.resize((1010,h_),Image.LANCZOS),(35,110),m_.resize((1010,h_),Image.LANCZOS)); print('концовка: крупная плашка',EK)
    blit(EB,rgba(E),0,0)
    for e in EV: print('карточка',round(e[0],2),round(e[1],2),e[2])
    print('заголовок до',round(tt,2),'субтитров',len(SUB),'плашка',round(t_pl,2),round(t_pe,2)); json.dump({'P':[(p['t0'],p['t1'],p['t']) for p in P],'TE':TE,'TT':TT,'EV':[(a,b,c) for a,b,c,_ in EV],'pl':(t_pl,t_pe)},open(f'{D}/times.json','w'),ensure_ascii=False)
    ez=lambda v:max(0,min(1,v)); 
    def frame(t):
        if t>=TE+0.25: return EB.copy()
        fr=body(min(t,TB-0.001),P); busy=False
        if t<tt+0.25: al=ez((tt+0.25-t)/0.25); fr=(fr*(1-gr*al)).astype(np.uint8); blit(fr,TL,0,30,al)
        for a,b,kd,ar in EV:
            if a-0.05<=t<b:
                busy=busy or kd=='skr'   # широкий скрин: значок KG в углу прячем, чтобы не налезал
                al=ez(min((t-a+0.05)/0.22,(b-t)/0.2)); L=lay(kd,ar,t,a,b); q=min(1,(t-a+0.05)/0.26); sc=0.86+0.14*(1-(1-q)**3)+0.035*math.sin(math.pi*q)
                if kd=='vopros':
                    v=(t-pt(P,ar[2])+0.05)/0.24
                    if 0<=v<1: sc=1+0.10*math.sin(math.pi*v)
                if abs(sc-1)>0.004: L=tuple(cv2.resize(z_,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR).reshape(int(round(z_.shape[0]*sc)),int(round(z_.shape[1]*sc)),-1) for z_ in L)
                lw,lh=L[1].shape[1],L[1].shape[0]; cy=40+(C['room']-40)//2; dx=int(900*(1-min(1,(t-a+0.05)/0.45))**4) if ar and isinstance(ar[0],str) and kartochki.beg_spec(ar[0]) else 0; blit(fr,L,dx+(W-lw)//2-(0 if lw<800 else 44 if lw<960 else 50),int(cy-lh/2+24*(1-al)),al)
        if t_pl-0.05<=t<t_pe: al=ez(min((t-t_pl+0.05)/0.25,(t_pe-t)/0.2)); busy=True; blit(fr,PL,(W-PL[1].shape[1])//2,int(48-(PL[1].shape[0]+60)*(1-ez((t-t_pl+0.05)/0.32))**3),min(1,al*3))
        if not busy: blit(fr,LS,W-84-28,50)
        for i,(s0,e0,ph) in enumerate(SUB):   # «микс»: слова по одному, шрифты чередуются
            if s0-0.03<=t<e0:
                cur=max([k for k,w in enumerate(ph) if w['s']-0.03<=t] or [0]); k2=(i,cur)
                if k2 not in SC: SC[k2]=rgba(subs_mix.sub_mix(ph,i,cur,KEY))
                L=SC[k2]; hh=L[1].shape[0]; blit(fr,L,(W-L[1].shape[1])//2,int(max(min(SY-90,1860-hh),0))); break
        if t>=TE: fr=cv2.addWeighted(fr,1-(t-TE)/0.25,EB,(t-TE)/0.25,0)
        return fr
    if len(sys.argv)>2 and sys.argv[2]=='still':
        ts=[float(v) for v in sys.argv[3:]] or list(np.arange(0.5,TT,1.5)); ims=[cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA) if len(ts)>3 else frame(t) for t in ts]; n=min(8,len(ims)); 
        while len(ims)%n: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(f'{D}/still.jpg',np.vstack([np.hstack(ims[k:k+n]) for k in range(0,len(ims),n)])); return
    cov=cv2.resize(cv2.imread(C['cover']),(W,H),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{D}/oblozhka.jpg',cov,[1,93]); BR=int(min(2900,22.5*8192/TT-170))
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{D}/audio.wav','-map','0:v','-map','1:a','-vf','deband=1thr=0.03:2thr=0.03:3thr=0.03:range=24:blur=1,noise=alls=3:allf=t,format=yuv420p','-c:v','libx264','-preset','fast','-crf','18','-maxrate','10000k','-bufsize','20000k','-x264-params','aq-mode=3','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-map_metadata','-1','-movflags','+faststart','-t',f'{TT:.3f}',f'{D}/final.mp4'],stdin=subprocess.PIPE)
    for n in range(int(round(TT*FPS))): e.stdin.write((cov if n<4 else frame(n/FPS)).tobytes())
    e.stdin.close(); e.wait(); print('кадрирование: волн',int(TB/4.9)+1) if not C.get('okno') else print('кадрирование: НЕТ (лицо в окошке)'); print('готово',os.path.getsize(f'{D}/final.mp4'))
main()
