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
S=[Src('o1.mp4',11),Src('o2.mp4',104),Src('o3.mp4',236)]
def kadr(s):                       # s — время по звуку, камера раньше на кадр
    s-=1/30;q=S[2] if s>=236 else S[1] if s>=104 else S[0];return q.get(int(round((s-q.a)*30)))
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
def view(im,zoom,ac,out=(W,H)):    # ac 0 — разговор, 1 — лицо левее, справа карточка
    x0,y0,w=138*ac,55*ac,1388-138*ac
    w2=w/zoom;h2=w2*9/16;x=x0+(FX-x0)*(1-1/zoom);y=y0+(FY-y0)*(1-1/zoom)
    x=min(x,1388-w2);y=min(max(0,y),778-h2);s=out[0]/w2
    return cv2.warpAffine(im,np.float32([[s,0,-x*s],[0,s,-y*s]]),out,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
import plashki as P
FO={('h',0,0):'stoika',('h',1,0):'nebo',('h',1,1):'ekrany',('h',2,0):'krasny',('b',0):'ekrany',('b',2):'dva',('b',3):'krasny',('b',5):'zemlya',('b',6):'klyuchi',('b',7):'bereg',('b',8):'samolet',('b',10):'stoika',('b',12):'fasad',('b',13):'monety',('b',15):'kvart',('b',17):'nebo',('b',18):'ekrany',('b',19):'tri',('b',20):'grafik'}
PL2={}
for key,foto in FO.items():
    x=K.HK[key[1]][key[2]][2:] if key[0]=='h' else K.K[key[1]][3:];PL2[key]=P.Plashka(foto,x[0],x[1],x[2],red=x[4]=='r')
def stroka(t,v,y,h):               # строка чека: подпись белым, сумма золотыми цифрами
    r=P.tekst(np.zeros((h,640,3),np.uint8),t,38,y,36);tk=P.tokens(v,0);k=44/200;x=604-sum(P.G[q][0].shape[1]*k+3 if q!=' ' else 10 for q in tk)
    for q in tk:
        if q==' ':x+=10;continue
        c,a,dn=P.G[q];w,hh=max(1,round(c.shape[1]*k)),max(1,round(c.shape[0]*k));c=cv2.resize(c,(w,hh),interpolation=cv2.INTER_AREA);yy=y+42-hh+round(dn*k);r[yy:yy+hh,round(x):round(x)+w]=c;x+=c.shape[1]+3
    return r
CHK=P.Plashka('nomer','','1050 €',0,h=640,maxh=122,fy=260,rowsx=[stroka('Цена поставщика','1000 €',292,640),stroka('Моя наценка','+50 €',354,640),P.tekst(np.zeros((640,640,3),np.uint8),'Вы видите на сайте',38,424,40)])
CMP=[P.Plashka('fasad','Booking<br>берёт около 15%','150 €',0,w=560),P.Plashka('stol','Мой сайт<br>наценка 5%','50 €',0,w=560)]
x,y,c,a=D['srr'];y1=np.flatnonzero(a.sum(1)==0)[0];y1+=np.flatnonzero(a[y1:].sum(1)>0)[0];D['srr']=(x,y+int(y1),c[y1:],a[y1:])
TIT=np.zeros((H,W,3),np.uint8)
for i,l in enumerate(('С номера за 1000 €','зарабатывают')):
    wd=P.ImageDraw.Draw(P.Image.new('L',(9,9))).textlength(l,font=P.ImageFont.truetype(P.FN,54));TIT=P.tekst(TIT,l,960-wd/2,120+i*68,54,(218,235,244))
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
    if k[0] in('k','ch'):
        if AC and a-AC[-1][1]<.9:AC[-1][1]=b
        else:AC.append([a,b])
cuts=[];o=0
for a,b in R['body']:cuts.append(BODY+o/SP);o+=b-a
PL=[];last=-9;z=0                  # на склейках кадр то ближе, то дальше
for c in cuts:
    if c-last>4.2 and not any(a-.5<c<b+.3 for a,b in AC):PL.append((c,z));z^=1;last=c
PL.append((1e9,0))
page=cv2.resize(cv2.imread('scr.png')[:,:,:3],(1330,748),interpolation=cv2.INTER_AREA)
def okrug(w,h,r):
    m=np.zeros((h*2,w*2),np.uint8);cv2.rectangle(m,(r*2,0),(w*2-r*2,h*2),255,-1);cv2.rectangle(m,(0,r*2),(w*2,h*2-r*2),255,-1)
    for x in(r,w-r):
        for y in(r,h-r):cv2.circle(m,(x*2,y*2),r*2,255,-1)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
M1,M2,M3=okrug(1330,748,22),okrug(440,748,22),okrug(530,650,26)
def vstav(f,im,x,y,m):
    r=f[y:y+m.shape[0],x:x+m.shape[1]];a=cv2.merge([m]*3);cv2.add(cv2.multiply(r,255-a,scale=1/255),cv2.multiply(im,a,scale=1/255),dst=r)
def telo(t):
    s,_=syr(R['body'],t-BODY);im=kadr(s)
    ac=0
    for a,b in AC:ac=max(ac,ez((t-a+.12)/.34)*(1-ez((t-b)/.34)) if t>a-.12 else 0)
    for (c,z),(c2,_) in zip(PL,PL[1:]):
        if c<=t<c2:zm=(1.09 if z else 1.)*(1+.05*min(1,(t-c)/max(6,min(c2,TOT)-c)));break
    else:zm=1
    zm=1+(zm-1)*(1-ac);cur=[e for e in E if e[0]<=t<e[1]]
    if cur and cur[0][3][0] in('scr','sr'):
        a,b,i,k=cur[0];d=t-a;l=b-t
        if k[0]=='scr':
            f=np.full((H,W,3),(26,23,21),np.uint8);g=cv2.convertScaleAbs(page,alpha=1-.6*ez((d-.5)/.25));vstav(f,g,50,90,M1)
            x=view(im,1.,0,(1330,748));vstav(f,x[:,418:858],1430,90,M2);nal(f,'scf')
            p=out3((d-.55)/.3);nal(f,'lens',ez((d-.55)/.15),sc=.7+.3*p)
        else:
            x=view(im,1.,0,(1200,675));f=cv2.resize(cv2.blur(cv2.resize(x,(240,135)),(9,9)),(W,H));f=cv2.convertScaleAbs(f,alpha=.33)
            vstav(f,x[:650,313:843],695,335,M3);nal(f,'srr');f=cv2.add(f,TIT)
            p,o=vhod(d-.1);post(f,CMP[0],d-.1,85,150,op=max(0,o),dx=-(1-p)*200) if d>.1 else 0
            t2=K.T(138.9)-K.T(136.63)-.3;p,o=vhod(d-t2);post(f,CMP[1],d-t2,1275,150,op=o,dx=(1-p)*200) if d>t2 else 0
        if d<.2:f=cv2.addWeighted(f,ez(d/.2),view(im,zm,ac),1-ez(d/.2),0)
        elif l<.2:f=cv2.addWeighted(f,ez(l/.2),view(im,1,0),1-ez(l/.2),0)
        return f
    f=view(im,zm,ac)
    for a,b,i,k in cur:
        d,l=t-a,b-t
        if k[0]=='k':karta(f,('b',i),k[3:],d,l if not any(abs(e[0]-b)<.02 for e in E) else 9,next((('b',e[2]) for e in E if abs(e[1]-a)<.02 and e[3][0]=='k'),None))
        elif k[0]=='ch':
            t3=t-BODY-K.T(111.2);n=1+(t>=BODY+K.T(106.3))+(t3>=0);p,o=vhod(d);post(f,CHK,max(d,0) if t3<0 else t3,1240,60,op=o*ez(l/.16),sc=.84+.16*p,dx=(1-p)*170,nr=n,big=t3>=0)
        else:
            p=out3(d/.35);nal(f,('b',i),ez(d/.2)*ez(l/.25),dx=-(1-p)*90)
            if k[4]:
                q=1-ez(d/.3)*ez(l/.3);x0,x1=(150,POS[0]) if i<8 else (POS[1]-240,POS[1]);x=x0+(x1-x0)*ez((d-.3)/.6);lenta(f,min(7,int((x-1)//238)),x,[(POS[j],RED[j]) for j in range(3)],dy=q*210)
    if t-BODY<.35:lenta(f,0,150,[(POS[j],RED[j]) for j in range(3)],dy=ez((t-BODY)/.35)*210)
    if TOT-t<.45:f=cv2.convertScaleAbs(f,alpha=max(0,(TOT-t)/.45))
    return f
def fr(t):return vstup(t) if t<BODY else telo(t)
if __name__=='__main__':
    if sys.argv[1]=='kadry':
        ts=[float(x) for x in sys.argv[2:]];L=[cv2.resize(fr(t),(640,360),interpolation=cv2.INTER_AREA) for t in ts]
        while len(L)%3:L.append(L[0]*0)
        cv2.imwrite('kadry.jpg',cv2.vconcat([cv2.hconcat(L[i:i+3]) for i in range(0,len(L),3)]),[1,88])
    else:
        ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -i mixf.wav -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart proba2.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(int(TOT*FPS)):ff.stdin.write(fr(n/FPS).tobytes())
        ff.stdin.close();print('ок',ff.wait())
