# ВИД «ЛИЦО ВО ВЕСЬ ЭКРАН» для шортсов из лонга (совещание 25.12.2026, образцы s01 и s08). Зовёт narezka.py, когда в cfg.py есть lico=(x лица,).
# Камера лонга горизонтальная 1388×778: вырезаем лицо, стену сверху дотягиваем чётко, по наклону угла (26.12.2026, фон чистый, без размытия). Плашки 1000×400 над головой, между ними только лицо крупнее.
# cards: ('kart','beg:178 €|на Booking|foto=fasad'), ('ceny',[(слово,подпись,цена,цвет)…],(слово,'ДЕШЕВЛЕ НА 15 €')) — карточка цен, он чуть меньше.
# end_plashki=[((кусок,слово),'zashita_vnzh'),…] — концовка: лицо и рекламная плашка с адресом до последнего кадра.
import cv2,numpy as np,math,re,sys,os,json,subprocess
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../plashki_cifry')); import cifry
import subs_mix
W,H=1080,1920; PW,PH,PY=1000,400,205
# КАДРИРОВАНИЕ УМЕНЬШЕНО НА ТРЕТЬ (Евгений 26.12.2026 23:10: «сильно бегает кадрирование»): от заглавной плашки к крупному лицу 17% (было 27), от плашки 12% (было 19), дыхание ±1,5% (было 2,2), переходы 0,8 и 1,2 с (были 0,55 и 0,9). Больше не увеличивать
SHIR={'lico':488,'plashka':549,'ceny':700,'zagl':572}   # сколько точек камеры влезает в ширину: меньше — крупнее
ez=lambda v:max(0.,min(1.,v))
sm=lambda v:(lambda x:x*x*(3-2*x))(ez(v))
def otskok(t): p=min(1,max(0,t/.34)); q=p-1; return 1+2.4*q**3+1.4*q**2
def vyrov(f,s,n=40):   # верхние строки камеры, сдвинутые по наклону угла стены к строке 0
    r=f[:n].astype(np.float32); return np.stack([cv2.warpAffine(r[i:i+1],np.float32([[1,0,s*i],[0,1,0]]),(f.shape[1],1),borderMode=cv2.BORDER_REPLICATE)[0] for i in range(n)])
def stroka(f,s): return cv2.GaussianBlur(vyrov(f,s).mean(0,keepdims=True),(5,1),1.)
def naklon(f):   # наклон угла стены: при каком сдвиге строк край самый резкий
    g=cv2.GaussianBlur(f[:40],(5,1),1.); b=max(np.linspace(-.3,.3,61),key=lambda s:(lambda d:float((d**4).sum()))(np.diff(vyrov(g,s).mean((0,2))))); return float(b)
