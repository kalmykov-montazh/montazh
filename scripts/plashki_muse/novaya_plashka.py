import json,re,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
P='/home/claude/montazh/scripts/plashki_muse/'; F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
S={x['imya']:x for x in json.load(open(P+'spisok.json'))}
NEW='otel_pervye avto_svoey rodnye reys_otmenili bagazh_vecher vpn_bank shkoly_viza poezda strahovka_vnzh vse_dlya_zhizni zhile'.split()
E=Image.open(P+'png/vse_dlya_zhizni.png').convert('RGB'); HD=E.crop((474,16,1060,114)); BT=E.crop((474,326,1057,383)); BLK=E.getpixel((465,300))
def ft(s,w):
    f=ImageFont.truetype(F,s); f.set_variation_by_axes([w]); return f
# фото: у плашек в рамке — координаты рамки, у плашек во всю ширину — откуда резать правую часть (x0)
FULL={'oteli':740,'arenda_avto':650,'esim':620,'transfer':580,'strahovka_poezdka':600,'ekskursii':690,'paromy':655,'polet':632,'pereezd':600,'strahovka':590,'gid_valensiya':672,'dubai':655}
def box(n):
    a=np.array(Image.open(P+f'png/{n}.png').convert('RGB')).astype(int); H,W=a.shape[:2]; w=(a.min(2)>205); L=[x for x in range(8,W-8) if w[int(H*.2):int(H*.8),x].mean()>.93]
    g=[]; 
    for x in L:
        if g and x-g[-1][1]<=2: g[-1][1]=x
        else: g.append([x,x])
    g=[q for q in g if q[1]-q[0]<16]
    best=max(((p,q) for p in g for q in g if 230<q[0]-p[1]<560),key=lambda z:z[1][0]-z[0][1],default=None)
    if not best: return None
    x0,x1=best[0][1]+1,best[1][0]-1; mid=slice(x0+40,x1-40); R=[y for y in range(4,H-4) if w[y,mid].mean()>.93]
    t=[y for y in R if y<H*.3]; b=[y for y in R if y>H*.7]
    return (x0+3,(max(t) if t else 20)+4,x1-3,(min(b) if b else H-20)-4)
def foto(n):
    im=Image.open(P+f'png/{n}.png').convert('RGB'); W,H=im.size
    if n in FULL: x0=FULL[n]; b=(x0,8,min(W-8,x0+int((H-16)*430/368)),H-8); side='R'
    else:
        b=box(n)
        if not b: print('НЕТ РАМКИ',n); return None
        side='L' if b[0]<300 else 'R'
    c=im.crop(b); w,h=c.size; t=430/368
    if w/h>t: k=int(h*t); x=(w-k)//2; c=c.crop((x,0,x+k,h))
    else: k=int(w/t); y=(h-k)//2; c=c.crop((0,y,w,y+k))
    return c.resize((430,368),Image.LANCZOS),side,b
def wrap(d,t,f,w):
    out=[]; cur=''; t=re.sub(r'(^| )(в|и|на|по|с|из|на|до|для) ',lambda m:m.group(1)+m.group(2)+chr(160),t)
    for q in t.split(' '):
        z=(cur+' '+q).strip()
        if d.textlength(z,font=f)<=w: cur=z
        else: out.append(cur); cur=q
    out.append(cur); return out
def fit(d,t,s,wg,w,nl):
    while True:
        f=ft(s,wg); l=wrap(d,t,f,w)
        if len(l)<=nl and max(d.textlength(x,font=f) for x in l)<=w: return f,s,l
        s-=1
TX={'oteli':[('Ищете отель?',40,700,1),('По всему миру',64,900,1),('Много предложений дешевле Booking',36,700,2)],'strahovka':[('Нужна медстраховка?',44,700,1),('Страховки на выбор',64,900,2)],'avto':[('Машина на своих номерах?',42,700,1),('Растаможка под ключ',66,900,2)],
'perevod':[('Перевод денег в Испанию',64,900,2),('Из вашей страны, с документами',42,700,1)],'perevod_ua':[('Перевод денег из Украины',64,900,2),('С документами для банка',44,700,1)]}
def make(n):
    s=S[n]; r=foto(n)
    if not r: return
    ph,side,b=r; H=410; k=2; o=Image.new('RGBA',(1080*k,H*k),(0,0,0,0)); d=ImageDraw.Draw(o); d.rounded_rectangle((k,k,1079*k-1,409*k-1),34*k,fill=BLK+(255,),outline=(203,158,60,255),width=4*k); o=o.resize((1080,H),Image.LANCZOS)
    fx=22 if side=='L' else 628; tx=478 if side=='L' else 26
    m=Image.new('L',(860,736),0); ImageDraw.Draw(m).rounded_rectangle((0,0,859,735),40,fill=255); m=m.resize((430,368),Image.LANCZOS); o.paste(ph,(fx,21),m)
    e=Image.new('RGBA',(860,736),(0,0,0,0)); ImageDraw.Draw(e).rounded_rectangle((1,1,858,734),40,outline=(222,196,150,255),width=3); e=e.resize((430,368),Image.LANCZOS); o.alpha_composite(e,(fx,21))
    o.paste(HD,(tx-4,16)); o.paste(BT,(tx-4,326))
    d=ImageDraw.Draw(o); q,v=s['krupno'],s['vtoraya']
    bl=TX.get(n) or ([(q,42,700,1),(v,66,900,2)] if q.endswith('?') else [(q,68,900,2),(v,44,700,1)])
    Z=[]
    for t,sz,wg,nl in bl:
        f,sz,l=fit(d,t,sz,wg,574,nl); Z+=[(x,f,sz) for x in l]
    tot=sum(z*1.04 for _,_,z in Z); sc=1
    free=206; g=min(14,(free-tot)/max(1,len(Z))) ; y=118+max(0,(free-tot-g*(len(Z)-1))/2)
    for x,f,z in Z: d.text((tx,y+z*.5),x,font=f,fill='white',anchor='lm'); y+=z*1.04+g
    o.save(f'/tmp/npl/{n}.png'); return b,round(tot)
