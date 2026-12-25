import cv2,numpy as np,pickle,json,subprocess,sys
import kartochki as K
cv2.setNumThreads(2)
D=pickle.load(open('sloi.pkl','rb'));D={k:tuple(int(q) for q in v[:2])+v[2:] for k,v in D.items()}
TL=json.load(open('tl.json'));R=json.load(open('rez.json'));SP=1.2;FPS=30;W,H=1920,1080
BODY=TL['body'];TOT=TL['total'];Y=(46,184,245)
class Src:
    def __init__(s,f,a):s.f,s.a,s.c,s.n,s.im=f,a,cv2.VideoCapture(f),-1,None;s.N=int(s.c.get(7))
    def get(s,k):
        k=min(max(k,0),s.N-1)
        if k<s.n or k>s.n+90:s.c.set(1,k);s.n=k-1
        while s.n<k:
            ok,x=s.c.read();s.n+=1
            if ok:s.im=x
        return s.im
S=[(11,104,Src('../full/o1.mp4',11)),(104,196,Src('../full/o2.mp4',104)),(196,258.9,Src('../full/o6.mp4',196)),(258.9,481.5,Src('../full/o4.mp4',258)),(481.5,999,Src('../full/o5.mp4',480))];S3=Src('../full/o3.mp4',236);SB=[Src(f'../chast2/otd/t{i:02d}.mp4',i*100) for i in range(21)];EK=Src('ekran2.mp4',0)
HUK=[0]
def kadr(s):                       # s — время по звуку, камера раньше на кадр
    if s>=10000:
        s-=10000+2/30;q=SB[min(20,int(s//100))];return q.get(int(round((s-q.a)*30)))
    s-=1/30;q=S3 if HUK[0] and s>236 else next(v for a,b,v in S if a<=s<b);return q.get(int(round((s-q.a)*30)))
def syr(ks,t):                     # время внутри склейки -> время сырой записи
    t*=SP
    for i,(a,b) in enumerate(ks):
        if t<b-a or i==len(ks)-1:return min(a+t,b-.02),i
        t-=b-a
ez=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)));out3=lambda x:1-(1-min(1,max(0,x)))**3
def nal(f,k,op=1.,dx=0,dy=0,sc=1.,cen=None):
    if op<=.01:return
    x,y,c,a=D[k] if not isinstance(k,tuple) or k in D else k
    if sc!=1:
        h,w=a.shape;cx,cy=(cen or (x+w/2,y+h/2));nw,nh=max(1,round(w*sc)),max(1,round(h*sc))
        c=cv2.resize(c,(nw,nh),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR);a=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
        x,y=cx-(cx-x)*sc,cy-(cy-y)*sc
    x,y=round(x+dx),round(y+dy);h,w=a.shape;x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0:return
    c=c[y0-y:y1-y,x0-x:x1-x];a=a[y0-y:y1-y,x0-x:x1-x]
    if op<1:c=cv2.convertScaleAbs(c,alpha=op);a=cv2.convertScaleAbs(a,alpha=op)
    r=f[y0:y1,x0:x1];ia=cv2.merge([255-a]*3);cv2.add(cv2.multiply(r,ia,scale=1/255),c,dst=r)
