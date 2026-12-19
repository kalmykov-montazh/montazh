import json,base64,io,sys,re,os
import numpy as np
from PIL import Image,ImageDraw
# obrez.py in.json папка — режет плашки Муса по золотой рамке, скругляет, кладёт PNG с прозрачностью
def gold(p): 
    r,g,b=[p[...,i].astype(int) for i in range(3)]
    return (r>130)&(g>90)&(b<130)&(r-b>60)
def ram(im):
    a=np.asarray(im);h,w=a.shape[:2];G=gold(a)
    ys=range(int(h*.3),int(h*.7),4);xs=range(int(w*.1),int(w*.9),8)
    def med(v):
        v=[x for x in v if x is not None];return int(np.median(v)) if len(v)>8 else None
    f=lambda line:(lambda n:int(n[0]) if len(n) else None)(np.flatnonzero(line))
    L=med([f(G[y,:int(w*.05)]) for y in ys]);R=med([f(G[y,::-1][:int(w*.05)]) for y in ys])
    T=med([f(G[:int(h*.12),x]) for x in xs]);B=med([f(G[::-1,x][:int(h*.12)]) for x in xs])
    return L,T,R,B
def cut(im,rad=78):
    L,T,R,B=ram(im);w,h=im.size
    kr=lambda v:v if v is not None and v<=40 else 0   # дальше 40 точек от края это уже картинка или буква, не рамка (19.12.2026)
    L,T,R,B=map(kr,(L,T,R,B));box=(L,T,w-R,h-B)
    c=im.crop(box).convert('RGBA');W,H=c.size;s=2
    m=Image.new('L',(W*s,H*s),0);ImageDraw.Draw(m).rounded_rectangle((0,0,W*s-1,H*s-1),rad*s,fill=255)
    b=Image.new('RGBA',(W*s,H*s),(0,0,0,0));ImageDraw.Draw(b).rounded_rectangle((4,4,W*s-5,H*s-5),rad*s,outline=(214,165,72,255),width=10*s)
    c.alpha_composite(b.resize((W,H),Image.LANCZOS))   # своя золотая рамка поверх: у Мус бока часто уходят за край
    c.putalpha(m.resize((W,H),Image.LANCZOS));return c,(L,T,R,B)
if __name__=='__main__':
    d=json.load(open(sys.argv[1]));o=sys.argv[2];os.makedirs(o,exist_ok=True);I={}
    for k,v in d.items():
        if ',' not in v: print('ПУСТО',k); continue
        im=Image.open(io.BytesIO(base64.b64decode(v.split(',',1)[1]))).convert('RGB')
        n=re.sub(r'[^\w -]','',k).strip();c,b=cut(im) if im.width>2.2*im.height else (im,None)
        c.save(f'{o}/{n}.png');print(n,im.size,b)
