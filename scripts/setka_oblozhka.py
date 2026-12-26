# setka_oblozhka.py вход.jpg выход.jpg — ОБЛОЖКА ПОД СЕТКУ INSTAGRAM (3:4 показывает только y 240–1680 из 1920).
# Находит верх цветных мазков; если выше 270 — опускает всю картинку, верх достраивает из полосы над мазками.
# Лицо опускается вместе с фоном. Уже нормальную обложку не трогает. Возврат: печатает «ok <верх>» или «сдвиг N».
import sys,cv2,numpy as np
LIM=272
def maska(im):
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);H,S,V=h[...,0].astype(int),h[...,1],h[...,2]
    red=(S>200)&(V>185)&((H<5)|(H>172)); yel=(S>225)&(V>225)&(H>22)&(H<31); blu=(S>225)&(V>150)&(H>108)&(H<122)
    return red|yel|blu
def verh(im):
    # 26.12.2026: верх обложки теперь может быть с красивым фоном (небо, цветы, фонари). Чтобы яркий фон не приняли за надпись,
    # идём от жёлтого мазка вверх, пока цвет сплошной, и росчерки ищем не выше 130 точек над главным мазком.
    k=maska(im); r=np.where(k[:900].sum(1)>330)[0]
    if not len(r): return None,None
    glav=int(r[0])                      # верх главного мазка
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); yel=(h[...,1]>225)&(h[...,2]>225)&(h[...,0]>22)&(h[...,0]<31)
    j=np.where(yel[:900].sum(1)>330)[0]
    if len(j):                          # есть жёлтый мазок: берём только блок, который с ним слитный
        i=int(np.searchsorted(r,j[len(j)//2]))
        while i>0 and r[i]-r[i-1]<=45: i-=1
        glav=int(r[i])
    v0=max(0,glav-130)
    m=k[v0:glav+1].copy().astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)))
    n,l,st,_=cv2.connectedComponentsWithStats(m)
    y=[v0+st[i][1] for i in range(1,n) if st[i][2]>70]   # росчерки над мазком
    return glav,min(y+[glav])
def sdelat(im):
    im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_AREA) if im.shape[:2]!=(1920,1080) else im
    glav,top=verh(im)
    if glav is None or top>=250: return im,0,glav,top
    S=LIM-top
    t=max(12,top-10)                    # полоса без надписей
    Y=np.arange(S+t,dtype=np.float32)
    # внизу полосы масштаб 1:1, чем выше, тем сильнее растяжение
    u=(S+t-1-Y); L=float(S+t-1); a=(t-1)/L
    src=(t-1)-(u*(1.0) if a>=1 else (t-1)*(1-np.power(1-u/L,1/a)))
    mx,my=np.meshgrid(np.arange(1080,dtype=np.float32),src)
    ext=cv2.remap(im,mx,my.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    # мягкое размытие вверх, чтобы листья и стены не шли полосами (в сетке этого места не видно)
    sm=cv2.resize(ext,(270,max(2,(S+t)//4)),interpolation=cv2.INTER_AREA)
    b1=cv2.resize(cv2.GaussianBlur(sm,(0,0),5),(1080,S+t),interpolation=cv2.INTER_CUBIC)
    b2=cv2.resize(cv2.GaussianBlur(sm,(0,0),16),(1080,S+t),interpolation=cv2.INTER_CUBIC)
    w1=np.clip((S+8-Y)/45,0,1)[:,None,None]; w2=np.clip((S-30-Y)/130,0,1)[:,None,None]
    e=ext*(1-w1)+b1*w1; e=e*(1-w2)+b2*w2
    ext=np.clip(e,0,255).astype(np.uint8)
    out=np.vstack([ext,im[t:]])[:1920]
    return out,S,glav,top
if __name__=='__main__':   # третий аргумент «надо» — писать файл, только если надпись правда срезана
    im=cv2.imdecode(np.fromfile(sys.argv[1],np.uint8),1); o,S,g,t=sdelat(im)
    if S or len(sys.argv)<4: cv2.imencode('.jpg',o,[1,94])[1].tofile(sys.argv[2])
    print(f'сдвиг {S}' if S else f'не срезана, верх {t}')
