# ЗОЛОТЫЕ БЕГУЩИЕ ЦИФРЫ МУС — утверждено Евгением 25.12.2026 02:01 для лонгов и шортсов. Одна программа на всех.
# shorts(spec, pr) — плашка шортса, прежний размер (5 к 2), фото справа. Лонг — scripts/long/plashki.py, цифры те же.
import cv2,numpy as np,os,re,glob
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__))+'/'
FN=next(p for p in (D+'../../fonts/','/home/claude/repo/fonts/','/home/claude/montazh/fonts/') if os.path.exists(p+'montserrat-800.ttf'))
F8,F9=FN+'montserrat-800.ttf',FN+'montserrat-900.ttf'
def segs(p,gap):
    x=np.flatnonzero(p);o=[];s=q=x[0]
    for k in x[1:]:
        if k-q>gap:o.append((s,q+1));s=k
        q=k
    return o+[(s,q+1)]
def _prep(im):
    im=np.clip((im.astype(np.float32)-14)*1.06,0,255).astype(np.uint8);return im,np.clip(im.max(2).astype(np.float32)*2.6,0,255).astype(np.uint8)
def _rows(f,gx,gy=12):
    im,a=_prep(cv2.imread(D+f+'.webp'));b=a>70;return im,a,[(y0,y1,[(x0,x1) for x0,x1 in segs(b[y0:y1].sum(0)>1,gx) if x1-x0>8]) for y0,y1 in segs(b.sum(1)>2,gy) if y1-y0>=30]
