import base64,glob
from playwright.sync_api import sync_playwright
b=lambda p:'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
F='/home/claude/montazh/fonts/'
f64=lambda p:base64.b64encode(open(F+p,'rb').read()).decode()
CSS=f"""@font-face{{font-family:M;src:url(data:font/ttf;base64,{f64('manrope-var.ttf')});font-weight:200 800}}
*{{box-sizing:border-box;margin:0}}body{{width:1920px;height:1080px;overflow:hidden;background:#15171A;font-family:M;font-weight:800;color:#F4EBDA;position:relative}}
.a{{position:absolute}}.f{{position:absolute;left:0;top:0;width:1920px;height:930px;background-size:1920px 1080px;background-position:0 0}}
.tr{{position:absolute;left:0;right:0;bottom:0;height:150px;background:#15171A;display:flex;gap:6px;padding:18px 0 18px 6px}}
.tr i{{flex:none;width:232px;height:114px;border-radius:10px;background-size:cover;background-position:50% 30%;filter:brightness(.45) saturate(.6)}}.tr i.on{{filter:none;outline:5px solid #F5B82E}}
.pl{{position:absolute;bottom:0;width:8px;height:178px;background:#F5B82E;border-radius:4px;box-shadow:0 0 34px #F5B82E99}}.pl:before{{content:"";position:absolute;left:-14px;top:-6px;border:18px solid transparent;border-top:24px solid #F5B82E}}
.mk{{position:absolute;bottom:118px;width:34px;height:60px;clip-path:polygon(0 0,100% 0,100% 100%,50% 74%,0 100%);background:#F5B82E}}.mk.r{{background:#D63A2F}}
.kart{{position:absolute;background:#F4EBDA;color:#15171A;border-radius:26px;border-left:18px solid #F5B82E;padding:34px 30px 34px 38px;box-shadow:0 26px 70px #0009}}.kart.r{{border-color:#D63A2F}}
.kart{{width:610px;height:390px}}.kart s{{display:block;text-decoration:none;font-size:46px;font-weight:700;line-height:1.15}}.kart b{{display:block;white-space:nowrap;font-size:210px;line-height:1;letter-spacing:-8px}}.r b{{color:#D63A2F}}
.chek{{position:absolute;width:560px;background:#FFFDF7;color:#15171A;padding:44px 46px 70px;top:70px;box-shadow:0 26px 70px #0009;clip-path:polygon(0 0,100% 0,100% calc(100% - 22px),95% 100%,90% calc(100% - 22px),85% 100%,80% calc(100% - 22px),75% 100%,70% calc(100% - 22px),65% 100%,60% calc(100% - 22px),55% 100%,50% calc(100% - 22px),45% 100%,40% calc(100% - 22px),35% 100%,30% calc(100% - 22px),25% 100%,20% calc(100% - 22px),15% 100%,10% calc(100% - 22px),5% 100%,0 calc(100% - 22px))}}
.chek h2{{font-size:50px}}.chek p{{font-size:32px;font-weight:600;border-bottom:3px dashed #c9bfa9;padding:15px 0;color:#444}}.chek b{{font-size:138px;letter-spacing:-5px;line-height:1.15}}"""
th=sorted(glob.glob('/home/claude/sait_long/t*.jpg'))
def track(pos,on,mk,ob=0,extra=''):
    c=[th[(i*4+2+ob)%len(th)] for i in range(8)]
    return f'<div class=tr style="{extra}">'+''.join(f'<i class="{"on" if i==on else ""}" style="background-image:url({b(p)})"></i>' for i,p in enumerate(c))+'</div>'+''.join(f'<div class="mk {k}" style="left:{x}px"></div>' for x,k in mk)+(f'<div class=pl style="left:{pos}px"></div>' if pos is not None else '')
