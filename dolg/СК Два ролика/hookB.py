# копия из «Жизнь в Валенсии 2027/hook» (11.12.2026): скорость кусков из json, шрифты через fc-match
# Проба начала «Б»: крупная плёнка по бокам + перемотка. python3 hookB.py pieces.json out.mp4
import sys,json,subprocess,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=json.load(open(sys.argv[1])); OUT=sys.argv[2]
W,H,FPS=1920,1080,30; SPEED=P.get('speed',1.2)
fm_=lambda st:subprocess.run(['fc-match','-f','%{file}',f'Inter:style={st}'],capture_output=True,text=True).stdout
XB=fm_('Extra Bold') or fm_('Black'); B=fm_('Bold')
MONO=subprocess.run(['fc-match','-f','%{file}','DejaVu Sans Mono:style=Bold'],capture_output=True,text=True).stdout
YEL=(255,196,0); NAVY=(12,18,38)
# ---------- фон
bg=Image.new('RGB',(W,H),(7,8,15)); d=ImageDraw.Draw(bg)
for x in range(0,W,60): d.line([x,0,x,H],fill=(14,16,27))
for y in range(0,H,60): d.line([0,y,W,y],fill=(14,16,27))
BG=np.array(bg,np.float32)[...,::-1].copy()
# ---------- плёнка
SW=380; FW_=int(SW*0.74)//2*2; FH_=int(FW_*9/16); GAP=int(FH_*0.12); PITCH=FH_+GAP
TH=[cv2.imread(p) for p in sorted(glob.glob('th/*.png'))]
def mk_strip(order):
    n=len(order); L=n*PITCH; st=np.zeros((L,SW,3),np.float32); st[:]=(10,12,14)
    for j,k in enumerate(order):
        t=cv2.resize(TH[k%len(TH)],(FW_,FH_),interpolation=cv2.INTER_AREA).astype(np.float32)
        st[j*PITCH+GAP//2:j*PITCH+GAP//2+FH_,(SW-FW_)//2:(SW-FW_)//2+FW_]=t
    hw,hh,stp=int(SW*0.09),int(SW*0.06),int(SW*0.13)
    stp=L//max(1,round(L/stp)); im=Image.new('L',(SW,L),0); dd=ImageDraw.Draw(im)
    for y in range(4,L,stp):
        for x in (int(SW*0.03),SW-int(SW*0.03)-hw): dd.rounded_rectangle([x,y,x+hw,y+hh],4,fill=255)
    m=np.array(im,np.float32)[...,None]/255
    st=st*(1-m)+np.array((205,222,232),np.float32)*m   # кремовые дырочки (BGR)
    st=st*0.92+np.array((60,170,255),np.float32)*0.08  # чуть тёплая плёнка
    return np.vstack([st,st,st])
n=len(TH); STL=mk_strip(list(range(0,n,2))+list(range(1,n,2))); STR=mk_strip(list(range(n-1,-1,-2))+list(range(n-2,-1,-2)))
LL=STL.shape[0]//3
def strips(fr,pos):
    o=int(pos)%LL; fr[:,0:SW]=STL[LL-o:LL-o+H]           # левая вниз
    o2=int(pos)%LL; fr[:,W-SW:W]=STR[LL+o2:LL+o2+H]      # правая вверх
# тень по краю плёнки
edge=np.ones((1,W,1),np.float32)
for i in range(40): a=0.55*(1-i/40); edge[0,SW+i]*=1-a; edge[0,W-SW-1-i]*=1-a
# ---------- карточка
CW=1100; CH=int(CW*9/16)//2*2; CX=(W-CW)//2; CY=(H-CH)//2+34; TY=CY-80
mask=Image.new('L',(CW,CH),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,CW-1,CH-1],22,fill=255); MASK=np.array(mask,np.float32)[...,None]/255
fr_=Image.new('RGBA',(W*2,H),(0,0,0,0)); ImageDraw.Draw(fr_).rounded_rectangle([CX-4,CY-4,CX+CW+3,CY+CH+3],26,outline=YEL+(255,),width=5); FRM=np.array(fr_,np.float32)
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle([CX+10,CY+24,CX+CW+10,CY+CH+24],24,fill=190); SH=np.array(sh.filter(ImageFilter.GaussianBlur(22)),np.float32)[...,None]/255
def layer(fn):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); fn(ImageDraw.Draw(im)); a=np.array(im,np.float32); return a[...,[2,1,0]],a[...,3:]/255
def over(f,L,k=1.0): c,a=L; a=a*k; return f*(1-a)+c*a
f30=ImageFont.truetype(XB,32); fm=ImageFont.truetype(MONO,36); fm2=ImageFont.truetype(MONO,30); fcap=ImageFont.truetype(XB,46)
def top_rec(d,num):
    d.ellipse([CX+2,TY+6,CX+30,TY+34],fill=(232,32,32,255)); d.text((CX+44,TY),'ДАЛЬШЕ В ВИДЕО',font=f30,fill=(255,255,255,255))
    w=d.textlength('ДАЛЬШЕ В ВИДЕО',font=f30); d.text((CX+44+w+26,TY+4),num,font=fm2,fill=YEL+(255,))
