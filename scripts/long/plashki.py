# плашка лонга 640x560: фото Мус сверху, белая подпись, внизу золотая бегущая цифра. Цифры и фото — scripts/plashki_cifry
import sys,cv2,numpy as np
sys.path.insert(0,'/home/claude/montazh/scripts/plashki_cifry')
import cifry as C
from PIL import Image,ImageDraw,ImageFont
def tekst(im,t,x,y,sz,col=(255,255,255),maxw=9999,cen=None,step=1.16):
    p=Image.fromarray(im);d=ImageDraw.Draw(p);ls=t.split('<br>')
    while max(d.textlength(l,font=ImageFont.truetype(C.F8,sz)) for l in ls)>maxw:sz-=1
    f=ImageFont.truetype(C.F8,sz)
    for i,l in enumerate(ls):d.text((x if cen is None else cen-d.textlength(l,font=f)/2,y+i*sz*step),l,font=f,fill=col)
    return np.array(p),sz
class Plashka:
    def __init__(s,foto,lab,num,red=0,w=640,h=560,maxh=140,fy=300,rows=None,knopka=None):
        s.w,s.h=w,h;im,mus=C.foto(foto);k=w*1.08/im.shape[1];im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);H=int(h*1.08);im=im[:H];im=cv2.copyMakeBorder(im,0,H-im.shape[0],0,0,cv2.BORDER_CONSTANT);im=cv2.convertScaleAbs(im,alpha=1.12)
        g=np.clip((fy+20-np.arange(H))/110,0,1)**.8;s.bg=(im*g[:,None,None]).astype(np.uint8);s.mask,s.edge=C.ramka(w,h,34);s.rc=C.metall(w,h,red);s.rows=rows or [];s.lab=np.zeros((h,w,3),np.uint8);s.n=None
        if num:
            s.n=C.Chislo(num,w-76,maxh,red);s.base=h-34-max(s.n.dn,4);nl=lab.count('<br>')+1 if lab else 0
            if lab:s.lab,_=tekst(s.lab,lab,38,s.base-s.n.up-24-nl*46,40,maxw=w-70)
        elif knopka:
            t,z=lab;s.lab,sz=tekst(s.lab,t,38,fy-46,56,(92,204,250),maxw=w-70);s.lab,_=tekst(s.lab,z,38,fy+28,42,maxw=w-70)
            p=Image.fromarray(s.lab);d=ImageDraw.Draw(p);d.rounded_rectangle((36,h-98,w-36,h-32),20,fill=(46,184,245));f=ImageFont.truetype(C.F8,36);d.text((w/2,h-65),knopka,font=f,fill=(20,16,14),anchor='mm');s.lab=np.array(p)
        s.la=cv2.GaussianBlur(cv2.dilate((s.lab.max(2)>0).astype(np.uint8)*255,np.ones((3,3),np.uint8)),(0,0),1.1)
    def draw(s,t,big=True,nr=99):
        z=1.08-.05*min(1,max(0,t)/4);m=np.float32([[z/1.08,0,-(s.w*z-s.w)/2],[0,z/1.08,-(s.h*z-s.h)*.2]]);f=cv2.warpAffine(s.bg,m,(s.w,s.h),flags=cv2.INTER_LINEAR);f=C.kraska(f,s.lab,s.la)
        for r in s.rows[:nr]:f=cv2.add(f,r)
        if s.n and big:s.n.draw(f,36,s.base,t);s.n.blik(f,36,s.base,t)
        return C.kraska(f,s.rc,s.edge)
def stroka(t,v,y,w,h):              # строка чека: слева белым, справа золотая сумма
    r,_=tekst(np.zeros((h,w,3),np.uint8),t,38,y,36);n=C.Chislo(v,300,44);n.draw(r,w-38-n.w,y+38,99);return r
def punkt(t,y,w,h):                 # пункт списка с золотой галочкой
    r,_=tekst(np.zeros((h,w,3),np.uint8),t,96,y,38,maxw=w-130);cv2.polylines(r,[np.int32([[42,y+24],[56,y+38],[80,y+8]])],False,(70,190,250),8,cv2.LINE_AA);return r
def ten(w,h):
    m=np.zeros((h+120,w+120),np.float32);m[60:-60,60:-60]=.62;return cv2.GaussianBlur(m,(0,0),22)
