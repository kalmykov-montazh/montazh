# выпадающий список, которого нет в записи OBS (окно Windows): рисуем строки сайта, подсветка идёт за курсором записи
import cv2,numpy as np,json,os
from PIL import Image,ImageDraw,ImageFont
S=['Выберите этап','Пока изучаю рынок и оцениваю возможности','Активно ищу объект','Уже выбрал подходящий объект','Согласовываю цену с продавцом','Направил предложение продавцу','Внёс резерв за объект','Подписал договор arras','Уже обращался в банк за ипотекой','Другое']
X,Y,W_,RH=479,730,950,25
def shr():
    import glob
    f=[p for p in glob.glob('/home/claude/montazh/**/*anrope*',recursive=True)+glob.glob('/usr/share/fonts/**/*anrope*',recursive=True) if p.endswith(('ttf','woff2','otf'))]
    f=f or [os.popen('fc-match -f %{file} "Noto Sans"').read()];F_=ImageFont.truetype(f[0],18)
    try:F_.set_variation_by_axes([500])
    except Exception:pass
    return F_
FN=shr()
def risuj(vyb):
    im=Image.new('RGB',(W_,RH*len(S)+4),(255,255,255));d=ImageDraw.Draw(im);d.rectangle((0,0,W_-1,RH*len(S)+3),outline=(118,118,118))
    for i,t in enumerate(S):
        if i==vyb:d.rectangle((1,2+i*RH,W_-2,1+(i+1)*RH),fill=(25,103,210))
        d.text((10,2+i*RH+RH/2),t,font=FN,fill=(255,255,255) if i==vyb else (30,42,58),anchor='lm')
    return np.array(im)[:,:,::-1].copy()
M=[risuj(i) for i in range(len(S))]
cx=np.zeros((22,16),np.uint8);poly=np.array([[1,1],[1,17],[5,13],[7,19],[11,18],[9,12],[14,12]],np.int32);cv2.fillPoly(cx,[poly],255);kur=np.full((22,16,3),255,np.uint8);cv2.polylines(kur,[poly],True,(40,40,40),1,cv2.LINE_AA)
if os.path.exists('menyu.json'):OUT={int(k):v for k,v in json.load(open('menyu.json')).items()}
else:
    c=cv2.VideoCapture('/home/claude/chast2/ekran/ekran.mp4');A0=539.95
    c.set(1,int(539.5*30));F=[c.read()[1] for _ in range(int(18*30))]
    pole=lambda f:f[690:726,490:760].astype(np.int16)
    p0=pole(F[0]);ch=[i for i,f in enumerate(F) if np.abs(pole(f)-p0).mean()>4 and np.abs(pole(f)-pole(F[-1])).mean()<2];A1=539.5+ch[0]/30;print('закрыть список в',round(A1,2))
    bg=np.median(np.array([f[560:1068,440:1460] for f in F[::15]]),0).astype(np.uint8)
    P={};last=(884,705)
    for i,f in enumerate(F):
        t=539.5+i/30
        if not A0<=t<A1:continue
        d=cv2.absdiff(f[560:1068,440:1460],bg).max(2);m=cv2.dilate((d>40).astype(np.uint8),np.ones((5,5)));n,_,s,_=cv2.connectedComponentsWithStats(m);s=[q for q in s[1:] if 60<q[4]<700 and q[2]<24 and q[3]<30]
        if s:q=max(s,key=lambda q:q[4]);last=(int(q[0]+442),int(q[1]+562))
        P[int(round(t*30))]=last
    vyb=0;OUT={}
    for k in sorted(P):
        x,y=P[k];r=int((y-Y-2)//RH)
        if 0<=r<len(S) and X<=x<=X+W_:vyb=r
        OUT[k]=(x,y,vyb)
    json.dump(OUT,open('menyu.json','w'))
    del F
def nalozhi(im,k):
    q=OUT.get(k)
    if not q:return im
    x,y,v=q;im=im.copy();m=M[v];h=min(m.shape[0],1068-Y);im[Y:Y+h,X:X+W_]=m[:h]
    # старое место курсора над полем не трогаем, рисуем курсор поверх списка
    if y>Y-20:
        a=cv2.merge([cx]*3)>0;r=im[y:y+22,x:x+16];r[a]=kur[a];cv2.polylines(r,[poly],True,(40,40,40),1,cv2.LINE_AA)
    return im