ns=[n for n in S if n not in NEW]
for n in ns: print(n,make(n))
o=Image.new('RGB',(2200,1290*3//2),'gray'); d=ImageDraw.Draw(o)
import os
for i,n in enumerate(ns+['vse_dlya_zhizni','zhile']):
    p=f'/tmp/npl/{n}.png' if n not in NEW else P+f'png/{n}.png'
    if os.path.exists(p): q=Image.open(p).convert('RGBA'); q.thumbnail((430,180)); o.paste(q,((i%5)*440+4,(i//5)*215+18),q)
    d.text(((i%5)*440+4,(i//5)*215+4),n,fill='yellow')
o.save('npl.png')
# ---- КРУПНАЯ ВЕРСИЯ НА ВЕСЬ ЭКРАН для концовки, где есть только голос: то же фото, KG, тексты и жёлтая кнопка
def big(n):
    if n in NEW:
        im=Image.open(P+f'png/{n}.png').convert('RGB'); W,H=im.size; a=np.array(im).astype(int)
        b={'L':(26,24,447,H-26),'R':(634,24,W-26,H-26)}[SIDE[n]]; c=im.crop(b)
    else: c=foto(n)[0]
    tw,th=1000,700; w,h=c.size; t=tw/th
    if w/h>t: k=int(h*t); c=c.crop(((w-k)//2,0,(w-k)//2+k,h))
    else: k=int(w/t); y=int((h-k)*.45); c=c.crop((0,y,w,y+k))
    c=c.resize((tw,th),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,90,2))
    o=Image.new('RGBA',(2160,3200),(0,0,0,0)); d=ImageDraw.Draw(o); d.rounded_rectangle((2,2,2157,3197),110,fill=BLK+(255,),outline=(203,158,60,255),width=12); o=o.resize((1080,1600),Image.LANCZOS)
    m=Image.new('L',(2000,1400),0); ImageDraw.Draw(m).rounded_rectangle((0,0,1999,1399),80,fill=255); o.paste(c,(40,40),m.resize((1000,700),Image.LANCZOS))
    e=Image.new('RGBA',(2000,1400),(0,0,0,0)); ImageDraw.Draw(e).rounded_rectangle((1,1,1998,1398),80,outline=(222,196,150,255),width=6); o.alpha_composite(e.resize((1000,700),Image.LANCZOS),(40,40))
    z=960/HD.width; hd=HD.resize((960,int(HD.height*z)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,90,2)); o.paste(hd,(60,775))
    d=ImageDraw.Draw(o); by=1410; d.rounded_rectangle((60,by,1020,by+120),30,fill=(255,210,25,255)); f=ft(49,800); d.text((540,by+60),'На моём сайте, ссылка в профиле',font=f,fill=(8,8,8),anchor='mm')
    s=S[n]; q,v=s['krupno'],s['vtoraya']; bl=TX.get(n) or ([(q,42,700,1),(v,66,900,2)] if q.endswith('?') else [(q,68,900,2),(v,44,700,1)]); Z=[]
    for t_,sz,wg,nl in bl:
        f,sz,l=fit(d,t_,int(sz*1.72),wg,955,nl); Z+=[(x,f,sz) for x in l]
    tot=sum(z_*1.05 for *_,z_ in Z); g=min(24,(425-tot)/max(1,len(Z))); y=955+max(0,(425-tot-g*(len(Z)-1))/2)
    for x,f,z_ in Z: d.text((62,y+z_*.5),x,font=f,fill='white',anchor='lm'); y+=z_*1.05+g
    o.save(f'/tmp/npv/{n}.png')
SIDE=dict(otel_pervye='R',avto_svoey='L',rodnye='R',reys_otmenili='L',bagazh_vecher='R',vpn_bank='L',shkoly_viza='L',poezda='R',strahovka_vnzh='L',vse_dlya_zhizni='L',zhile='R')
for n in S: big(n)
o=Image.new('RGB',(12*200,4*300),'gray')
for i,n in enumerate(S): q=Image.open(f'/tmp/npv/{n}.png'); q.thumbnail((190,290)); o.paste(q,((i%12)*200+5,(i//12)*300+5),q)
o.save('npv.png')