FX,FY=670,330                      # лицо на вырезанном кадре
FXY=[670,330]
def view(im,zoom,ac,out=(W,H)):    # ac 0 — разговор, 1 — лицо левее, справа карточка
    x0,y0,w=138*ac,55*ac,1388-138*ac
    w2=w/zoom;h2=w2*9/16;x=x0+(FXY[0]-x0)*(1-1/zoom);y=y0+(FXY[1]-y0)*(1-1/zoom)
    x=min(x,1388-w2);y=min(max(0,y),778-h2);s=out[0]/w2
    return cv2.warpAffine(im,np.float32([[s,0,-x*s],[0,s,-y*s]]),out,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
import plashki as P
PL2={('h',i,j):P.Plashka(*h[2:5],red=len(h)>5) for i,v in enumerate(K.HK) for j,h in enumerate(v)}
for i,k in enumerate(K.K):
    if k[0]=='k':PL2['b',i]=P.Plashka(*k[3:6],red=len(k)>6)
    if k[0]=='ad':PL2['b',i]=P.Plashka(k[3],(k[4],k[5]),None,knopka='Ссылка в описании')
CHK=P.Plashka('nomer','','1050 €',h=640,maxh=122,fy=260,rows=[P.stroka('Цена поставщика','1000 €',292,640,640),P.stroka('Моя наценка','+50 €',354,640,640),P.tekst(np.zeros((640,640,3),np.uint8),'Вы видите на сайте',38,424,40)[0]])
SPI=P.Plashka('karta','','',h=640,fy=250,rows=[P.punkt(l,262+i*70,640,640) for i,l in enumerate(K.SPL)])
SVP={i:[P.Plashka(*q[:3],red=len(q)>3,w=560) for q in(k[4],k[5])] for i,k in enumerate(K.K) if k[0]=='sv'}
CMP=[P.Plashka('fasad','Booking<br>берёт около 15%','150 €',w=560),P.Plashka('stol','Мой сайт<br>наценка 5%','50 €',w=560)]
x,y,c,a=D['srr'];y1=np.flatnonzero(a.sum(1)==0)[0];y1+=np.flatnonzero(a[y1:].sum(1)>0)[0];D['srr']=(x,y+int(y1),c[y1:],a[y1:])
TIT=np.zeros((H,W,3),np.uint8)
TIT,_=P.tekst(TIT,'С номера за 1000 €<br>зарабатывают',0,120,54,(218,235,244),cen=960,step=1.26)
def nadp(t,x,y,sz,col=(218,235,244),cherta=1):       # надпись у золотой черты: слой с тенью
    z,s2=P.tekst(np.zeros((H,W,3),np.uint8),t,x+44,y,sz,col);n=t.count('<br>')+1
    if cherta:z[y-2:y+round(n*sz*1.16)+4,x:x+14]=(46,184,245)
    a=cv2.dilate((z.max(2)>0).astype(np.uint8)*255,np.ones((3,3),np.uint8));q=cv2.GaussianBlur(cv2.dilate(a,np.ones((9,9),np.uint8)),(0,0),12);A=np.maximum(cv2.GaussianBlur(a,(0,0),1),(q*.8).astype(np.uint8));ys,xs=np.flatnonzero(A.max(1)>2),np.flatnonzero(A.max(0)>2)
    y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1;return int(x0),int(y0),z[y0:y1,x0:x1],A[y0:y1,x0:x1]
for i,k in enumerate(K.K):
    if k[0]=='t':
        dr=P.ImageDraw.Draw(P.Image.new('L',(9,9)));wd=max(dr.textlength(q,font=P.ImageFont.truetype(P.C.F8,100)) for q in k[3].split('<br>'));sz=int(min(92,66000/wd));D['b',i]=nadp(k[3],90,640 if sz>80 else 690,sz)
for i,k in enumerate(K.K):
    if k[0]=='e':D['b',i]=nadp(k[3],50,890,66)
    if k[0]=='sv':D['b',i]=P.tekst(np.zeros((H,W,3),np.uint8),k[3],0,150,58,(218,235,244),cen=960)[0]
D['adr']=nadp('kalmykovgroup.com<br>Ссылка в описании',90,800,74)
def kolokol():                     # кнопка «Подписаться» с колокольчиком
    im=np.zeros((H,W,3),np.uint8);x,y,w,h=690,900,540,104;m=np.zeros((H,W),np.uint8);r,_=P.C.ramka(w,h,30);m[y:y+h,x:x+w]=r;im[m>0]=(46,184,245);p=P.Image.fromarray(im);d=P.ImageDraw.Draw(p);d.text((x+300,y+52),'Подписаться',font=P.ImageFont.truetype(P.C.F8,50),fill=(20,16,14),anchor='mm')
    cx,cy=x+76,y+50;k=(20,16,14);d.pieslice((cx-23,cy-30,cx+23,cy+16),180,360,fill=k);d.rectangle((cx-23,cy-8,cx+23,cy+14),fill=k);d.rounded_rectangle((cx-31,cy+12,cx+31,cy+20),4,fill=k);d.ellipse((cx-8,cy+18,cx+8,cy+32),fill=k);d.ellipse((cx-5,cy-37,cx+5,cy-27),fill=k)
    return x,y,np.array(p)[y:y+h,x:x+w],r
D['bell']=kolokol()
TEN={(w,h):P.ten(w,h) for w,h in((640,560),(640,640),(560,560))}
def post(f,pl,t,x,y,op=1.,sc=1.,dx=0,**kw):
    if op<=.01:return
    im=pl.draw(t,**kw);h,w=im.shape[:2];m=pl.mask;tn=TEN[w,h]
    if sc!=1:
        nw,nh=max(2,round(w*sc)),max(2,round(h*sc));im=cv2.resize(im,(nw,nh),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR);m=cv2.resize(m,(nw,nh),interpolation=cv2.INTER_AREA);tn=cv2.resize(tn,(nw+120,nh+120));x+=(w-nw)/2;y+=(h-nh)/2;w,h=nw,nh
    x,y=round(x+dx),round(y);a=(tn*255*op).astype(np.uint8);sl((a*0)[...,None].repeat(3,2),a,f,x-60,y-34)
    if op<1:m=cv2.convertScaleAbs(m,alpha=op)
    sl(im,m,f,x,y)
def sl(c,a,f,x,y):
    h,w=a.shape;x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0:return
    c=c[y0-y:y1-y,x0-x:x1-x];a=a[y0-y:y1-y,x0-x:x1-x];r=f[y0:y1,x0:x1]
    cv2.add(cv2.multiply(r,cv2.merge([255-a]*3),scale=1/255),cv2.multiply(c,cv2.merge([a]*3),scale=1/255),dst=r)
def vhod(t):                       # въезд с лёгким отскоком
    p=min(1,max(0,t/.34));q=p-1;return 1+2.4*q**3+1.4*q**2,min(1,t/.12)
def karta(f,key,x,dt,dend,pred=None):
    if pred and dt<.34:post(f,PL2[pred],9,1240,70)
    p,o=vhod(dt);q=ez(dend/.16);post(f,PL2[key],dt,1240,70,op=o*q,sc=.84+.16*p,dx=(1-p)*170)
def lenta(f,on,pos,mk,dy=0):
    nal(f,('tr',on),dy=dy)
    for x,r in mk:nal(f,'mkr' if r else 'mk',dx=x-940,dy=dy)
    nal(f,'pl',dx=pos-940,dy=dy)
POS=[470,940,1420];ON=[1,3,5];RED=[0,0,1]
def hook(i,t):
    s,_=syr(R['hk'][i],t);d=TL['seg'][i][1];f=view(kadr(s),1+.03*t/d,1)
    for j,h in enumerate(K.HK[i]):
        if h[0]<=t<h[1]:karta(f,('h',i,j),h[2:],t-h[0],9,('h',i,j-1) if j else None)
    return f
def smaz(f,k):
    k=int(k)|1
    return f if k<4 else cv2.resize(cv2.blur(cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA),(k,1)),(W,H))
