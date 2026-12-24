# рисует все накладки один раз: прозрачные PNG -> sloi.pkl (обрезанные, с умноженной прозрачностью)
import glob,pickle,cv2,numpy as np,base64,sys
sys.argv=['x'];src=open('/home/claude/mak/mak.py').read().split('S={')[0].replace('background:#15171A;font-family','font-family',1)
exec(src)
import kartochki as K
CSS+=""".kart b{font-variant-numeric:tabular-nums}.chek{overflow:visible}.chek .row{display:flex;justify-content:space-between;font-size:40px;font-weight:700;padding:22px 0;border-bottom:3px dashed #c9bfa9}"""
P={}
def kart(x,n):
    lab,num,_,sz,c=x;return f'<div class="kart {c}" style="left:1240px;top:190px"><s>{lab}</s><b style="font-size:{sz}px;letter-spacing:{-sz*.035:.0f}px;margin-top:{(210-sz)*.35:.0f}px">{num.replace("{}",str(n))}</b></div>'
def steps(m):
    N=1 if m<2 else min(12,max(3,m));return sorted({round(m*(i+1)/N) for i in range(N)}) if m else [0]
allk=[(('b',i),k[3:]) for i,k in enumerate(K.K) if k[0]=='k']+[(('h',i,j),h[2:]) for i,v in enumerate(K.HK) for j,h in enumerate(v)]
for key,x in allk:
    ss=steps(x[2])
    if x[2] in(2,3):ss=list(range(1,x[2]+1))
    for j,n in enumerate(ss):P[key+('n',j)]=kart(x,n)
for i,k in enumerate(K.K):
    if k[0]=='t':P['b',i]=f'<div class=a style="left:90px;top:640px;border-left:14px solid #F5B82E;padding:6px 0 6px 30px;font-size:96px;line-height:1.12;text-shadow:0 3px 26px #000,0 0 6px #000">{k[3]}</div>'
rows=['<div class=row><span>Цена поставщика</span><span>1000 €</span></div>','<div class=row><span>Моя наценка 5%</span><span>+ 50 €</span></div>']
def ch(n):
    h=lambda i:'' if n>i else 'visibility:hidden'
    return f'<div class=chek style="left:1240px;top:130px;width:610px"><h2>Номер в отеле</h2>'+''.join(f'<div style="{h(i)}">{r}</div>' for i,r in enumerate(rows))+f'<div style="{h(2)}"><div style="font-size:34px;font-weight:700;color:#444;margin-top:22px">Вы видите на сайте</div><b style="font-size:128px;white-space:nowrap">1050 €</b></div></div>'
for n in(1,2,3):P['ch',n]=ch(n)
ck=lambda x,t,a,p,c='#15171A':f'<div class=chek style="left:{x}px"><h2>{t}</h2><p>Номер за 1000 €</p><p>{a}</p><b style="color:{c}">{p} €</b></div>'
P['sr1']=ck(90,'Booking','Берёт с отеля около 15%','150');P['sr2']=ck(1270,'Мой сайт','Моя наценка 5%','50')
P['srr']='<div class=a style="left:690px;top:330px;width:540px;height:660px;border-radius:30px;border:8px solid #F5B82E"></div><div class=a style="left:660px;top:110px;width:600px;text-align:center;font-size:60px;line-height:1.2;text-shadow:0 3px 20px #000">Кто сколько<br>зарабатывает</div>'
P['scf']='<div class=a style="left:50px;top:90px;width:1330px;height:748px;border-radius:22px;box-shadow:0 0 0 6px #F5B82E"></div><div class=a style="left:50px;top:888px;border-left:14px solid #F5B82E;padding-left:30px;font-size:66px;line-height:1.15">Отель в Мадриде на моём сайте</div>'
P['lens']=f'<div class=a style="left:230px;top:330px;width:1080px;height:320px;border-radius:26px;border:8px solid #F5B82E;box-shadow:0 30px 90px #000;background:url(data:image/png;base64,{base64.b64encode(open("scr.png","rb").read()).decode()}) -1116px -1076px/3260px"></div>'
for i in range(8):P['tr',i]=track(None,i,[])
P['pl']='<div class=pl style="left:940px"></div>';P['mk']='<div class=mk style="left:940px"></div>';P['mkr']='<div class="mk r" style="left:940px"></div>'
P['naz']='<div class=a style="left:80px;top:360px;font-size:150px;letter-spacing:-2px;color:#F5B82E;text-shadow:0 6px 40px #000">◀◀</div><div class=a style="left:80px;top:540px;font-size:78px;text-shadow:0 4px 30px #000">В НАЧАЛО</div>'
D={}
with sync_playwright() as p:
    br=p.chromium.launch(executable_path=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+glob.glob('/root/.cache/ms-playwright/chromium-*/chrome-linux*/chrome'))[0]);g=br.new_page(viewport=dict(width=1920,height=1080))
    for k,h in P.items():
        g.set_content(f'<style>{CSS}</style>{h}');g.wait_for_timeout(120 if len(D) else 500)
        im=cv2.imdecode(np.frombuffer(g.screenshot(type='png',omit_background=True),np.uint8),-1)
        a=im[...,3];ys,xs=np.flatnonzero(a.max(1)>2),np.flatnonzero(a.max(0)>2);y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1
        im=im[y0:y1,x0:x1];D[k]=(x0,y0,(im[...,:3].astype(np.uint16)*im[...,3:]//255).astype(np.uint8),im[...,3].copy())
    br.close()
pickle.dump(D,open('sloi.pkl','wb'));print(len(D),{k:v[:2]+v[2].shape for k,v in list(D.items())[-14:]})
