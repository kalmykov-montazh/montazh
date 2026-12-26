# ekran_okno.py — ЭКРАН ВО ВЕСЬ КАДР ВМЕСТО ЛИЦА, когда Евгений показывает на экране (Евгений 26.12.2026 16:36: «если показываем что-то с экрана, вставляешь его, а не говорящую голову»).
# В cfg.py шортса: ekran=[(14.25,17.55),…] — секунды ШОРТСА (до 0,1), где вместо лица идёт запись экрана лонга с его мышкой; рядом s26.json (long, kuski).
# Берёт из папки лонга ekran2.mp4, rez.json, tl.json, menyu.py и ekran_scen.py (V — что в кадре, L — лупа). Мышка обведена золотым кругом. Карточки в эти секунды не ставить.
import json,os,sys,bisect,cv2,numpy as np
W,H=1080,1920; X0,Y0,PW,PH=30,140,1020,1120
ez=lambda v:max(0.,min(1.,v)); sm=lambda v:(lambda x:x*x*(3-2*x))(ez(v))
def okr(w,h,r):
    m=np.zeros((h,w),np.uint8); cv2.rectangle(m,(r,0),(w-r-1,h-1),255,-1); cv2.rectangle(m,(0,r),(w-1,h-r-1),255,-1)
    for x in(r,w-r-1):
        for y in(r,h-r-1): cv2.circle(m,(x,y),r,255,-1,cv2.LINE_AA)
    return m