G={};RED={}                         # знак -> (картинка, маска, сколько ниже строки); высота цифры 200
def _put(k,im,a,x0,x1,y0,y1,base,s):
    w,h=max(1,round((x1-x0)*s)),max(1,round((y1-y0)*s));G[k]=(cv2.resize(im[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_AREA),cv2.resize(a[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_AREA),round((y1-base)*s))
def _load():
    im,a,R=_rows('w_cifry',3)
    for (y0,y1,xs),ch in zip(R,('01234','56789','%€$+,–')):
        assert len(xs)==len(ch);b=a>70;ref=xs[1] if ch[0]!='%' else xs[0];yy=np.flatnonzero(b[y0:y1,ref[0]:ref[1]].sum(1));t,base=y0+yy[0],y0+yy[-1]+1;s=200/(base-t)
        for c,(x0,x1) in zip(ch,xs):yy=np.flatnonzero(b[y0:y1,x0:x1].sum(1)>0);_put(c,im,a,x0,x1,y0+yy[0],y0+yy[-1]+1,base,s)
    q=G['–'];G['–']=(cv2.resize(q[0],(104,39)),cv2.resize(q[1],(104,39)),q[2])
    im,a,R=_rows('w_slova',45)
    for (y0,y1,xs),w in zip(R,('млрд','млн','отеля','базу')):
        x0,x1=xs[0][0],xs[-1][1];l=segs((a[y0:y1,x0:x1]>70).sum(0)>1,2)
        if w[0]=='м':x1=x0+l[-2][1]
        f=l[0];yy=np.flatnonzero((a[y0:y1,x0+f[0]:x0+f[1]]>70).sum(1)>1);base=y0+yy[-1]+1;_put(w,im,a,x0,x1,y0,y1,base,(150 if w!='базу' else 205)/(yy[-1]+1-yy[0]))
    for f,ws in(('w_red',('дороже','выше')),('w_dol',('3-й доллар','_'))):
        im,a,R=_rows(f,90)
        for (y0,y1,xs),w in zip(R,ws):_put(w,im,a,xs[0][0],xs[-1][1],y0,y1,y1,200/(y1-y0))
    G.pop('_')
_load()
def krasn(im):                      # золото -> красный металл (штраф, проигрыш)
    v=im.max(2).astype(np.float32);t=v/255;return np.stack([t**2.2*70,t**2.0*78,np.clip(v*1.02,0,255)],-1).astype(np.uint8)
def slovo(t,red=False):             # любое слово, которого Мус не рисовала: тем же золотом и объёмом
    k=(t,red)
    if k in RED:return RED[k]
    f=ImageFont.truetype(F8,274);x0,y0,x1,y1=f.getbbox(t,anchor='ls');w,h=x1-x0+16,y1-y0+16;m=Image.new('L',(w,h),0);ImageDraw.Draw(m).text((8-x0,8-y0),t,font=f,fill=255,anchor='ls');m=np.array(m)
    Y=(np.arange(h)[:,None]+y0-8+200)/200;Y=np.clip(Y,0,1.25)[...,None];c=np.float32([108,214,250])*(1-Y)+np.float32([18,146,236])*Y
    d=cv2.GaussianBlur(m.astype(np.float32),(0,0),5);gx=cv2.Sobel(d,cv2.CV_32F,1,0);gy=cv2.Sobel(d,cv2.CV_32F,0,1);r=np.clip((gx+gy*1.5)/255*5,-1,1)[...,None]
    im=np.clip(c+np.where(r>0,r*np.float32([110,70,30]),r*np.float32([20,80,110])),0,255).astype(np.uint8);im=(im*(m[...,None]/255.)).astype(np.uint8)
    if red:im=krasn(im)
    RED[k]=(im,m,max(0,y1+8));return RED[k]
def znak(k,red=False):
    if k in G:
        q=G[k]
        if red and k not in('дороже','выше'):
            if (k,'r') not in RED:RED[k,'r']=(krasn(q[0]),q[1],q[2])
            return RED[k,'r']
        return q
    return slovo(k,red)
def tokens(s):                      # «до 10 000 €» -> слова, цифры и знаки
    s=s.strip()
    if s in G:return [s]
    o=[]
    for p in s.split(' '):
        if o:o.append(' ')
        o+=[p] if p in G else re.findall(r'\d|[%€$+,–]|[^\d%€$+,–]+',p.replace('-','–') if re.fullmatch(r'[\d,\-–%€$]+',p) else p)
    return o
ez=lambda x:1-(1-min(1,max(0,x)))**4
class Chislo:                       # строка из цифр и слов; draw(t) рисует её с крутящимися цифрами
    GAP=8;SP=46
    def __init__(s,text,maxw,maxh,red=False):
        s.tk=tokens(text);R=[znak(k,red) if k!=' ' else None for k in s.tk]
        digit=lambda i:0<=i<len(s.tk) and s.tk[i].isdigit()
        gap=[(26 if digit(i-1) and digit(i+1) else s.SP) if k==' ' else 0 for i,k in enumerate(s.tk)]
        W=sum(r[0].shape[1]+s.GAP if r else g for r,g in zip(R,gap));up=max(r[0].shape[0]-r[2] for r in R if r);s.k=min(maxh/max(200,up*.93),maxw/W)
        rs=lambda z:cv2.resize(z,(max(1,round(z.shape[1]*s.k)),max(1,round(z.shape[0]*s.k))),interpolation=cv2.INTER_AREA)
        s.ch=[];x=0
        for k,r,g in zip(s.tk,R,gap):
            if r is None:x+=g*s.k;continue
            s.ch.append((k,round(x),rs(r[0]),rs(r[1]),round(r[2]*s.k)));x+=(r[0].shape[1]+s.GAP)*s.k
        s.w=round(x);s.h=round(200*s.k);s.up=round(up*s.k);s.dn=max(c[4] for c in s.ch);s.D={d:tuple(rs(z) for z in znak(d,red)[:2]) for d in '0123456789'};s.nd=sum(c[0].isdigit() for c in s.ch)
        s.T=.5+.12*s.nd+.08         # за сколько секунд все цифры встают
    @staticmethod
    def _p(f,c,a,x,y,y0=0,y1=9999):
        h,w=a.shape;Y0,Y1=max(0,y,y0),min(f.shape[0],y+h,y1);X0,X1=max(0,x),min(f.shape[1],x+w)
        if Y1<=Y0 or X1<=X0:return
        c=c[Y0-y:Y1-y,X0-x:X1-x];a=a[Y0-y:Y1-y,X0-x:X1-x];r=f[Y0:Y1,X0:X1];cv2.add(cv2.multiply(r,cv2.merge([255-a]*3),scale=1/255),cv2.multiply(c,cv2.merge([a]*3),scale=1/255),dst=r)
    def draw(s,f,x0,base,t):
        j=0;top=base-s.h-6
        for k,x,c,a,dn in s.ch:
            x+=x0
            if k.isdigit() and len(k)==1:
                j+=1;p=ez((t-.08)/(.5+.12*j));d=int(k)
                if p>=.999:s._p(f,c,a,x,base-c.shape[0]+dn);continue
                pos=(10+d)*p;i=int(pos);fr=pos-i
                for q,o in((i%10,fr),((i+1)%10,fr-1)):
                    cc,aa=s.D[str(q)];wm=c.shape[1]+max(6,round(12*s.k*1.5))
                    if aa.shape[1]>wm:cc=cv2.resize(cc,(wm,cc.shape[0]),interpolation=cv2.INTER_AREA);aa=cv2.resize(aa,(wm,aa.shape[0]),interpolation=cv2.INTER_AREA)
                    yq=round(base-cc.shape[0]+o*(s.h+14));Y=np.arange(aa.shape[0])+yq;e=max(12,s.h/4.2);aa=(aa*np.clip(np.minimum((Y-top+8)/e,(base+14-Y)/e),0,1)[:,None]).astype(np.uint8)
                    s._p(f,cc,aa,x+(c.shape[1]-cc.shape[1])//2,yq,top-8,base+14)
            else:
                p=ez((t-.1)/.35)
                if p>.02:s._p(f,c,cv2.convertScaleAbs(a,alpha=p),x,base-c.shape[0]+dn+round((1-p)*24*min(1,s.k*1.4)))
    def blik(s,f,x0,base,t):        # блик, когда цифра встала
        q=(t-s.T)/.5
        if not 0<q<1:return
        y0,y1=max(0,base-s.up-8),min(f.shape[0],base+s.dn+6);X=np.arange(f.shape[1],dtype=np.float32);Y=np.arange(y0,y1,dtype=np.float32)[:,None];g=np.exp(-((X+Y*.35-(x0-60+q*(s.w+320)))/40)**2)*.8
        f[y0:y1]=np.clip(f[y0:y1]*(1+g[...,None]),0,255).astype(np.uint8)
def ramka(w,h,r,t=6):
    m=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,255);i=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(i).rounded_rectangle((t*2,t*2,w*2-t*2-1,h*2-t*2-1),(r-t)*2,255)
    m,i=[np.array(q.resize((w,h),Image.LANCZOS)) for q in(m,i)];return m,cv2.subtract(m,i)
def metall(w,h,red):
    t=np.linspace(0,1,w)[None,:]*.7+np.linspace(0,1,h)[:,None]*.6;return np.clip(np.float32([60,50,225] if red else [92,196,250])*(.72+.28*np.cos(t*9))[...,None]*1.02,0,255).astype(np.uint8)
def kraska(f,c,a):return cv2.add(cv2.multiply(f,cv2.merge([255-a]*3),scale=1/255),cv2.multiply(c,cv2.merge([a]*3),scale=1/255))
def foto(name):                     # фото Мус без её рамки и чёрного низа, или обычное фото
    P=[D+'foto/',D+'../narezka_longa/foto/','/home/claude/nz/foto/','/home/claude/bank/','']
    p=next((d+name+e for d in P for e in('','.webp','.jpg','.png') if os.path.isfile(d+name+e)),None)
    if p is None:raise FileNotFoundError('нет фото для плашки: '+name)
    im=cv2.imread(p);mus='plashki_cifry/foto' in os.path.abspath(p)
    if mus:b=im.max(2)>45;ys,xs=np.flatnonzero(b.mean(1)>.12),np.flatnonzero(b.mean(0)>.12);im=im[ys[0]+16:ys[-1]-15,xs[0]+16:xs[-1]-15]
    return im,mus
_K={}
def shorts(text,sub,red,name,pr=1.0,sec=None,W=880,H=320):
    """плашка шортса: прежний размер, слева цифра, под ней подпись, справа фото уходит в чёрный. pr 0…1 — ход цифр"""
    k=(text,sub,red,name)
    if k not in _K:
        im,mus=foto(name);h,w=im.shape[:2]
        if mus:im=im[:int(h*.62)];h=im.shape[0]
        fw=round(W*.60);s=max(fw/w,H/h);im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);y=(im.shape[0]-H)//2;x=(im.shape[1]-fw)//2;im=cv2.convertScaleAbs(im[y:y+H,x:x+fw],alpha=1.1)
        n=Chislo(text,W*.60,150 if sub else 176,red);bg=np.full((H,W,3),(12,9,8),np.uint8);st=max(.04,(38+n.w*.80-(W-fw))/fw);g=np.clip((np.arange(fw)/fw-st)/.40,0,1);g=(g*g*(3-2*g))[None,:,None];bg[:,W-fw:]=(im*g+bg[:,W-fw:]*(1-g)).astype(np.uint8)
        L=np.zeros((H,W,3),np.uint8);p=Image.fromarray(L);d=ImageDraw.Draw(p);sz=52
        while sub and d.textlength(sub,font=ImageFont.truetype(F8,sz))>W*.62 and sz>38:sz-=1
        ls=[sub] if sub else []
        if sub and d.textlength(sub,font=ImageFont.truetype(F8,sz))>W*.62:
            ws=sub.split();sz=44;f=ImageFont.truetype(F8,sz);i=min(range(1,len(ws)),key=lambda i:max(d.textlength(' '.join(ws[:i]),font=f),d.textlength(' '.join(ws[i:]),font=f)));ls=[' '.join(ws[:i]),' '.join(ws[i:])]
            while max(d.textlength(l,font=ImageFont.truetype(F8,sz)) for l in ls)>W*.66 and sz>30:sz-=1
        if len(ls)>1:n=Chislo(text,W*.60,122,red)
        f=ImageFont.truetype(F8,sz);lh=round(sz*1.12);tot=n.up+n.dn+(18+lh*len(ls) if ls else 0);base=(H-tot)//2+n.up
        for i,l in enumerate(ls):d.text((41,base+n.dn+14+i*lh),l,font=f,fill=(0,0,0),stroke_width=5,stroke_fill=(1,1,1));d.text((40,base+n.dn+12+i*lh),l,font=f,fill=(255,255,255))
        L=np.array(p);A=cv2.dilate((L.max(2)>0).astype(np.uint8)*255,np.ones((3,3),np.uint8));A=cv2.GaussianBlur(A,(0,0),1.2);bg=kraska(bg,L,A)
        m,e=ramka(W,H,30);_K[k]=(bg,n,base,m,e,metall(W,H,red))
    bg,n,base,m,e,rc=_K[k];f=bg.copy();t=sec if sec is not None else pr*(n.T+.12);n.draw(f,38,base,t if pr<1 or sec is not None else 9)
    if sec is not None:n.blik(f,38,base,sec)
    f=kraska(f,rc,e);return cv2.merge([f,m])
if __name__=='__main__':            # python3 cifry.py "до 500 €" "если опоздали" krasny out.png [red]
    import sys;a=sys.argv;cv2.imwrite(a[4],shorts(a[1],a[2],len(a)>5,a[3]))
