import sys,json,cv2,subprocess,numpy as np
sys.path.insert(0,'/home/claude/montazh/scripts/karusel')
import slajdy as S, slajdshou as Z
from PIL import Image,ImageDraw
P='АРЕНДА · ТОРРЕФЬЕЛЬ, ВАЛЕНСИЯ'
# фото, центр кадра 4:5, движение 9:16 (от, до), подписи
SL=[(1,.75,(1.0,.25),dict(big='100 м²',title='4 спальни',price='1 500 € / месяц')),
(2,.45,(0,.85),dict(title='Гостиная',sub='обеденный стол и кондиционер')),
(3,0,(0,.45),dict(title='Спальня',sub='двуспальная кровать')),
(4,.8,(1,.4),dict(title='Дом 2001 года',sub='3-й этаж, радиаторы отопления')),
(5,1,(.35,1),dict(title='Ещё комната',sub='диван, столик, окно')),
(6,.55,(.1,1),dict(title='Кухня',sub='духовка и стиральная машина')),
(7,.4,(0,1),dict(title='2 санузла',sub='душевая кабина')),
(8,.35,(.7,.15),dict(title='Балкон',sub='окна Climalit с москитными сетками')),
(1,.95,(.3,1.0),dict(title='1 500 € в месяц',sub='WhatsApp +34 624 916 605',last=True))]
TOP={}
def over(s,i,fmt):
    c=S.FMT[fmt];W,H=c['W'],c['H'];im=Image.new('RGBA',(W,H),(0,0,0,0));p=ImageDraw.Draw(im)
    el=(S.layout_first if i==0 else S.layout_other)(p,s,c,W);h=sum(e[3] for e in el)
    top=c['bottom']-h if c['bottom'] else (c['first_top'] if i==0 else c['other_top'])
    TOP[(i,fmt)]=top-20
    a=np.zeros((H,W,4),np.uint8);a[...,:3]=(18,18,22);a[...,3]=(np.clip((np.arange(H)-(top-110))/90,0,1)*255).astype(np.uint8)[:,None]
    im=Image.fromarray(a);d=ImageDraw.Draw(im)
    if i==0:S.plashka(d,P,c['plashka_y'],W-40-c['right'])
    S.draw(d,el,c['x'],top,i==0);return im
def win(a,W,H,f,z=1.0):
    h=a.shape[0]/z;w=h*W/H;x=(a.shape[1]-w)*f;y=(a.shape[0]-h)/2
    M=np.array([[W/w,0,-x*W/w],[0,H/h,-y*H/h]],np.float32)
    return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
A={n:cv2.imread(f'tmp/{n}.png')[:,:,::-1].copy() for n in range(1,9)}
def pil(x):return Image.fromarray(x).convert('RGBA')
for i,(n,c,m,s) in enumerate(SL):
    o=over(s,i,'45');h=TOP[(i,'45')];im=Image.new('RGBA',(1080,1350),(18,18,22,255));im.paste(pil(win(A[n],1080,h,c)),(0,0));im.alpha_composite(o);im.convert('RGB').save(f'out/{i+1:02d}.jpg',quality=92)
N=len(SL);dur=[2.4]+[2.7]*(N-2)+[3.4];FPS=30;XF=.35
ov=[]
for i,(n,c,m,s) in enumerate(SL):
    o=over(s,i,'916');o.alpha_composite(Z.site_band_full(i==N-1));o=np.asarray(o).astype(np.float32);al=o[...,3:]/255
    ov.append(((o[...,:3]*al),1-al))
def fr(i,k):
    n,c,(a,b),s=SL[i];k=min(1,max(0,k));k=k*k*(3-2*k)*.5+k*.5
    h=TOP[(i,'916')];f=np.full((1920,1080,3),18,np.uint8);f[:h]=win(A[n],1080,h,a+(b-a)*k);r=cv2.multiply(f.astype(np.float32),ov[i][1].repeat(3,2))
    return cv2.convertScaleAbs(cv2.add(r,ov[i][0]))
for i in range(N):Image.fromarray(fr(i,0)).save(f'out/reel/{i+1:02d}.jpg',quality=92)
if len(sys.argv)>1:
    st=np.cumsum([0]+dur);T=st[-1];nf=int(T*FPS)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','tmp/nemoy.mp4'],stdin=-1)
    f0=fr(0,0)
    for q in range(nf):
        t=q/FPS;i=int(np.searchsorted(st,t,side='right')-1);x=fr(i,(t-st[i])/(dur[i]+XF));te=st[i+1]-t
        if i<N-1 and te<XF:x=cv2.addWeighted(x,te/XF,fr(i+1,0) if te>XF else fr(i+1,0),1-te/XF,0)
        if T-t<.35:x=cv2.addWeighted(x,(T-t)/.35,f0,1-(T-t)/.35,0)
        p.stdin.write(x.tobytes())
    p.stdin.close();p.wait();print(T)
