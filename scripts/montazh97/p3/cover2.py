# Обложка v2: надписи-мазки GPT НАД головой, лицо и лоб открыты. python3 cover2.py N фон mazok.png
import sys, numpy as np
from PIL import Image, ImageFilter
n=sys.argv[1]; bgname=sys.argv[2]; mz=sys.argv[3]
P=f'/home/claude/p2/v{n}'; W,H=1080,1920
bg=Image.open(f'{P}/img/{bgname}.png').convert('RGB'); s=max(W/bg.width,H/bg.height)
bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1),Image.LANCZOS); x=(bg.width-W)//2; y=(bg.height-H)//2
bg=bg.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(3)).convert('RGBA')
L=Image.open(mz).convert('RGBA'); al=np.array(L)[:,:,3]
rows=np.where(al.max(1)>30)[0]; gaps=np.where(np.diff(rows)>60)[0]
cut=rows[gaps[np.argmax(np.diff(rows)[gaps])]]+30 if len(gaps) else L.height//2
def prep(im,w):
    bb=im.split()[3].point(lambda v:255 if v>30 else 0).getbbox(); bb=(max(0,bb[0]-10),max(0,bb[1]-10),min(im.width,bb[2]+10),min(im.height,bb[3]+14))
    im=im.crop(bb); return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
top=prep(L.crop((0,0,L.width,cut)),1000); bot=prep(L.crop((0,cut,L.width,L.height)),900)
TY=70; need=TY+top.height+25          # голова начинается ниже надписей
p=Image.open(f'{P}/person.png').convert('RGBA').resize((W,H),Image.LANCZOS)
pa=np.array(p)[:,:,3]; prow=np.where((pa>128).sum(1)>40)[0]; ptop=int(prow[0])
dy=max(0,need-ptop)
pp=Image.new('RGBA',(W,H),(0,0,0,0)); pp.alpha_composite(p,(0,dy))
a=pp.split()[3]; sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((0,0,0,150),(0,0),a.filter(ImageFilter.GaussianBlur(30)))
bg.alpha_composite(sh,(10,20)); bg.alpha_composite(pp)
bg.alpha_composite(top,((W-top.width)//2,TY))
bg.alpha_composite(bot,((W-bot.width)//2,H-bot.height-150))
logo=Image.open('/home/claude/p2/kg_big.png').convert('RGBA').resize((90,90),Image.LANCZOS); bg.alpha_composite(logo,(W-90-30,H-90-30))
out=f'/home/claude/p3/v{n}/oblozhka.jpg'; bg.convert('RGB').save(out,quality=93)
bg.convert('RGB').resize((360,640)).save(f'/tmp/cov_{n}.jpg'); print('ok',n,'dy',dy,'head',ptop+dy,'textbottom',need)
