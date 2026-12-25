# Карточки «цифра / срок / сравнение / столбики / список» над головой (одобрено Евгением 18.12.2026 на «Украинских номерах»).
# make('num:213 дней|на испанские номера')            крупная цифра и подпись (|red или |green — цвет цифры)
# make('srok:Въезд,не считают,gray;Решение,старт срока,green;Потом,риск штрафа,red|213 дней')   линия срока, 2–3 точки
# make('vs:900 €,раньше,gray;1100 €,теперь,red')     два числа рядом
# make('bars:Дней жары|2022=41;2025=36;2026=61')      столбики, последний красный
# make('list:Что взять|Паспорт;Прописка;Договор')     список с галочками, 2–4 коротких строки
# make('vopros:??? €|какой штраф?|gray=>до 500 €|если не сообщили|red=>500')   вопрос, который открывается суммой на слове «500» (последнее поле);
#      только там, где штраф или сумма, и не больше раза за ролик. step=1 — вопрос, иначе ответ
# make('png:k06_vs')   ГОТОВАЯ КАРТОЧКА МУС, чёрная с золотом (с 19.12.2026 главный вид), файл bank/<имя>.png; полный путь тоже можно
# make('vopros:png=p01_v=>png=p01_o=>500')   вопрос и ответ двумя картинками Мус, открывается на слове «500»
# make('beg:до 10 000 €|налог за год|foto=nalichnye')   БЕГУЩАЯ ЦИФРА, вид утверждён Евгением 25.12.2026: ФОТО справа + золотые цифры МУС крутятся. Всё с цифрами — суммы, проценты, сроки, температура.
#      foto= ставить ВСЕГДА, картинка по смыслу фразы: scripts/plashki_cifry/foto или narezka_longa/foto; нужной нет — заказать Мус (запрос в scripts/plashki_cifry/README.md). Без foto= рисуется старый вид, это брак.
#      число накручивается, пока карточка въезжает справа; процент до 100 ещё и с кольцом; третье поле red — красная цифра (штраф). pr — ход 0…1
#      вопрос с ответом: vopros:beg=??? €|какой штраф?=>beg=до 500 €|если не сообщили|red=>500
# step (1,2,3…) — сколько точек/строк уже показано; без него показано всё. Проба: python3 kartochki.py 'num:…' out.png
import os,sys,re,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
for _R in ('/home/claude/repo/fonts/','/home/claude/montazh/fonts/',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../fonts/')):
    if os.path.exists(_R+'montserrat-900.ttf'): break
M9,M8=_R+'montserrat-900.ttf',_R+'montserrat-800.ttf'
NAVY,RED,GRN,GRY,TXT=(22,42,84),(206,44,46),(30,140,78),(140,140,150),(60,60,72)
COL={'red':RED,'green':GRN,'gray':GRY,'navy':NAVY,'':NAVY}
TYPES=('num','srok','vs','bars','list','vopros','png','beg'); S=2
is_card=lambda k: ':' in k and k.split(':',1)[0] in TYPES
def _F(s,p): return ImageFont.truetype(p,int(s))
def _card(w,h):
    im=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w*S-1,h*S-1),28*S,fill=(252,250,246,255),outline=NAVY+(255,),width=5*S); return im,d
def _w(t,s,p): return ImageDraw.Draw(Image.new('L',(4,4))).textlength(t,font=_F(s*S,p))/S
def _t(d,x,y,t,s,c,p=M9,a='mm',mx=None):
    while mx and _w(t,s,p)>mx: s-=1
    d.text((x*S,y*S),t,font=_F(s*S,p),fill=c+(255,),anchor=a)