def top_ff(d):
    t='▶▶ ×8'; w=d.textlength(t,font=fm); d.text((CX+CW-w,TY),t,font=fm,fill=YEL+(255,))
DOT_OFF=layer(lambda d:d.ellipse([CX+2,TY+6,CX+30,TY+34],fill=(7,8,15,255)))
FF=layer(top_ff)
def cap_layer(txt):
    def fn(d):
        w=d.textlength(txt,font=fcap); x=CX+(CW-w)/2-30; y=CY+CH-112
        d.rounded_rectangle([x,y,x+w+60,y+80],10,fill=NAVY+(238,)); d.rectangle([x,y,x+8,y+80],fill=YEL+(255,)); d.text((x+36,y+12),txt,font=fcap,fill=(255,255,255,255))
    return layer(fn)
TOP=[layer(lambda d,p=p:top_rec(d,p['num'])) for p in P['pieces']]
CAP=[cap_layer(p['cap']) for p in P['pieces']]
# развёртка
sc=np.ones((H,1,1),np.float32); sc[::4]=0.90
def tracking(f,y0,hgt=26):
    y0=int(y0)
    if -hgt<y0<H:
        a,b=max(0,y0),min(H,y0+hgt); band=f[a:b]
        f[a:b]=np.roll(band,18,axis=1)*0.65+255*0.30
    return f
def grade(f):
    f=f.astype(np.float32); m=f.mean(2,keepdims=True); f=m+(f-m)*1.10; return (f-128)*1.03+130
def zoom(f,z):
    M=np.array([[z,0,(1-z)*f.shape[1]/2],[0,z,(1-z)*f.shape[0]*0.45]],np.float32)
    return cv2.warpAffine(f,M,(f.shape[1],f.shape[0]),borderMode=cv2.BORDER_REFLECT)
def reader(path,ss,dur,speed=SPEED,size=(W,H)):
    vf=f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale={size[0]}:{size[1]}"
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{ss:.3f}','-t',f'{dur:.3f}','-i',path,'-vf',vf,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    sz=size[0]*size[1]*3
    while True:
        b=p.stdout.read(sz)
        if len(b)<sz: break
        yield np.frombuffer(b,np.uint8).reshape(size[1],size[0],3)