def vstup(t):
    for i,(a,d) in enumerate(TL['seg']):
        mk=[(POS[j],RED[j]) for j in range(i)]
        if t<a+d or (i==2 and t<TL['rw']):
            f=hook(i,min(t-a,d-.02));lenta(f,ON[i],POS[i]-60+60*(t-a)/d,mk);return f
        if i<2 and t<a+d+TL['JP']:         # карточка складывается в закладку, бегунок прыгает
            p=(t-a-d)/TL['JP'];s,_=syr(R['hk'][i],d-.02);j=len(K.HK[i])-1
            f=view(kadr(s),1.03,1);f=smaz(f,90*p)
            e=ez(p/.85);post(f,PL2['h',i,j],9,1240+(POS[i]-1560)*e,70+(930-350)*e,op=1-ez((p-.6)/.4),sc=1-.92*e)
            lenta(f,ON[i] if p<.5 else ON[i+1],POS[i]+(POS[i+1]-60-POS[i])*ez(p),mk+([(POS[i],RED[i])] if p>.75 else []));return f
    p=(t-TL['rw'])/TL['RW'];s=244-6*0-p*0;s,_=syr(R['hk'][2],4.3)
    f=view(kadr(s),1.03,1);f=smaz(f,64*min(1,min(p*7,(1-p)*9)+.25));f=cv2.convertScaleAbs(f,alpha=.66)
    m=cv2.warpAffine(f,np.float32([[1,0,260*np.sin(p*np.pi*5)*min(1,(1-p)*6,p*6)],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    e=ez(p*1.05);x=POS[2]+(150-POS[2])*e
    nal(m,'naz',min(1,p*9)*min(1,(1-p)*9)*(.72+.28*np.cos(p*25)));lenta(m,max(0,min(7,int(x//238))),x,[(POS[j],RED[j]) for j in range(3)]);return m
# сцены тела
E=[(BODY+K.T(k[1]),BODY+K.T(k[2]),i,k) for i,k in enumerate(K.K)]
E=[(a,(E[n+1][0] if n+1<len(E) and E[n+1][0]-b<.25 else b),i,k) for n,(a,b,i,k) in enumerate(E)]
AC=[]                              # отрезки, где лицо левее
for a,b,i,k in E:
    if k[0] in('k','ch','ad','sp'):
        if AC and a-AC[-1][1]<.9:AC[-1][1]=b
        else:AC.append([a,b])
cuts=[];o=0
for a,b in R['body']:cuts.append(BODY+o/SP);o+=b-a
PL=[];last=-9;z=0                  # на склейках кадр то ближе, то дальше
for c in cuts:
    if c-last>4.2 and not any(a-.5<c<b+.3 for a,b in AC):PL.append((c,z));z^=1;last=c
PL.append((1e9,0))
VT=[v[0] for v in K.V]
import bisect
def rakurs(s):                     # какая часть экрана в кадре в секунду записи s
    i=max(0,bisect.bisect_right(VT,s)-1);t,x,y,w=K.V[i][:4];hd=1-.045*min(1,(s-t)/14)
    def tight(x,y,w,h):return x+w*(1-h)*.45,y+w*.5624*(1-h)*.4,w*h
    c=tight(x,y,w,hd)
    if len(K.V[i])<5 and i and s-t<.8:
        q=K.V[i-1];p=ez((s-t)/.8);b=tight(*q[1:4],1-.045*min(1,(t-q[0])/14));c=tuple(u+(v-u)*p for u,v in zip(b,c))
    return c
def ekran(s):
    x,y,w=rakurs(s);h=w*748/1330;y=min(max(y,12),1068-h);k=1330/w;im=menyu.nalozhi(EK.get(int(round(s*30))),int(round(s*30)))
    if x+w>1466 and y+h>744:im=im.copy();im[744:1068,1466:1700]=im[744:1068,1458:1459]
    return cv2.warpAffine(im,np.float32([[k,0,-x*k],[0,k,-y*k]]),(1330,748),flags=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
import menyu
RAM=None
def ramka2(f,x,y,w,h,r,b):         # золотая рамка вокруг окна
    global RAM
    if RAM is None:RAM={}
    q=(w,h,r,b)
    if q not in RAM:
        m=okrug(w+2*b,h+2*b,r+b);m[b:-b,b:-b]=cv2.subtract(m[b:-b,b:-b],okrug(w,h,r));RAM[q]=m
    m=RAM[q];sl(np.full(m.shape+(3,),(46,184,245),np.uint8),m,f,x-b,y-b)
def lupa(f,s):
    for a,b,x,y,w,h in K.L:
        if a<=s<b:
            p=out3((s-a)/.3)*min(1,(b-s)/.18);k0=min(1080/w,320/h);k=k0*(.7+.3*p);im=EK.get(int(round(s*30)))[y:y+h,x:x+w]
            nw,nh=int(w*k)//2*2,int(h*k)//2*2;im=cv2.resize(im,(nw,nh),interpolation=cv2.INTER_CUBIC);X,Yy=715-nw//2,464-nh//2;g=f.copy()
            m=okrug(nw,nh,24);ramka2(g,X,Yy,nw,nh,24,8);sl(im,m,g,X,Yy);cv2.addWeighted(g,min(1,p*1.6),f,1-min(1,p*1.6),0,dst=f);return
def zat(s):                        # на время лупы страница темнеет
    return max([min(1,(s-a)/.25)*min(1,(b-s)/.18) for a,b,*_ in K.L if a<=s<b] or [0])
page=cv2.resize(cv2.imread('scr.png')[:,:,:3],(1330,748),interpolation=cv2.INTER_AREA)
def okrug(w,h,r):
    m=np.zeros((h*2,w*2),np.uint8);cv2.rectangle(m,(r*2,0),(w*2-r*2,h*2),255,-1);cv2.rectangle(m,(0,r*2),(w*2,h*2-r*2),255,-1)
    for x in(r,w-r):
        for y in(r,h-r):cv2.circle(m,(x*2,y*2),r*2,255,-1)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
M1,M2,M3=okrug(1330,748,22),okrug(440,748,22),okrug(530,650,26)
def vstav(f,im,x,y,m):
    r=f[y:y+m.shape[0],x:x+m.shape[1]];a=cv2.merge([m]*3);cv2.add(cv2.multiply(r,255-a,scale=1/255),cv2.multiply(im,a,scale=1/255),dst=r)
import os
if os.path.exists('lenta.npy'):    # миниатюры на дорожке — кадры самого ролика
    TH=np.load('lenta.npy');mt=okrug(232,114,10)
    for i in range(8):
        x,y,c,a=D['tr',i];c=np.full((150,1920,3),(26,23,21),np.uint8)
        for j in range(8):
            q=TH[j] if j==i else cv2.convertScaleAbs(TH[j],alpha=.42);vstav(c,q,6+238*j,18,mt)
            if j==i:ramka2(c,6+238*j,18,232,114,10,5)
        D['tr',i]=(0,930,c,np.full((150,1920),255,np.uint8))
TP={i:150+1600*(a-BODY)/(TOT-BODY) for a,b,i,k in E if k[0]=='t'}
GR=(np.clip(1-np.arange(1150)/1150,0,1)[None,:]**.7*np.clip(np.arange(560)/200,0,1)[:,None]*170).astype(np.uint8)
def tenl(f,o):                     # тень слева снизу, чтобы белый текст читался на белой рубашке
    a=cv2.convertScaleAbs(GR,alpha=o);r=f[520:1080,0:1150];cv2.multiply(r,cv2.merge([255-a]*3),scale=1/255,dst=r)
def telo(t):
    s,_=syr(R['body'],t-BODY);im=kadr(s);B2=s>=10000;FXY[:]=(617,333) if B2 else (670,330)
    ac=0
    for a,b in AC[max(0,bisect.bisect([q[0] for q in AC],t)-2):bisect.bisect([q[0] for q in AC],t)+1]:ac=max(ac,ez((t-a+.12)/.34)*(1-ez((t-b)/.34)) if t>a-.12 else 0)
    for (c,z),(c2,_) in zip(PL,PL[1:]):
        if c<=t<c2:zm=(1.09 if z else 1.)*(1+.05*min(1,(t-c)/max(6,min(c2,TOT)-c)));break
    else:zm=1
    zm=1+(zm-1)*(1-ac);cur=[e for e in E if e[0]<=t<e[1]]
    if cur and cur[0][3][0] in('e','sr','sv'):
        a,b,i,k=cur[0];d=t-a;l=b-t
        if k[0]=='e':
            f=np.full((H,W,3),(26,23,21),np.uint8);se=s-10000 if B2 else 59.4+d;pg=ekran(se);z=zat(se)
            if z>0:pg=cv2.convertScaleAbs(pg,alpha=1-.6*z)
            vstav(f,pg,50,90,M1);ramka2(f,50,90,1330,748,22,6)
            x=view(im,1.03,0,(1330,748));o=367 if B2 else 418;vstav(f,x[:,o:o+440],1430,90,M2);sos=[e for e in E if e[3][0]=='e' and abs(e[1]-a)<.05];p=out3(d/.35);nal(f,('b',i),ez(d/.2),dx=-(1-p)*60)
            lupa(f,se)
        elif k[0]=='sv':
            x=view(im,1.,0,(1200,675));f=cv2.resize(cv2.blur(cv2.resize(x,(240,135)),(9,9)),(W,H));f=cv2.convertScaleAbs(f,alpha=.33);o=268 if B2 else 313
            vstav(f,x[:650,o:o+530],695,335,M3);ramka2(f,695,335,530,650,26,6);f=cv2.add(f,D['b',i])
            p,o=vhod(d-.1);post(f,SVP[i][0],d-.1,85,150,op=max(0,o),dx=-(1-p)*200) if d>.1 else 0
            t2=BODY+K.T(10000+k[6])-a;p,o=vhod(d-t2);post(f,SVP[i][1],d-t2,1275,150,op=o,dx=(1-p)*200) if d>t2 else 0
        else:
            x=view(im,1.,0,(1200,675));f=cv2.resize(cv2.blur(cv2.resize(x,(240,135)),(9,9)),(W,H));f=cv2.convertScaleAbs(f,alpha=.33)
            vstav(f,x[:650,313:843],695,335,M3);nal(f,'srr');f=cv2.add(f,TIT)
            p,o=vhod(d-.1);post(f,CMP[0],d-.1,85,150,op=max(0,o),dx=-(1-p)*200) if d>.1 else 0
            t2=K.T(138.9)-K.T(136.63)-.3;p,o=vhod(d-t2);post(f,CMP[1],d-t2,1275,150,op=o,dx=(1-p)*200) if d>t2 else 0
        pe=any(abs(e[1]-a)<.02 and e[3][0] in('e','sv') for e in E);ne=any(abs(e[0]-b)<.02 and e[3][0] in('e','sv') for e in E)
        if d<.2 and not pe:f=cv2.addWeighted(f,ez(d/.2),view(im,zm,ac),1-ez(d/.2),0)
        elif l<.2 and not ne:f=cv2.addWeighted(f,ez(l/.2),view(im,1,0),1-ez(l/.2),0)
        return f
    f=view(im,zm,ac)
    for a,b,i,k in cur:
        d,l=t-a,b-t
        if k[0] in('k','ad'):karta(f,('b',i),k[3:],d,l if not any(abs(e[0]-b)<.02 for e in E) else 9,next((('b',e[2]) for e in E if abs(e[1]-a)<.02 and e[3][0] in('k','ad')),None))
        elif k[0]=='ch':
            t3=t-BODY-K.T(K.CH[1]);n=1+(t>=BODY+K.T(K.CH[0]))+(t3>=0);p,o=vhod(d);post(f,CHK,max(d,0) if t3<0 else t3,1240,60,op=o*ez(l/.16),sc=.84+.16*p,dx=(1-p)*170,nr=n,big=t3>=0)
        elif k[0]=='sp':
            n=sum(t>=BODY+K.T(q) for q in K.SPT);p,o=vhod(d);post(f,SPI,d,1240,60,op=o*ez(l/.16),sc=.84+.16*p,dx=(1-p)*170,nr=n)
        elif k[0]=='adr':tenl(f,ez(d/.2)*ez(l/.25)) if B2 else 0;p=out3(d/.35);nal(f,'adr',ez(d/.2),dx=-(1-p)*90)
        else:
            tenl(f,ez(d/.2)*ez(l/.25)) if B2 else 0;p=out3(d/.35);nal(f,('b',i),ez(d/.2)*ez(l/.25),dx=-(1-p)*90)
            if k[4]:
                q=1-ez(d/.3)*ez(l/.3);x1=TP[i];x0=max(120,x1-260);x=x0+(x1-x0)*ez((d-.3)/.6);lenta(f,min(7,int((x-1)//238)),x,[(POS[j],RED[j]) for j in range(3)],dy=q*210)
    for a,b in K.BELL:
        a,b=BODY+K.T(a),BODY+K.T(b)
        if a<=t<b:q=out3((t-a)/.3)*ez((b-t)/.25);pr=1-.07*np.exp(-((t-a-.55)/.09)**2);nal(f,'bell',min(1,q*1.2),dy=(1-q)*150,sc=pr)
    if t-BODY<.35:lenta(f,0,150,[(POS[j],RED[j]) for j in range(3)],dy=ez((t-BODY)/.35)*210)
    if TOT-t<.45:f=cv2.convertScaleAbs(f,alpha=max(0,(TOT-t)/.45))
    return f
def fr(t):
    HUK[0]=t<BODY;return vstup(t) if t<BODY else telo(t)
if __name__=='__main__':
    if sys.argv[1]=='kadry':
        ts=[float(x) for x in sys.argv[2:]];L=[cv2.resize(fr(t),(640,360),interpolation=cv2.INTER_AREA) for t in ts]
        while len(L)%3:L.append(L[0]*0)
        cv2.imwrite('kadry.jpg',cv2.vconcat([cv2.hconcat(L[i:i+3]) for i in range(0,len(L),3)]),[1,88])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])   # film <кадр от> <кадр до> <файл>, картинка без звука
        ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -g 60 -threads 2 {sys.argv[4]}'.split(),stdin=subprocess.PIPE)
        for n in range(a,min(b,int(TOT*FPS))):ff.stdin.write(fr(n/FPS).tobytes())
        ff.stdin.close();print('ок',ff.wait())