def _fin(im,pad=34):
    im=im.resize((im.width//S,im.height//S),Image.LANCZOS); o=Image.new('RGBA',(im.width+2*pad,im.height+2*pad),(0,0,0,0)); s=o.copy(); s.paste((0,0,0,255),(pad+4,pad+10),im.split()[3].point(lambda v:v*125//255)); s=s.filter(ImageFilter.GaussianBlur(13)); s.alpha_composite(im,(pad,pad)); return s
BANK=['','/home/claude/bank/','/home/claude/nz/foto/','/home/claude/nz/karty/']
def _png(n,w=880):
    f=next(b+n+e for b in BANK for e in ('','.png') if os.path.isfile(b+n+e)); i=Image.open(f).convert('RGBA'); i=i.resize((w*S,round(i.height*w*S/i.width)),Image.LANCZOS); return _fin(i)
BEG_T=1.8  # секунд: цифры крутятся, встают, по ним проходит блик
def _cifry():
    for d in ('/home/claude/repo/scripts/plashki_cifry',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../plashki_cifry'),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../plashki_cifry'),'/home/claude/montazh/scripts/plashki_cifry'):
        if os.path.isfile(d+'/cifry.py'):
            if d not in sys.path: sys.path.insert(0,d)
            import cifry; return cifry
_BEZ=set()
_NUM=re.compile(r'\d+(?:[ \u00a0]\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?')
def beg_spec(spec,step=99):
    spec=spec.split('@@')[0]
    if spec.startswith('vopros:'): spec=spec[7:].split('=>')[0 if step==1 else 1].replace('beg=','beg:',1)
    return spec if spec.startswith('beg:') else None
def beg_text(a,pr):
    e=1-(1-max(0.0,min(1.0,pr)))**3
    def f(m):
        q=m.group(0); v=float(re.sub('[ \u00a0]','',q).replace(',','.')); nd=len(re.split('[.,]',q)[1]) if re.search('[.,]',q) else 0
        z=v-15 if (1900<=v<=2100 and nd==0 and ' ' not in q) else 0.0
        if pr>=1: return q
        x=z+(v-z)*e; r=f'{x:.{nd}f}'.replace('.',',') if nd else str(int(x))
        if v>=1000 and ' ' in q and len(r)>3: r=r[:-3]+' '+r[-3:]
        return r
    return _NUM.sub(f,a)
def beg(spec,pr=1.0):
    A=spec[4:].split('|'); ft=next((q[5:] for q in A if q.startswith('foto=')),None); A=[q for q in A if not q.startswith('foto=')]
    C=_cifry() if ft else None
    if C:
        import numpy as np
        q=C.shorts(A[0],A[1] if len(A)>1 else '',len(A)>2 and A[2]=='red',ft,pr,sec=None if pr>=1 else pr*BEG_T)
        return _fin(Image.fromarray(np.ascontiguousarray(q[...,[2,1,0,3]]),'RGBA').resize((q.shape[1]*S,q.shape[0]*S),Image.BILINEAR))
    if spec not in _BEZ: _BEZ.add(spec); print('::warning::карточка с числом БЕЗ ФОТО, старый вид, добавь |foto=<имя>:',spec)
    pr=min(1.0,pr*BEG_T/1.15); a,b=A[0],A[1] if len(A)>1 else ''; red=len(A)>2 and A[2]=='red'
    m=re.search(r'(\d+(?:,\d+)?) ?%',a); ring=bool(m) and float(m.group(1).replace(',','.'))<=100
    W0,H0=880,(300 if b else 220); im=Image.new('RGBA',(W0*S,H0*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    g=Image.linear_gradient('L').resize((W0*S,H0*S)); bg=Image.composite(Image.new('RGBA',g.size,(8,8,10,255)),Image.new('RGBA',g.size,(34,30,24,255)),g)
    mk=Image.new('L',im.size,0); ImageDraw.Draw(mk).rounded_rectangle((0,0,W0*S-1,H0*S-1),30*S,fill=255); im.paste(bg,(0,0),mk)
    d.rounded_rectangle((3*S,3*S,W0*S-1-3*S,H0*S-1-3*S),28*S,outline=(214,170,84,255),width=5*S)
    x0=250 if ring else 0; cx=(W0+x0)/2-(10 if ring else 0); mx=W0-x0-70; t=beg_text(a,pr)
    if ring:
        e=1-(1-max(0.0,min(1.0,pr)))**3; bx=[46*S,(H0/2-92)*S,230*S,(H0/2+92)*S]; d.arc(bx,0,360,fill=(70,62,48,255),width=24*S)
        d.arc(bx,-90,-90+360*float(m.group(1).replace(',','.'))/100*e,fill=((226,62,54) if red else (240,196,92))+(255,),width=24*S)
    s=150
    cw=lambda f:max(f.getlength(c) for c in '0123456789')
    L=lambda q,f:sum(cw(f) if c.isdigit() else f.getlength(c) for c in q)
    while L(a,_F(s*S,M9))/S>mx: s-=2
    f=_F(s*S,M9); y=(H0*.40 if b else H0*.5)*S; x=cx*S-L(t,f)/2; tm=Image.new('L',im.size,0); dt=ImageDraw.Draw(tm)
    for c in t:
        w=cw(f) if c.isdigit() else f.getlength(c); dt.text((x+w/2,y),c,font=f,fill=255,anchor='ms' if False else 'mm') if c.isdigit() else dt.text((x,y),c,font=f,fill=255,anchor='lm'); x+=w
    c1,c2=((255,120,104),(206,34,34)) if red else ((255,232,160),(214,160,58)); gr=Image.linear_gradient('L').resize(im.size)
    im.paste(Image.composite(Image.new('RGBA',im.size,c2+(255,)),Image.new('RGBA',im.size,c1+(255,)),gr),(0,0),tm)
    if b: _t(ImageDraw.Draw(im),cx,H0*.79,b,60,(255,255,255),M8,mx=mx)
    return _fin(im)
def make(spec,step=99,p=1.0):
    if beg_spec(spec,step): return beg(beg_spec(spec,step),p)
    spec=spec.split('@@')[0]
    if spec.startswith('vopros:'): q=spec[7:].split('=>')[0 if step==1 else 1]; spec='png:'+q[4:] if q.startswith('png=') else 'num:'+q
    if spec.startswith('png:'): return _png(spec[4:])
    k,r=spec.split(':',1); A=r.split('|')
    if k=='num':
        a,b=A[0],A[1] if len(A)>1 else ''; c=COL[A[2] if len(A)>2 else '']; w=int(min(860,max(520,max(_w(a,118,M9),_w(b,56,M8))+70)))
        im,d=_card(w,276 if b else 190); _t(d,w/2,105 if b else 95,a,118,c,mx=w-56)
        if b: _t(d,w/2,214,b,56,TXT,M8,mx=w-56)
    elif k=='vs':
        im,d=_card(880,276); P=[(q.split(',')+[''])[:3] for q in A[0].split(';')]
        d.line((440*S,45*S,440*S,231*S),fill=(205,203,198,255),width=4*S)
        for i,(a,b,c) in enumerate(P[:2]):
            if i<step: _t(d,222+i*436,108,a,88,COL[c.strip()],mx=384); _t(d,222+i*436,212,b,54,TXT,M8,mx=384)
    elif k=='srok':
        P=[(q.split(',')+['',''])[:3] for q in A[0].split(';')]; n=len(P); lab=A[1] if len(A)>1 else ''
        im,d=_card(920,312); y=96; xs=[160,460,760] if n==3 else [235,685]; mx=270 if n==3 else 400
        for i in range(n-1): last=i==n-2 and step>=n; d.line((xs[i]*S,y*S,xs[i+1]*S,y*S),fill=(GRN if last else (205,203,206))+(255,),width=(15 if last else 11)*S)
        if lab and step>=n: _t(d,(xs[-1]+xs[-2])/2,y-48,lab,48,GRN,mx=270)
        for i,(a,b,c) in enumerate(P):
            on=i<step; rr=27 if on else 20; d.ellipse([(xs[i]-rr)*S,(y-rr)*S,(xs[i]+rr)*S,(y+rr)*S],fill=(COL[c.strip()] if on else (222,220,216))+(255,))
            if on: _t(d,xs[i],184,a,57,NAVY,mx=mx); _t(d,xs[i],254,b,46,(105,105,115) if c.strip()=='gray' else COL[c.strip()],M8,mx=mx)
    elif k=='bars':
        P=[q.split('=') for q in A[1].split(';')]; n=len(P); im,d=_card(860,336); _t(d,430,46,A[0],46,TXT,M8,mx=800); val=[float(v.replace(' ','').replace(',','.').rstrip('%€°')) for _,v in P]; M=max(val); base=274; bw=min(156,int(720/n-30))
        for i,(nm,v) in enumerate(P):
            x=430+(i-(n-1)/2)*(800/n); h=max(14,int(val[i]/M*182*p)); c=RED if i==n-1 else GRY; d.rounded_rectangle([(x-bw/2)*S,(base-h)*S,(x+bw/2)*S,base*S],8*S,fill=c+(255,))
            _t(d,x,base+31,nm,40,NAVY,M8,mx=800/n-14); _t(d,x,base-h+34 if h>60 else base-h-24,v,50,(255,255,255) if h>60 else c,mx=bw-10 if h>60 else 800/n-14)
    elif k=='list':
        P=A[1].split(';'); assert 2<=len(P)<=4; s=48; w=int(min(880,max(_w(A[0],50,M9),max(_w(q,s,M8) for q in P)+76)+80)); im,d=_card(w,98+len(P)*66); _t(d,w/2,52,A[0],50,NAVY,mx=w-60)
        for i,q in enumerate(P):
            y=122+i*66
            if i<step:
                d.ellipse([34*S,(y-20)*S,74*S,(y+20)*S],fill=GRN+(255,)); d.line([(44*S,y*S),(52*S,(y+9)*S),(65*S,(y-9)*S)],fill=(255,255,255,255),width=6*S,joint='curve'); _t(d,92,y,q,s,TXT,M8,'lm',mx=w-92-34)
    return _fin(im)
def place(spec,room,W=1080,step=99,p=1.0):
    """карточка в полосе от верха кадра до макушки (room px). Возвращает (картинка,x,y) или None, если не влезает читаемо"""
    im=make(spec,step,p); k=min(1.0,(room-14)/(im.height-40),900/(im.width-68))
    if k<0.68: return None
    if k<1: im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    return im,max(0,min(W-im.width-140+34,(W-im.width)//2)),max(0,int((room-im.height)/2)) if room-im.height<60 else 26
if __name__=='__main__': make(sys.argv[1]).save(sys.argv[2])