def main(N,P,TB,TT):
    C,D=N.C,N.D; pt,rgba,blit,shadowed=N.pt,N.rgba,N.blit,N.shadowed; fx=C['lico'][0] if isinstance(C['lico'][0],(int,float)) else None; FX=[fx]*len(P) if fx else [q[0] for q in C['lico']]
    SUB=subs_mix.timed(N.chisla([{'w':w[0],'s':w[1],'e':w[2]} for p in P for w in p['words']]),None); KEY={subs_mix.norm(k) for k in C['key']}; SC={}
    T=lambda r,a=0:pt(P,r) if isinstance(r,tuple) else a+r
    EV=[]
    for e in C['cards']: a=T(e[0])-.05; EV.append((a,T(e[1],a),e[2],e[3:]))
    pa=C['plate_t']-.05; EV.append((pa,min(TB-.05,pa+C['plate'][2]),'rek',(C['plate'][1],)))
    ep=[(T(r)-.05,n) for r,n in C.get('end_plashki',())]; GOL=not C.get('end_cam'); TE=TB+.22 if GOL else TT   # GOL: концовка записана только голосом (26.12.2026) — после его последнего слова большая плашка на весь экран
    for i,(a,n) in enumerate(ep): EV.append((a,ep[i+1][0] if i+1<len(ep) else TT+1,'rek',(n,)))
    EV.sort(key=lambda e:e[0])
    for i in range(len(EV)-1):   # соседние карточки: прошлую убираем чуть раньше, но не короче 1,3 с
        a,b=EV[i],EV[i+1]
        if a[1]>b[0]-.12: EV[i]=(a[0],min(a[1],b[0]),*a[2:]); assert EV[i][1]-a[0]>1.3,('карточки налезли',a,b)
    EB=None
    if GOL:
        EK=C['end_pl']; b_=Image.open(f'/home/claude/p4/plashki_ves/{EK}.jpg').convert('RGB'); q_=b_.crop((40,40,1040,740)).resize((2743,1920),Image.LANCZOS).crop((830,0,1910,1920)); EB=(cv2.GaussianBlur(cv2.cvtColor(np.array(q_),cv2.COLOR_RGB2BGR),(0,0),24)*.5).astype(np.uint8)
        h_=int(1600*1010/1080); E_=Image.new('RGBA',(W,H),(0,0,0,0)); m_=Image.new('L',(2020,h_*2),0); ImageDraw.Draw(m_).rounded_rectangle((0,0,2019,h_*2-1),104,fill=255); E_.paste(b_.resize((1010,h_),Image.LANCZOS),(35,110),m_.resize((1010,h_),Image.LANCZOS)); blit(EB,rgba(E_),0,0); print('концовка: крупная плашка',EK); print('концовка плашка',EK)
    else: print('концовка: лицо и плашка',ep[-1][1]); print('концовка плашка',ep[-1][1])
    tt=min(T(C['title_end']),EV[0][0]-.3)
    if C.get('okno'):   # ЛИЦО В РАМКЕ: плашки ВСТЫК от первой до последней секунды, пустого места над рамкой нет (Евгений 27.12.2026 01:42)
        tt=EV[0][0]; EV=[(e[0],EV[i+1][0] if i+1<len(EV) else TB+.3,*e[2:]) for i,e in enumerate(EV)]; dl=max([tt]+[e[1]-e[0] for e in EV]); print('плашки встык:',len(EV),'самая долгая %.1f с'%dl)
        if dl>5.5: print('ВНИМАНИЕ: плашка висит дольше 5,5 с, добавить ещё одну по смыслу')
    SH=cv2.cvtColor(np.array(shadowed(Image.new('RGBA',(PW,PH),(0,0,0,255)),44,190)),cv2.COLOR_RGBA2BGRA)
    def plashka(im,x,y,al,fr,dx=0,sc=1.):   # im BGRA
        h,w=im.shape[:2]; m=cv2.copyMakeBorder(im[:,:,3],50,50,50,50,cv2.BORDER_CONSTANT); s=cv2.GaussianBlur(m,(0,0),18)
        for img,a,oy in((np.zeros(m.shape+(3,),np.uint8),(s*.62).astype(np.uint8),16),(cv2.copyMakeBorder(im[:,:,:3],50,50,50,50,cv2.BORDER_CONSTANT),m,0)):
            if sc!=1: img=cv2.resize(img,None,fx=sc,fy=sc); a=cv2.resize(a,None,fx=sc,fy=sc)
            blit(fr,(img.astype(np.float32),a[:,:,None].astype(np.float32)/255),int(x+w/2-img.shape[1]/2+dx),int(y+h/2-img.shape[0]/2+oy),al)
    RK={}
    def rek(n):
        if n not in RK: i=Image.open(f'/home/claude/p4/plashki/plashka_new_{n}.png').convert('RGBA'); i=i.crop(Image.fromarray((np.array(i)[:,:,3]>30).astype(np.uint8)*255).getbbox()); RK[n]=cv2.cvtColor(np.array(i.resize((1010,round(i.height*1010/i.width)),Image.LANCZOS)),cv2.COLOR_RGBA2BGRA)
        return RK[n]
    F9,F8=cifry.F9,cifry.F8; ft=lambda s,p=F9:ImageFont.truetype(p,s); CN={}
    CV={'booking':((18,60,160),(14,86,205)),'moy':((255,138,20),(240,20,140))}
    def ceny(shapka,ryad,itog,t,a):   # две цены: строки встают по словам, цифры бегут, итог в конце
        k='fon'
        if k not in CN:
            im,_=cifry.foto('nomer'); im=im[:int(im.shape[0]*.62)]; s=max(1000/im.shape[1],720/im.shape[0]); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)[:720,:1000]; im=cv2.convertScaleAbs(im,alpha=.5); p=Image.fromarray(im[:,:,::-1]); d=ImageDraw.Draw(p); d.text((500,62),shapka,font=ft(50),fill='white',anchor='mm',stroke_width=4,stroke_fill='black'); im=np.array(p)[:,:,::-1].copy(); m,e=cifry.ramka(1000,720,44,7); CN[k]=(cifry.kraska(im,cifry.metall(1000,720,False),e),m)
        fon,m=CN[k]; o=fon.copy()
        for j,(ref,lab,cen,cv) in enumerate(ryad):
            q=(t-T(ref)+.08); 
            if q<0: continue
            big=C.get('ceny_luchshe')==j; y,h=((118,175),(312,175)) [j]; key=(j,)
            if key not in CN:
                l=np.linspace(0,1,900)[None,:,None]; g=np.repeat((np.array(CV[cv][0])*(1-l)+np.array(CV[cv][1])*l),h,0).astype(np.uint8); p=Image.fromarray(g); d=ImageDraw.Draw(p); d.text((46,h/2),lab,font=ft(64),fill='white',anchor='lm'); mm,ee=cifry.ramka(900,h,36,6); g=np.array(p)[:,:,::-1].copy()
                if big: g=cifry.kraska(g,cifry.metall(900,h,False),ee)
                CN[key]=(g,mm)
            g,mm=CN[key]; g=g.copy(); n=int(re.sub(r'\D','',cen)); v=n if q>.55 else int(n*(1-(1-q/.55)**3)); pp=Image.fromarray(g[:,:,::-1]); ImageDraw.Draw(pp).text((856,h/2),f'{v} €',font=ft(132 if big else 112),fill='white',anchor='rm'); g=np.array(pp)[:,:,::-1]
            x=int(50+(1-otskok(q))*160); al=min(1,q/.12); tmp=np.zeros_like(o); mk=np.zeros(o.shape[:2],np.uint8); x1=min(1000,x+900); tmp[y:y+h,x:x1]=g[:,:x1-x]; mk[y:y+h,x:x1]=(mm[:,:x1-x]*al).astype(np.uint8); o=cifry.kraska(o,tmp,mk)
        q=t-T(itog[0])+.08
        if q>0:
            z=.7+.3*otskok(q); p=Image.fromarray(o[:,:,::-1]); f=ft(int(88*z)); ImageDraw.Draw(p).text((500,604),itog[1],font=f,fill=(255,210,63),anchor='mm',stroke_width=7,stroke_fill='black'); o=np.array(p)[:,:,::-1]
        return np.dstack([o,m])
    # крупность: рядом с карточкой отъезжаем, между карточками ближе
    kind=lambda e:'ceny' if e[2]=='ceny' else 'plashka'
    # ПЛАВНОСТЬ (Евгений 27.12.2026 01:40: «вжик вырос, вжик уменьшился», но при 3,6 и 2,4 с движение почти пропало, 02:01 УТВЕРДИЛ СЕРЕДИНУ для всех шортсов, НЕ МЕНЯТЬ): к лицу 2,1 с, к плашке 1,4 с (было резко 1,2 и 0,8).
    # К появлению плашки голова уже уменьшилась, на плашку не заходит. Пауза между плашками короче 3,5 с — приближаемся не до конца, а скорость та же. Скачков на склейках нет.
    ROST,SPAD=2.1,1.4; w0=SHIR['zagl' if C.get('zagolovok') else 'plashka']; KT=[(0,w0)]; konec=tt; volny=0
    for e in EV+[None]:
        a=e[0]-.05 if e else TT+SPAD; w1=SHIR[kind(e)] if e else w0; g=a-konec
        if g>=1.3:
            d=min(1,g/(ROST+SPAD)); m=min(w0,w1); pik=m-(m-SHIR['lico'])*d; KT+=[(konec,w0),(konec+ROST*d,pik),(a-SPAD*d,pik),(a,w1)]; volny+=1
        elif w1!=w0:   # плашки вплотную, а размер разный: меняем медленно, крупнее голова становится только после конца прошлой
            KT+=[(max(KT[-1][0],a-SPAD),w0),(a,w1)] if w1>w0 else [(konec,w0),(konec+SPAD,w1)]
        w0=w1; konec=e[1] if e else a
    KT.sort(key=lambda q:q[0])
    def shir(t):
        w=KT[-1][1]
        for (a,u),(b,v) in zip(KT,KT[1:]):
            if a<=t<b: w=u+(v-u)*(.5-.5*math.cos(math.pi*(t-a)/(b-a))); break
        return w/(1+.015*math.sin(2*math.pi*t/9.5))
    posl=[None]; st=[None]; logo=Image.open('/home/claude/p3/kg_big.png').convert('RGBA'); LS=rgba(logo.resize((84,84),Image.LANCZOS))
    ti=Image.new('RGBA',(W,360),(0,0,0,0)); d=ImageDraw.Draw(ti); y=110
    for s,c,z in((C['title'][0],(255,214,40,255),132),(C['title'][1],(255,255,255,255),84)):
        while d.textlength(s,font=ft(z))>960: z-=2
        d.text((540,y),s,font=ft(z),fill=c,anchor='mm',stroke_width=8,stroke_fill=(10,12,20,255)); y+=128
    ZP=None; zf=C.get('zagolovok')
    if zf:
        im=cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'../plashki_cifry/zagolovki/{zf}.webp')); im=cv2.resize(im,(1000,500),interpolation=cv2.INTER_AREA); ZP=np.dstack([im,cifry.ramka(1000,500,34)[0]]); print('заглавная плашка',zf)
    else: print('БЕЗ ЗАГЛАВНОЙ ПЛАШКИ: заказать у Muse, голые буквы не ставить')
    TL=rgba(shadowed(ti,0)); gr=(np.clip(1-np.arange(H)/760,0,1)*.5)[:,None,None].astype(np.float32)
    EKR=C.get('ekran') or []; EO=None
    if EKR:   # экран во весь кадр вместо лица, пока он показывает (26.12.2026)
        import ekran_okno; EO=ekran_okno.Ekran(D,json.load(open(D+'.json')))
        def ek_s(t): p=P[max([i for i,p in enumerate(P) if p['t0']<=t+1e-6] or [0])]; return EO.sek(min(p['b'],N.otkuda(p,(t-p['t0'])*N.SP)))
        ES=[q[2] if len(q)>2 else {} for q in EKR]; EKR=[q[:2] for q in EKR]   # третье: sdvig (сек записи), okno=(x,y,ширина), lupa=(с,по,x,y,ш,в) в секундах шортса
        ek0=ek_s
        def ek_s(t): k=next((k for k,q in enumerate(EKR) if q[0]-.2<=t<q[1]+.2),None); return ek0(t)+(ES[k].get('sdvig',0) if k is not None else 0)
        for (a,b),e in zip(EKR,ES):
            if 'okno' in e: EO.okna.append((ek_s(a),ek_s(b))+tuple(e['okno']))
            for l in ([e['lupa']] if 'lupa' in e else [])+list(e.get('lupy',[])): EO.lup.append((ek_s(l[0]),ek_s(l[1]))+tuple(l[2:]))
            for z in e.get('zakr',[]): EO.zakr.append((ek_s(a),ek_s(b))+tuple(z))
        for a,b in EKR:
            assert not any(e[0]<b-.05 and e[1]>a+.05 for e in EV),('карточка на экране',a,b,[e[:3] for e in EV if e[0]<b and e[1]>a]); EO.put_myshi(int(ek_s(a)*30)-2,int(ek_s(b)*30)+2); print('экран вместо лица',a,b)
    def frame(t):
        if EB is not None and t>=TE:
            q=ez((t-TE)/.25); return EB.copy() if q>=1 else cv2.addWeighted(frame0(TE),1-q,EB,q,0)
        e=next((q for q in EKR if q[0]<=t<q[1]),None)
        if not e: return frame0(t)
        v=EO.kadr(ek_s(t)); al=ez(min((t-e[0])/.16,(e[1]-t)/.16))
        if al<1: v=cv2.addWeighted(v,al,frame0(t),1-al,0)
        return subt(v,t)
    def subt(v,t):
        for i,(s0,e0,ph) in enumerate(SUB):
            if s0-.03<=t<e0:
                cur=max([k for k,w in enumerate(ph) if w['s']-.03<=t] or [0]); k2=(i,cur)
                if k2 not in SC: SC[k2]=rgba(subs_mix.sub_mix(ph,i,cur,KEY))
                L=SC[k2]; blit(v,L,(W-L[1].shape[1])//2,int(min(C.get('sub_y',1430),1860-L[1].shape[0]))); break
        return v
    OKF=[None]
    def okno_kadr(f):   # ЛИЦО В РАМКЕ (съёмка на две камеры, 27.12.2026): фон тёмный и чистый, без размытого лица; рамка золотая, стоит на месте, кадрирования нет
        x,y,w,h=C['okno']; WW=1010; HH=int(round(WW*h/w)); X0,Y0=(W-WW)//2,C.get('okno_y',640)
        if OKF[0] is None:
            yy,xx=np.mgrid[0:H,0:W].astype(np.float32); g=np.clip(1-np.sqrt(((xx-540)/900)**2+((yy-1050)/1150)**2),0,1)**1.3; b=np.stack([10+16*g,12+26*g,14+38*g],-1)+np.random.default_rng(1).normal(0,1.2,(H,W,1)); b=np.clip(b,0,255).astype(np.uint8)
            m=Image.new('L',(WW*2,HH*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,WW*2-1,HH*2-1),68,fill=255); m=np.array(m.resize((WW,HH),Image.LANCZOS)); r=np.zeros((H,W),np.uint8); q=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(q).rounded_rectangle(((X0-6)*2,(Y0-6)*2,(X0+WW+6)*2,(Y0+HH+6)*2),80,fill=255); r=np.array(q.resize((W,H),Image.LANCZOS)).astype(np.float32)[:,:,None]/255
            zo=np.linspace(0,1,W,dtype=np.float32)[None,:,None]; zo=np.array([70,170,225],np.float32)*(.72+.28*np.cos(zo*9.)); b=(b*(1-r)+zo*r).astype(np.uint8); OKF[0]=(b,m[:,:,None].astype(np.float32)/255)
        b,m=OKF[0]; b=b.copy(); v=cv2.resize(f[y:y+h,x:x+w],(WW,HH),interpolation=cv2.INTER_LANCZOS4); v=N.warm(cv2.addWeighted(v,1.5,cv2.GaussianBlur(v,(0,0),2.4),-.5,0)); q=b[Y0:Y0+HH,X0:X0+WW]; b[Y0:Y0+HH,X0:X0+WW]=(v*m+q*(1-m)).astype(np.uint8); return b
    def frame0(t):
        f=N.body(min(t,TB-.06),P); f=posl[0] if f is None else f; posl[0]=f; kk=max([i for i,p in enumerate(P) if p['t0']<=t+1e-6] or [0]); cw=shir(t); k=W/cw; Y=H-778*k
        if C.get('okno'): v=okno_kadr(f)
        else:
            v=cv2.warpAffine(f,np.float32([[k,0,W/2-FX[kk]*k],[0,k,Y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); v=cv2.addWeighted(v,1.45,cv2.GaussianBlur(v,(0,0),2.6),-.45,0)
            # верх кадра: стена продолжается ЧЁТКО, угол стены идёт дальше по своему наклону (Евгений 26.12.2026: угол над головой расплывался)
            y0=int(Y)+130
            if st[0] is None or st[0][0]!=kk: s=naklon(f); st[0]=(kk,stroka(f,s),s)
            _,q,s=st[0]; q=q*.9+stroka(f,s)*.1; st[0]=(kk,q,s)
            up=cv2.warpAffine(np.repeat(q,3,0),np.float32([[1/k,-s/k,-(W/2-FX[kk]*k)/k+s*Y/k],[0,0,1]]),(W,max(1,y0)),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
            up=up*np.linspace(.92,1,max(1,y0),dtype=np.float32)[:,None,None]; a=np.clip((y0-np.arange(y0))/125,0,1)[:,None,None].astype(np.float32); v[:y0]=(v[:y0]*(1-a)+up*a).clip(0,255).astype(np.uint8)
        busy=False
        if t<tt+.25:
            al=ez((tt+.25-t)/.25)
            if ZP is not None: busy=True; plashka(ZP,40,130,al,v,0,1+.012*math.sin(math.pi*min(1,t/max(.5,tt))))   # заглавная плашка Muse: фото и золотые буквы (Евгений 25.12.2026 19:07, голые буквы забраковал)
            else: v=(v*(1-gr*al)).astype(np.uint8); blit(v,TL,0,225,al)
        for a,b,kd,ar in EV:
            if a<=t<b:
                busy=True; s=t-a; nx=any(abs(e[0]-b)<.06 for e in EV); al=min(1,s/.14)*(1 if nx or b>TT else ez((b-t)/.18)); o=otskok(s); sc=.86+.14*o; dx=(1-o)*150
                if kd=='rek': im=rek(ar[0]); plashka(im,35,PY+4,al,v,0,sc)
                elif kd=='ceny': plashka(ceny(ar[0],ar[1],ar[2],t,a),40,150,al,v,0,sc)
                else:
                    z=ar[0][4:].split('|'); fo=next((q[5:] for q in z if q.startswith('foto=')),None); assert fo,'плашка без фото: '+ar[0]; im=cifry.shorts(z[0],z[1] if len(z)>1 and '=' not in z[1] else '','red' in z,fo,0.5,sec=s,W=PW,H=PH); plashka(im,40,PY,al,v,dx,sc)
        if not busy and t>tt+.3: blit(v,LS,W-84-28,150)
        for i,(s0,e0,ph) in enumerate(SUB):
            if s0-.03<=t<e0:
                cur=max([k for k,w in enumerate(ph) if w['s']-.03<=t] or [0]); k2=(i,cur)
                if k2 not in SC: SC[k2]=rgba(subs_mix.sub_mix(ph,i,cur,KEY))
                L=SC[k2]; blit(v,L,(W-L[1].shape[1])//2,int(min(C.get('sub_y',1430),1860-L[1].shape[0]))); break
        return v
    for e in EV: print('карточка',round(e[0],2),round(e[1],2),e[2],e[3][0] if isinstance(e[3][0],str) else '')
    print('заголовок до',round(tt,2),'субтитров',len(SUB)); json.dump({'P':[(p['t0'],p['t1'],p['t']) for p in P],'TT':TT,'TE':TE,'EV':[e[:3] for e in EV]},open(f'{D}/times.json','w'),ensure_ascii=False)
    if len(sys.argv)>2 and sys.argv[2]=='still':
        ts=[float(v) for v in sys.argv[3:]] or list(np.arange(.5,TT,2)); L=[]
        for t in ts:
            st[0]=None; q=frame(t); L.append(cv2.resize(q,(360,640),interpolation=cv2.INTER_AREA) if len(ts)>1 else q)
        n=min(6,len(L)); L+=[L[0]*0]*(-len(L)%n); cv2.imwrite(f'{D}/still.jpg',np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)])); return
    cov=cv2.imread(C['cover']) if C.get('cover') and os.path.exists(C['cover']) else None
    if cov is None: print('ОБЛОЖКИ ПОКА НЕТ')
    else: cov=cv2.resize(cov,(W,H),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{D}/oblozhka.jpg',cov,[1,93])
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',f'{D}/audio.wav','-map','0:v','-map','1:a','-vf','deband=1thr=0.03:2thr=0.03:3thr=0.03:range=24:blur=1,noise=alls=3:allf=t,format=yuv420p','-c:v','libx264','-preset','fast','-crf','18','-maxrate','10000k','-bufsize','20000k','-x264-params','aq-mode=3','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-map_metadata','-1','-movflags','+faststart','-t',f'{TT:.3f}',f'{D}/final.mp4'],stdin=subprocess.PIPE)
    for n in range(int(round(TT*30))): e.stdin.write((cov if cov is not None and n<4 else frame(n/30)).tobytes())
    e.stdin.close(); e.wait(); print('кадрирование: волн',volny,'самый быстрый переход %.1f%% в секунду'%max(abs(shir(q/30+.1)/shir(q/30)-1)*1000 for q in range(int(TB*30)))) if not C.get('okno') else print('кадрирование: НЕТ (лицо в окошке)'); print('готово',os.path.getsize(f'{D}/final.mp4'))
