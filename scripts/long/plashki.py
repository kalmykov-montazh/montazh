# плашки Мус: её фото + её золотые цифры, цифры крутятся барабаном. Картинки — /home/claude/mus/src
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import os;SRC=os.path.dirname(os.path.abspath(__file__))+'/mus/';FN='/home/claude/montazh/fonts/montserrat-800.ttf'
def segs(p,gap):
    x=np.flatnonzero(p);o=[];s=q=x[0]
    for k in x[1:]:
        if k-q>gap:o.append((s,q+1));s=k
        q=k
    return o+[(s,q+1)]
def prep(im):                       # чёрный фон в ноль, знак — сам себе маска
    im=np.clip((im.astype(np.float32)-14)*1.06,0,255).astype(np.uint8);m=im.max(2)
    return im,np.clip(m.astype(np.float32)*2.6,0,255).astype(np.uint8)
def rows(f,gx,gy=12):
    im,a=prep(cv2.imread(SRC+f+'.webp'));b=a>70;o=[]
    for y0,y1 in segs(b.sum(1)>2,gy):
        if y1-y0<30:continue
        o.append((y0,y1,[(x0,x1) for x0,x1 in segs(b[y0:y1].sum(0)>1,gx) if x1-x0>8]))
    return im,a,o
G={}                                # знак -> (картинка, маска), высота цифры = 200, общая линия низа
def put(k,im,a,x0,x1,y0,y1,base,s):
    c=im[y0:y1,x0:x1];m=a[y0:y1,x0:x1];w,h=max(1,round((x1-x0)*s)),max(1,round((y1-y0)*s))
    G[k]=(cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA),cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA),round((y1-base)*s))
im,a,R=rows('w_cifry',3)
for r,ch in zip(R,('01234','56789','%€$+,–')):
    y0,y1,xs=r;assert len(xs)==len(ch),(ch,xs)
    b=a>70;ref=xs[1] if ch[0]!='%' else xs[0];yy=np.flatnonzero(b[y0:y1,ref[0]:ref[1]].sum(1));t,base=y0+yy[0],y0+yy[-1]+1;s=200/(base-t)
    for c,(x0,x1) in zip(ch,xs):
        yy=np.flatnonzero(b[y0:y1,x0:x1].sum(1)>0);put(c,im,a,x0,x1,y0+yy[0],y0+yy[-1]+1,base,s)
G['–']=(cv2.resize(G['–'][0],(104,39)),cv2.resize(G['–'][1],(104,39)),G['–'][2])
im,a,R=rows('w_slova',45)
for (y0,y1,xs),w in zip(R,('млрд','млн','отеля','базу')):
    x0,x1=xs[0][0],xs[-1][1];l=segs((a[y0:y1,x0:x1]>70).sum(0)>1,2)
    if w[0]=='м':x1=x0+l[-2][1] if len(l)>1 else x1
    f=l[0];yy=np.flatnonzero((a[y0:y1,x0+f[0]:x0+f[1]]>70).sum(1)>1);base=y0+yy[-1]+1;xh=yy[-1]+1-yy[0]
    s=(150 if w!='базу' else 205)/xh;put(w,im,a,x0,x1,y0,y1,base,s)
for f,ws in(('w_red',('дороже','выше')),('w_dol',('3-й доллар','x'))):
    im,a,R=rows(f,90)
    for (y0,y1,xs),w in zip(R,ws):put(w,im,a,xs[0][0],xs[-1][1],y0,y1,y1,200/(y1-y0))
def tokens(num,n):
    s=num.replace('{}',str(n)).strip();o=[]
    for p in s.split(' ') if s not in G else [s]:
        if o:o.append(' ')
        o+= [p] if p in G else list(p)
    return o
def ramka(w,h,r=34):
    m=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,255);m=np.array(m.resize((w,h),Image.LANCZOS))
    i=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(i).rounded_rectangle((12,12,w*2-13,h*2-13),r*2-12,255);i=np.array(i.resize((w,h),Image.LANCZOS))
    return m,cv2.subtract(m,i)
def fon(name,w,h,fy):               # фото Мус без её рамки, на всю ширину, низ чёрный
    im=cv2.imread(SRC+name+'.webp');b=im.max(2)>45;y=np.flatnonzero(b.mean(1)>.25)
    ys=np.flatnonzero(b.mean(1)>.12);xs=np.flatnonzero(b.mean(0)>.12);x0,x1,y0,y1=xs[0]+16,xs[-1]-15,ys[0]+16,ys[-1]-15
    c=im[y0:y1,x0:x1];s=(w*1.08)/c.shape[1];c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);c=c[:int(h*1.08)]
    if c.shape[0]<int(h*1.08):c=cv2.copyMakeBorder(c,0,int(h*1.08)-c.shape[0],0,0,cv2.BORDER_CONSTANT)
    c=cv2.convertScaleAbs(c,alpha=1.12);g=np.clip((fy+20-np.arange(c.shape[0]))/110,0,1)**.8
    return (c*g[:,None,None]).astype(np.uint8)
def tekst(im,t,x,y,sz,col=(255,255,255),right=None):
    p=Image.fromarray(im);d=ImageDraw.Draw(p);f=ImageFont.truetype(FN,sz)
    for i,l in enumerate(t.split('<br>')):
        xx=x if right is None else right-d.textlength(l,font=f)
        d.text((xx,y+i*sz*1.16),l,font=f,fill=col,stroke_width=0)
    return np.array(p)