out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
def put(f): out.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
pos=0.0; g=0; mem=[]; marks=[]
for i,p in enumerate(P['pieces']):
    d=(p['t1']-p['t0'])/SPEED; nfr=int(round(d*FPS)); marks.append(g/FPS)
    for k,f in enumerate(reader(p['clip'],0.0,p['t1']-p['t0']+0.2,size=(CW,CH))):
        if k>=nfr: break
        t=k/FPS; g+=1
        v=2.6+ (14*max(0,1-t/0.35)**2)          # ускорение плёнки на смене
        pos+=v
        z=1.0+0.05*max(0,1-t/0.22)**2+0.03*t/d
        card=zoom(grade(f),z)
        e=min(1,t/0.28); e=1-(1-e)**3; dx=int(round((1-e)*(W-CX)))
        fr=BG.copy(); strips(fr,pos); fr*=edge
        if dx==0: fr=fr*(1-SH*0.9)
        x0=CX+dx; x1=min(W,x0+CW); wv=x1-x0
        if wv>0:
            reg=fr[CY:CY+CH,x0:x1]; fr[CY:CY+CH,x0:x1]=reg*(1-MASK[:,:wv])+card[:,:wv]*MASK[:,:wv]
            fa=np.zeros((H,W,4),np.float32); fa[:,dx:]=FRM[:,:W-dx] if dx>0 else FRM[:,:W]; fr=over(fr,(fa[...,[2,1,0]],fa[...,3:]/255))
        fr=over(fr,TOP[i]); fr=over(fr,FF)
        if int(g/15)%2: fr=over(fr,DOT_OFF)   # мигает точка записи
        if t>=0.28: fr=over(fr,CAP[i],min(1,(t-0.28)/0.12))
        fr=fr*sc
        if t<0.3: fr=tracking(fr,H*(t/0.3)*1.1-30)
        if k%2==0: mem.append(cv2.resize(card,(CW,CH)))
        put(fr)
# ---------- перемотка назад
RW=int(P.get('rewind',1.1)*FPS); marks.append(g/FPS)
fr_rw=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(fr_rw)
seq=mem[::-1]; idx=np.linspace(0,len(seq)-1,RW).astype(int)
fbig=ImageFont.truetype(MONO,64); fsm=ImageFont.truetype(XB,32)
T0=P.get('rw_from',9*60+40)
for k in range(RW):
    t=k/RW; g+=1; pos-=26+30*np.sin(np.pi*t)
    fr=BG.copy(); strips(fr,pos); fr*=edge; fr=fr*(1-SH*0.9)
    card=seq[idx[k]].copy()
    # VHS: дрожание строк, чуть бледнее
    m=card.mean(2,keepdims=True); card=m+(card-m)*0.7
    for yy in range(0,CH,8): card[yy:yy+8]=np.roll(card[yy:yy+8],int(np.random.randint(-10,11)),axis=1)
    fr[CY:CY+CH,CX:CX+CW]=fr[CY:CY+CH,CX:CX+CW]*(1-MASK)+card*MASK
    fr=over(fr,(FRM[:,:W,[2,1,0]],FRM[:,:W,3:]/255))
    sec=int(T0*(1-t)**1.5) if k<RW-4 else 0
    def fn(d,sec=sec):
        d.text((CX+2,TY-6),'◀◀',font=fbig,fill=YEL+(255,)); d.text((CX+120,TY+4),'ПЕРЕМОТКА',font=fsm,fill=(255,255,255,255))
        tc=f'{sec//60:02d}:{sec%60:02d}'; w=d.textlength(tc,font=fbig); d.text((CX+CW-w,TY-6),tc,font=fbig,fill=(255,255,255,255))
    fr=over(fr,layer(fn))
    fr=fr*sc
    for _ in range(2): fr=tracking(fr,np.random.randint(0,H),np.random.randint(10,40))
    if k>=RW-3: fr=fr*(0.35+0.2*(RW-1-k)) + 255*(0.25 if k==RW-2 else 0)
    put(fr)
# ---------- начало ролика (как в лонге: общий кадр)
marks.append(g/FPS)
for k,f in enumerate(reader(P['body'],P['body_t0'],P['body_dur']) if P.get('body_dur',0)>0 else []):
    fr=f.astype(np.float32)
    if k<4: fr=fr*(0.6+0.1*k)
    put(fr)
out.stdin.close(); out.wait()
json.dump(marks,open(OUT+'.marks.json','w')); print('DONE',marks)