class Ekran:
    def __init__(s,papka,J):
        s.J=J; V=J['long']; sys.path.insert(0,V); od=os.getcwd(); os.chdir(V)
        import ekran_scen as K, menyu; os.chdir(od)
        s.K=K; s.men=menyu; s.VT=[v[0] for v in K.V]; s.R=json.load(open(V+'/rez.json'))['body']; s.B0=json.load(open(V+'/tl.json'))['body']
        s.c=cv2.VideoCapture(V+'/ekran2.mp4'); s.n=-9; s.im=None; s.lup=[]; s.zc=1050; s.okna=[]; s.zakr=[]; s.T=s.shabl(); s.put={}
        s.off=[];o=0
        for k in J['kuski']:
            if len(k)==2:k=['L']+k
            s.off.append((o,k[0],k[1]));n=round((k[2]-k[1])*30)/30;o+=n
    def syr(s,t):
        t=(t-s.B0)*1.2
        for a,b in s.R:
            if t<b-a:return a+t
            t-=b-a
    def sek(s,st):   # секунда вырезанной камеры -> секунда записи экрана
        o,w,a=[q for q in s.off if q[0]<=st+1e-6][-1]; assert w=='L',('это не кусок лонга',st); z=s.syr(a+st-o); assert z>=10000,('экрана тут нет',st); return z-10000
    def get(s,n):
        if n==s.n:return s.im
        if not 0<n-s.n<=60:s.c.set(1,n);s.n=n-1
        while s.n<n:
            ok,x=s.c.read();s.n+=1
            if ok:s.im=x
        return s.im
    def shabl(s):
        return [(np.array(a,np.uint8),np.array(m,np.uint8)) for a,m in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mysh.json'))).values()]   # стрелка и рука, вырезаны из записи OBS
    def mysh(s,im,ok=None):   # ok=(x0,y0,x1,y1) искать только тут
        x0,y0,x1,y1=ok or (300,0,1500,1070);a=cv2.cvtColor(im[y0:y1,x0:x1],6);b=(9e9,0,0)
        for t,m in s.T:
            if a.shape[0]<=t.shape[0] or a.shape[1]<=t.shape[1]:continue
            r=cv2.matchTemplate(a,t,cv2.TM_SQDIFF,mask=m)/m.sum();v,_,p,_=cv2.minMaxLoc(r)
            if v<b[0]:b=(v,x0+p[0]+t.shape[1]/2,y0+p[1]+t.shape[0]/2)
        return b
    def put_myshi(s,n0,n1):   # путь мышки: точные совпадения, потом пропуски добираем рядом с соседями, короткие дыры соединяем
        N=list(range(n0,n1+1));P=[];K=[]
        for n in N:
            im=s.get(n);K.append(im);p=next((q for q in P[::-1][:3] if q),None);b=(9e9,)
            if p:b=s.mysh(im,(max(300,int(p[0])-90),max(0,int(p[1])-90),min(1500,int(p[0])+90),min(1070,int(p[1])+90)))
            if b[0]>900:q=s.mysh(im);b=q if q[0]<1500 or q[0]<b[0]-150 else b
            P.append((b[1],b[2]) if b[0]<(2600 if p and abs(b[1]-p[0])+abs(b[2]-p[1])<120 else 1500) else None)
        for i in range(len(P)-2,-1,-1):   # назад
            if P[i] is None and P[i+1]:
                p=P[i+1];b=s.mysh(K[i],(max(300,int(p[0])-90),max(0,int(p[1])-90),min(1500,int(p[0])+90),min(1070,int(p[1])+90)))
                if b[0]<2000:P[i]=(b[1],b[2])
        k=[i for i,p in enumerate(P) if p];nk=len(k)
        for a,b in zip(k,k[1:]):
            if b-a<=12:
                for i in range(a+1,b):q=(i-a)/(b-a);P[i]=tuple(P[a][j]+(P[b][j]-P[a][j])*q for j in(0,1))
        print('мышка найдена в',nk,'из',len(N),'с соединением',sum(1 for p in P if p))
        for n,p in zip(N,P):s.put[n]=p
    def vid(s,i,t):   # что показать: x,y,ширина под вертикальное окно
        v=s.K.V[i];x,y,w=v[1:4];h=w*.5624;e=s.VT[i+1] if i+1<len(s.VT) else t+9
        l=[q for q in s.K.L if q[0]<e and q[1]>v[0] and x-60<=q[2]+q[4]/2<=x+w+60 and y-60<=q[3]+q[5]/2<=y+h+260]
        cw=max(600.,min(860.,w*.72));ch=cw*PH/PW
        cx=(l[0][2]+l[0][4]/2) if l and l[0][4]<cw else x+w*.5
        X=min(max(cx-cw/2,x-20),max(x-20,x+w-cw+20));Y=max(12,min(y,1066-ch));return X,Y,cw
    def kadr_okna(s,t):
        for a,b,x,y,w in s.okna:
            if a-.05<=t<=b+.05:return x,y,w
        i=max(0,bisect.bisect_right(s.VT,t)-1);c=s.vid(i,t);d=t-s.VT[i]
        if i and d<.9 and len(s.K.V[i])<5:b=s.vid(i-1,t);p=sm(d/.9);c=tuple(u+(v-u)*p for u,v in zip(b,c))
        z=1-.04*min(1,d/14);return c[0]+c[2]*(1-z)/2,c[1]+c[2]*PH/PW*(1-z)*.3,c[2]*z
    def kadr(s,t):   # t — секунда записи экрана
        n=int(round(t*30));im=s.men.nalozhi(s.get(n),n);x,y,w=s.kadr_okna(t);k=PW/w
        if x+w>1466 and y+w*PH/PW>744:im=im.copy();im[744:1068,1466:1700]=im[744:1068,1458:1459]
        if im[38,840,0]>110 and im[38,840,2]<30 and im[38,840,1]<90:im=im.copy();im[24:56,842:884]=im[38,836]   # флаг языка в шапке Booking
        for a,b,x0,y0,x1,y1 in s.zakr:   # чужая реклама, флаги, личное: закрасить цветом страницы слева от места
            if a-.05<=t<=b+.05:im=im.copy();im[y0:y1,x0:x1]=im[(y0+y1)//2,max(0,x0-2)]
        p=cv2.warpAffine(im,np.float32([[k,0,-x*k],[0,k,-y*k]]),(PW,PH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        fon=cv2.convertScaleAbs(cv2.resize(cv2.blur(cv2.resize(p,(54,96)),(9,9)),(W,H),interpolation=cv2.INTER_CUBIC),alpha=.26)
        m=s.put.get(n); L=next((q for q in s.lup+list(s.K.L) if q[0]<=t<q[1]),None); al=0
        if L:al=min(1,(1-(1-ez((t-L[0])/.3))**3))*min(1,(L[1]-t)/.18)
        def krug(a,px,py,r):o=a.copy();cv2.circle(o,(px,py),r,(60,215,255),-1,cv2.LINE_AA);cv2.addWeighted(o,.30,a,.70,0,dst=a);cv2.circle(a,(px,py),r,(0,180,250),5,cv2.LINE_AA)
        if m:krug(p,int((m[0]-x)*k),int((m[1]-y)*k),40)
        if al>0:p=cv2.convertScaleAbs(p,alpha=1-.45*al)
        s.ram(fon,p,X0,Y0,34)
        if al>0:
            a,b,lx,ly,lw,lh=L
            if lh<110 and lw>600:   # длинная узкая полоса (календарь): лупа едет за мышкой, цифры крупные
                z=[s.put[j][0] for j in range(n-24,n+25) if s.put.get(j)];c=sum(z)/len(z) if z else s.zc;s.zc=s.zc+(c-s.zc)*.22 if getattr(s,'zc0',None)==a else c;s.zc0=a;lx=int(min(max(s.zc-180,lx),lx+lw-360));lw=360
            q=im[ly:ly+lh,lx:lx+lw];kk=min(980/lw,(620 if lh>200 else 330)/lh)*(.72+.28*al);nw,nh=int(lw*kk)//2*2,int(lh*kk)//2*2;q=cv2.resize(q,(nw,nh),interpolation=cv2.INTER_CUBIC)
            if m and lx<m[0]<lx+lw and ly-6<m[1]<ly+lh+6:krug(q,int((m[0]-lx)*kk),int((m[1]-ly)*kk),52)
            g=fon.copy();s.ram(g,q,540-nw//2,Y0+int(PH*.60)-nh//2,26);cv2.addWeighted(g,min(1,al*1.6),fon,1-min(1,al*1.6),0,dst=fon)
        return fon
    def ram(s,f,im,x,y,r):
        h,w=im.shape[:2];b=7;x=max(b,x)
        for a,ix,iy,mm in((np.full((h+2*b,w+2*b,3),(46,184,245),np.uint8),x-b,y-b,okr(w+2*b,h+2*b,r+b)),(im,x,y,okr(w,h,r))):
            q=f[iy:iy+a.shape[0],ix:ix+a.shape[1]];z=mm[:q.shape[0],:q.shape[1],None].astype(np.float32)/255;q[:]=(q*(1-z)+a[:q.shape[0],:q.shape[1]]*z).astype(np.uint8)
