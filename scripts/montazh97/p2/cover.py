# Обложка: фон (картинка GPT), настоящий Евгений во всю ширину, надписи GPT, логотип KG. python3 cover.py v97 фон
import sys, numpy as np, cv2
from PIL import Image, ImageFilter
d=sys.argv[1]; bgname=sys.argv[2]; n=d[1:]
W,H=1080,1920
bg=Image.open(f'{d}/img/{bgname}.png').convert('RGB'); s=max(W/bg.width,H/bg.height)
bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1),Image.LANCZOS); x=(bg.width-W)//2; y=(bg.height-H)//2
bg=bg.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(2)).convert('RGBA')
g=np.zeros((H,W,4),np.uint8); yy=np.arange(H)[:,None]; g[:,:,3]=np.clip(170*(1-yy/700),0,170).astype(np.uint8)*np.ones((1,W),np.uint8)
bg.alpha_composite(Image.fromarray(g))
p=Image.open(f'{d}/person.png').convert('RGBA').resize((W,H),Image.LANCZOS)
a=p.split()[3]; sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((0,0,0,150),(0,0),a.filter(ImageFilter.GaussianBlur(30)))
bg.alpha_composite(sh,(10,20)); bg.alpha_composite(p,(0,0))
L=Image.open(f'{d}/img/nadpis_{n}.png').convert('RGBA'); al=np.array(L)[:,:,3]
rows=np.where(al.max(1)>30)[0]; gaps=np.where(np.diff(rows)>60)[0]; cut=rows[gaps[0]]+30 if len(gaps) else L.height//2
def put(im,w,yy):
    bb=im.split()[3].point(lambda v:255 if v>30 else 0).getbbox(); bb=(max(0,bb[0]-12),max(0,bb[1]-12),min(im.width,bb[2]+12),min(im.height,bb[3]+16)); im=im.crop(bb); h=int(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS); bg.alpha_composite(im,((W-w)//2,yy))
put(L.crop((0,0,L.width,cut)),1030,230)
put(L.crop((0,cut,L.width,L.height)),860,1450)
logo=Image.open('kg_big.png').convert('RGBA').resize((96,96),Image.LANCZOS); bg.alpha_composite(logo,(W-96-40,110))
bg.convert('RGB').save(f'{d}/oblozhka.jpg',quality=93)
bg.convert('RGB').resize((360,640)).save(f'/tmp/cov_{n}.jpg')
print('ok')
