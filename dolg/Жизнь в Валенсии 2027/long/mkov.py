"""Плашки для лонга: главы chN, плашки крупного плана pNN, вставки insN — в стиле «Медицины»."""
import json,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=json.load(open(sys.argv[1])); OD=sys.argv[2]; os.makedirs(OD,exist_ok=True)
F8='montserrat-800.ttf'; F9='montserrat-900.ttf'
NAVY=(16,24,40); GOLD=(255,196,0); WHITE=(245,247,250)
def plate(txt,size,padx,h,path,minw=0):
    f=ImageFont.truetype(F8,size); w=int(f.getlength(txt))+2*padx+10
    w=max(w,minw); im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],radius=14,fill=NAVY+(240,)); d.rectangle([0,0,9,h-1],fill=GOLD+(255,))
    bb=d.textbbox((0,0),txt,font=f); d.text((padx+10,(h-(bb[3]+bb[1]))//2),txt,font=f,fill=WHITE); im.save(path)
for i,(t,txt) in enumerate(P['CH']): plate(txt,40,24,72,f'{OD}/ch{i}.png')
for i,(a,b,txt) in enumerate(P['F']):
    if txt: plate(txt,52,34,116,f'{OD}/p{i:02d}.png')
COL={'R':(235,70,60),'G':(60,200,130),'Y':(255,196,0)}
def grid_bg():
    im=Image.new('RGB',(1920,1080),(10,18,36)); d=ImageDraw.Draw(im)
    for x in range(0,1920,60): d.line([x,0,x,1080],fill=(20,32,56))
    for y in range(0,1080,60): d.line([0,y,1920,y],fill=(20,32,56))
    g=Image.new('L',(1920,1080),0); ImageDraw.Draw(g).ellipse([360,140,1560,940],fill=90); g=g.filter(ImageFilter.GaussianBlur(160))
    im=Image.composite(Image.new('RGB',(1920,1080),(30,48,84)),im,g); d=ImageDraw.Draw(im); d.rectangle([0,0,1920,10],fill=GOLD); return im
for i,x in enumerate(P['INS']):
    im=grid_bg(); d=ImageDraw.Draw(im); c=COL[x['c']]
    fk=ImageFont.truetype(F8,46); k=x['k']; wk=fk.getlength(k); y=300
    d.text(((1920-wk)/2,y),k,font=fk,fill=GOLD); d.line([(1920-wk)/2-120,y+28,(1920-wk)/2-30,y+28],fill=GOLD,width=4); d.line([(1920+wk)/2+30,y+28,(1920+wk)/2+120,y+28],fill=GOLD,width=4)
    size=230
    while True:
        fb=ImageFont.truetype(F9,size); wb=fb.getlength(x['big'])
        if wb<1500: break
        size-=10
    bx0,by0,bx1,by1=(1920-wb)/2-70,400,(1920+wb)/2+70,700
    d.rounded_rectangle([bx0,by0,bx1,by1],radius=28,fill=(24,38,66),outline=c,width=5)
    bb=d.textbbox((0,0),x['big'],font=fb); d.text(((1920-wb)/2,(by0+by1)/2-(bb[3]+bb[1])/2),x['big'],font=fb,fill=c)
    fs=ImageFont.truetype(F8,52); ws=fs.getlength(x['sub']); d.text(((1920-ws)/2,760),x['sub'],font=fs,fill=WHITE)
    im.save(f'{OD}/ins{i}.png')
print('ok')