bg=lambda n:f'<div class=f style="background-image:url({b(n)})"></div>'
full=lambda n,s='':f'<div class=a style="inset:0;background:url({b(n)}) 0 0/cover;{s}"></div>'
chek=lambda x,t,p,c='':f'<div class=chek style="left:{x}px"><h2>{t}</h2><p>Novotel Madrid Center</p><p>Двое, 2 ночи</p><p>Бесплатная отмена</p><b style="color:{c or "#15171A"}">{p} €</b></div>'
S={
'1 кусок 1':bg('l92.5.jpg')+'<div class="kart r" style="left:1240px;top:190px"><s>Здесь у меня<br>дороже на</s><b>14 €</b></div>'+track(470,1,[]),
'2 кусок 2':bg('l345.jpg')+'<div class=kart style="left:1240px;top:190px"><s>А здесь<br>дешевле на</s><b>129 €</b></div>'+track(940,3,[(470,'r')],1),
'3 перемотка':f'<div class=a style="left:0;top:0;width:1920px;height:930px;overflow:hidden"><div class=a style="inset:-40px;background:url({b("c17.jpg")}) 50% 0/cover;filter:url(#mb) brightness(.62)"></div><svg width=0 height=0><filter id=mb><feGaussianBlur stdDeviation="46 1"/></filter></svg><div class=a style="left:80px;top:360px;font-size:150px;letter-spacing:-2px;color:#F5B82E;text-shadow:0 6px 40px #000">◀◀</div><div class=a style="left:80px;top:540px;font-size:78px;text-shadow:0 4px 30px #000">В НАЧАЛО</div></div>'+track(190,0,[(470,'r'),(940,''),(1420,'')],2),
'4 разговор':full('c143.jpg')+'<div class=a style="left:90px;top:640px;border-left:14px solid #F5B82E;padding:6px 0 6px 30px;font-size:96px;line-height:1.12;text-shadow:0 3px 26px #000,0 0 6px #000">Моя<br>наценка</div>',
'5 сравнение':f'<div class=a style="inset:0;background:url({b("c17.jpg")}) 0 0/cover;filter:blur(26px) brightness(.35)"></div>'+chek(90,'Booking','461')+chek(1270,'Мой сайт','332','#1E8E4E')+f'<div class=a style="left:690px;top:390px;width:540px;height:600px;border-radius:30px;border:8px solid #F5B82E;background:url({b("c143.jpg")}) 48% 0/1130px"></div><div class=a style="left:660px;top:90px;width:600px;text-align:center;font-size:52px;line-height:1">разница<div style="font-size:190px;color:#F5B82E;letter-spacing:-6px;line-height:1.1">129 €</div></div><div class=a style="left:90px;bottom:120px;width:560px;font-size:44px;font-weight:700">Тот же номер,<br>те же даты</div>',
'6 экран':f'<div class=a style="left:50px;top:90px;width:1330px;height:748px;border-radius:22px;overflow:hidden;box-shadow:0 0 0 6px #F5B82E,0 30px 80px #000"><img src="{b("scr.jpg")}" style="width:1330px;filter:brightness(.42)"></div><div class=a style="left:250px;top:300px;width:1080px;height:400px;border-radius:26px;border:8px solid #F5B82E;box-shadow:0 30px 90px #000;background:url({b("scr.jpg")}) -1180px -1185px/3500px"></div><div class=a style="left:1430px;top:90px;width:440px;height:748px;border-radius:22px;background:url({b("c143.jpg")}) 48% 0/1330px 748px"></div><div class=a style="left:50px;top:888px;border-left:14px solid #F5B82E;padding-left:30px;font-size:66px;line-height:1.15">AC Hotel, без возврата</div>'}
import cv2,numpy as np
with sync_playwright() as p:
    br=p.chromium.launch(executable_path=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+glob.glob('/root/.cache/ms-playwright/chromium-*/chrome-linux*/chrome'))[0]);g=br.new_page(viewport=dict(width=1920,height=1080));im=[]
    for i,(k,h) in enumerate(S.items(),1):
        g.set_content(f'<style>{CSS}</style>{h}');g.wait_for_timeout(250);g.screenshot(path=f'm{i}.jpg',type='jpeg',quality=90);im.append(cv2.resize(cv2.imread(f'm{i}.jpg'),(960,540),interpolation=cv2.INTER_AREA))
    br.close()
pad=lambda x:cv2.copyMakeBorder(x,8,8,8,8,cv2.BORDER_CONSTANT,value=(255,255,255))
cv2.imwrite('list.jpg',np.vstack([np.hstack([pad(im[i]),pad(im[i+1])]) for i in(0,2,4)]),[1,88])