ez5=lambda x:1-(1-min(1,max(0,x)))**4
class Plashka:
    def __init__(s,foto,lab,num,n,w=640,h=560,red=0,maxh=140,fy=300,ly=None,rowsx=None):
        s.w,s.h,s.red=w,h,red;s.bg=fon(foto,w,h,fy);s.mask,s.edge=ramka(w,h)
        t=np.linspace(0,1,w)[None,:]*.7+np.linspace(0,1,h)[:,None]*.6;k=.72+.28*np.cos(t*9)
        c=np.float32([60,50,225] if red else [92,196,250]);s.rc=np.clip(c*k[...,None]*1.02,0,255).astype(np.uint8)
        s.lab=np.zeros((h,w,3),np.uint8);nl=lab.count('<br>')+1 if lab else 0;s.nb=h-34
        s.tk=tokens(num,n);W=sum(G[k][0].shape[1]+8 if k!=' ' else 44 for k in s.tk);s.k=min(maxh/200,(w-76)/W)
        s.H=round(200*s.k);s.nb=h-38-(18 if any(k in('млрд','базу','дороже') for k in s.tk) else 0)
        ly=ly if ly is not None else s.nb-s.H-26-nl*47
        s.lab=tekst(s.lab,lab,38,ly,40) if lab else s.lab
        s.ch=[];x=36
        for k in s.tk:
            if k==' ':x+=44*s.k;continue
            q=G[k];g=tuple(cv2.resize(z,(max(1,round(z.shape[1]*s.k)),max(1,round(z.shape[0]*s.k))),interpolation=cv2.INTER_AREA) for z in q[:2]);s.ch.append((k,round(x),g,round(q[2]*s.k)));x+=(q[0].shape[1]+8)*s.k
        s.D={d:tuple(cv2.resize(z,(max(1,round(z.shape[1]*s.k)),max(1,round(z.shape[0]*s.k))),interpolation=cv2.INTER_AREA) for z in G[d][:2]) for d in '0123456789'}
        s.nd=sum(k in s.D for k,*_ in s.ch);s.rx=rowsx or []
        s.hw=max(v[0].shape[1] for v in s.D.values())
    def _p(s,f,c,a,x,y,cl=None):
        h,w=a.shape;y0,y1=max(0,y,cl[0] if cl else 0),min(s.h,y+h,cl[1] if cl else s.h);x0,x1=max(0,x),min(s.w,x+w)
        if y1<=y0 or x1<=x0:return
        c=c[y0-y:y1-y,x0-x:x1-x];a=a[y0-y:y1-y,x0-x:x1-x];r=f[y0:y1,x0:x1];cv2.add(cv2.multiply(r,cv2.merge([255-a]*3),scale=1/255),cv2.multiply(c,cv2.merge([a]*3),scale=1/255),dst=r)
    def draw(s,t,big=True,nr=9):    # t — секунд с появления
        z=1.08-.05*min(1,t/4);ww=s.w*1.08/z*1;m=np.float32([[z/1.08,0,-(s.w*z-s.w)/2],[0,z/1.08,-(s.h*z-s.h)*.2]])
        f=cv2.warpAffine(s.bg,m,(s.w,s.h),flags=cv2.INTER_LINEAR);f=cv2.add(f,s.lab)
        for i,r in enumerate(s.rx):
            if i<nr:f=cv2.add(f,r)
        if big:
            j=0;top=s.nb-s.H-6;fin=.45+.13*s.nd
            for k,x,(c,a),dn in s.ch:
                if k in s.D:
                    d=int(k);j+=1;p=ez5((t-.08)/(.5+.13*j));pos=(10+d)*p;i=int(pos);fr=pos-i
                    if p>=.999:s._p(f,c,a,x,s.nb-c.shape[0])
                    else:
                        for q,o in((i%10,fr),((i+1)%10,fr-1)):
                            cc,aa=s.D[str(q)];wm=c.shape[1]+12
                            if aa.shape[1]>wm:cc=cv2.resize(cc,(wm,cc.shape[0]),interpolation=cv2.INTER_AREA);aa=cv2.resize(aa,(wm,aa.shape[0]),interpolation=cv2.INTER_AREA)
                            yq=round(s.nb-cc.shape[0]+o*(s.H+14));Y=np.arange(aa.shape[0])+yq;aa=(aa*np.clip(np.minimum((Y-top+8)/34,(s.nb+14-Y)/34),0,1)[:,None]).astype(np.uint8);s._p(f,cc,aa,x+(c.shape[1]-cc.shape[1])//2,yq,(top-8,s.nb+14))
                else:
                    p=ez5((t-.1)/.35)
                    if p>.02:s._p(f,c,cv2.convertScaleAbs(a,alpha=p),x,s.nb-c.shape[0]+dn+round((1-p)*24))
            q=(t-fin)/.5
            if 0<q<1:               # блик по цифрам, когда цифра встала
                X=np.arange(s.w,dtype=np.float32);Y=np.arange(s.h,dtype=np.float32)[:,None];g=np.exp(-((X+Y*.35-(q*1.5-.1)*s.w)/46)**2)*.75
                g[:s.nb-s.H-10]=0;f=np.clip(f*(1+g[...,None]),0,255).astype(np.uint8)
        f=cv2.add(cv2.multiply(f,cv2.merge([255-s.edge]*3),scale=1/255),cv2.multiply(s.rc,cv2.merge([s.edge]*3),scale=1/255))
        return f
def ten(w,h):                       # тень
    m=np.zeros((h+120,w+120),np.float32);m[60:-60,60:-60]=.62;return cv2.GaussianBlur(m,(0,0),22)
