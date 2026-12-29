# ЗАМЕНА ЧИСЛА НА ПЛАШКЕ В ГОТОВОМ РОЛИКЕ без пересборки (29.12.2026): слова, резы, субтитры и звук не трогаем.
# python3 zamena_plashki.py <вход.mp4> <выход.mp4> '<задание.json>' [--kuski <номер первого кадра>]   (--kuski: проба на вырезанном куске без звука)
# Задание — список. Кадры считать от начала ролика, 30 в секунду.
#  вид "raznost" (нарезки, vid_lico.py): {"vid":"raznost","s":1092.69,"po":1164.75,"staraya":[число,подпись,фото],"novaya":[…]} — старая плашка вычитается, новая ставится с тем же движением
#  вид "fon" (обычные шортсы, старая плашка без фото): {"vid":"fon","do":1563,"s":1564,"po":1670,"posle":1674,"novaya":[…]} — do и posle чистые кадры стены до и после плашки, под плашкой только ровная стена!
import sys,json,subprocess,os,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cifry
otskok=lambda t:1+2.4*(min(1,max(0,t/.34))-1)**3+1.4*(min(1,max(0,t/.34))-1)**2
ez=lambda x:min(1,max(0,x))   # как в vid_lico.py
def blit(fr,img,a,x,y):
    h,w=a.shape;X0,Y0=max(0,x),max(0,y);X1,Y1=min(fr.shape[1],x+w),min(fr.shape[0],y+h)
    if X1<=X0 or Y1<=Y0:return
    q=a[Y0-y:Y1-y,X0-x:X1-x,None];fr[Y0:Y1,X0:X1]=fr[Y0:Y1,X0:X1]*(1-q)+img[Y0-y:Y1-y,X0-x:X1-x]*q
def plashka(fr,im,x,y,al,dx,sc):
    h,w=im.shape[:2];B=cv2.BORDER_CONSTANT;m=cv2.copyMakeBorder(im[:,:,3],50,50,50,50,B);s=cv2.GaussianBlur(m,(0,0),18)
    for img,a,oy in((np.zeros(m.shape+(3,),np.uint8),(s*.62).astype(np.uint8),16),(cv2.copyMakeBorder(im[:,:,:3],50,50,50,50,B),m,0)):
        if sc!=1:img=cv2.resize(img,None,fx=sc,fy=sc);a=cv2.resize(a,None,fx=sc,fy=sc)
        blit(fr,img.astype(np.float32),a.astype(np.float32)/255*al,int(x+w/2-img.shape[1]/2+dx),int(y+h/2-img.shape[0]/2+oy))
def dvizh(s,ost):
    o=otskok(s);return min(1,s/.14)*ez(ost/.18),(1-o)*150,.86+.14*o
def kadr(f,n,z,ch):
    s=(n-z['s'])/30;ost=(z['po']-n)/30;al,dx,sc=dvizh(s,ost)
    if z['vid']=='raznost':
        if not(s>=0 and ost>0):return f
        R=[]
        for k in('staraya','novaya'):
            t=z[k];q=np.zeros(f.shape,np.float32)+128;plashka(q,cifry.shorts(t[0],t[1],False,t[2],.5,sec=s,W=1000,H=400),40,205,al,dx,sc);R.append(q)
        d=R[1]-R[0];return np.clip(f+d,0,255).astype(np.uint8)
    if not z['do']<n<z['posle']:return f
    a,b=ch;k=(n-z['do'])/(z['posle']-z['do']);v=f.astype(np.float32);N=a.shape[0];g=np.clip((N-np.arange(N))/50,0,1)[:,None,None]
    v[:N]=v[:N]*(1-g)+(a*(1-k)+b*k)*g
    if s>=0 and ost>0:
        t=z['novaya'];plashka(v,cifry.shorts(t[0],t[1],False,t[2],.5,sec=s),64,50,al,dx,sc)
        M=Z(a);v[:N]=v[:N]*(1-M)+a*M   # знак KG остаётся сверху
    return np.clip(v,0,255).astype(np.uint8)
_M={}
def Z(a):                          # маска знака KG по чистому кадру: тёмный квадрат справа вверху вместе с золотой рамкой
    if id(a) not in _M:
        t=a[:200,900:1080];d=(t.max(2)<60).astype(np.uint8);ys,xs=np.where(d>0);x0,x1,y0,y1=[int(np.percentile(q,p)) for q,p in((xs,.5),(xs,99.5),(ys,.5),(ys,99.5))]
        from PIL import Image,ImageDraw
        i=Image.new('L',(1080*4,a.shape[0]*4),0);ImageDraw.Draw(i).rounded_rectangle(((900+x0-5)*4,(y0-5)*4,(900+x1+6)*4,(y1+6)*4),24*4,fill=255);_M[id(a)]=np.array(i.resize((1080,a.shape[0]),Image.LANCZOS)).astype(np.float32)[...,None]/255
        print('знак',900+x0,y0,900+x1,y1)
    return _M[id(a)]
if __name__=='__main__':
    vh,vy,J=sys.argv[1],sys.argv[2],json.loads(open(sys.argv[3]).read());kus='--kuski' in sys.argv
    N0=0
    if kus:N0=int(sys.argv[sys.argv.index('--kuski')+1])
    W,H=1080,1920;VERH=500;ch={}
    def chit():
        p=subprocess.Popen(['ffmpeg','-v','error','-i',vh,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);n=N0
        while 1:
            b=p.stdout.read(W*H*3)
            if len(b)<W*H*3:break
            yield n,np.frombuffer(b,np.uint8).reshape(H,W,3);n+=1
        p.wait()
    nado={z[k] for z in J if z['vid']=='fon' for k in('do','posle')}
    if nado:
        L={}
        for n,f in chit():
            for q in nado:
                if abs(n-q)<=2 and((n<=q) if q in[z.get('do') for z in J] else (n>=q)):L.setdefault(q,[]).append(f[:VERH].astype(np.float32))
        ch={q:np.mean(v,0) for q,v in L.items()}
    zv=[] if kus else ['-i',vh,'-map','0:v','-map','1:a','-c:a','copy']
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-']+zv+['-c:v','libx264','-preset','medium','-crf','16','-maxrate','14000k','-bufsize','28000k','-pix_fmt','yuv420p','-map_metadata','-1','-movflags','+faststart',vy],stdin=subprocess.PIPE);n=0
    for n,f in chit():
        for z in J:f=kadr(f,n,z,(ch.get(z.get('do')),ch.get(z.get('posle'))))
        e.stdin.write(f.tobytes())
    e.stdin.close();assert e.wait()==0;print('готово, кадров',n+1-N0)
