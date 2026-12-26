# рисует все накладки один раз: прозрачные PNG -> sloi.pkl (обрезанные, с умноженной прозрачностью)
import glob,pickle,cv2,numpy as np,base64,sys
sys.argv=['x'];src=open('/home/claude/okl/mak.py').read().split('S={')[0].replace('background:#15171A;font-family','font-family',1)
exec(src)
import kartochki as K
CSS+=""".kart b{font-variant-numeric:tabular-nums}.chek{overflow:visible}.chek .row{display:flex;justify-content:space-between;font-size:40px;font-weight:700;padding:22px 0;border-bottom:3px dashed #c9bfa9}"""
P={}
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
pickle.dump(D,open('sloi.pkl','wb'));print(len(D))
