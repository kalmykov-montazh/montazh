# syrye_27_12.py — «сырые» для двух роликов, где одной записи с лицом нет (27.12.2026). Запускается на роботе из syrye_27_12.sh
# gib: интервью вдвоём, 4K HLG: камера на того, кто говорит (голос + рот + текст), общий план на перебивках. evak: голос из TikTok 20.08.2025, картинка — свои клипы 18–19.08.2025
import subprocess,cv2,numpy as np,sys
W,H=1080,1920
def pisat(out,a): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest',out],stdin=subprocess.PIPE)
def chitat(f,ss=0,d=None,vf='',w=W,h=H): return subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',f,'-vf',vf+f'fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
def kadr(p,w=W,h=H):
    b=p.stdout.read(w*h*3); return np.frombuffer(b,np.uint8).reshape(h,w,3) if len(b)==w*h*3 else None
def okno(fr,cx,hy,w,k):  # вырезать окно шириной w вокруг головы (cx,hy), голова на 45% высоты
    h=w*H/W; s=W/w; M=np.float32([[s,0,-s*(cx-w/2)],[0,s,-s*(hy-.45*h)]]); return cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
if sys.argv[1]=='gib':
    PL=[(0,'W'),(4.4,'L'),(12.4,'W'),(21.2,'L'),(24.66,'R'),(29.65,'L'),(33.2,'W'),(38.2,'L2'),(43.6,'W'),(50,'L'),(57,'W'),(65.35,'R'),(67.45,'L'),(73.3,'W'),(99,'')]
    C={'L':(262,807,460),'L2':(262,807,390),'R':(795,841,460),'W':(540,824,900)}  # в точках кадра 1080x1920
    p=chitat('k/sk.mp4',vf='zscale=t=linear:npl=250,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=2,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=gamma=1.42:contrast=1.08:saturation=1.05,',w=2160,h=3840); o=pisat('gib.mp4','k/sk.mp4'); i=0
    while 1:
        f=kadr(p,2160,3840)
        if f is None: break
        t=i/30; j=max(q for q,x in enumerate(PL) if x[0]<=t+.001); k=PL[j][1]; cx,hy,w=C[k]; d=min(PL[j+1][0],77.3)-PL[j][0]; z=1+(.05 if k=='W' else .08)*(t-PL[j][0])/d
        o.stdin.write(okno(f,cx*2,hy*2,w*2/z,k).tobytes()); i+=1
    o.stdin.close(); o.wait(); print('gib',i)
else:
    A='20250818_160751'; B='20250818_161540'; N='20250818_163542'; U='20250818_164543'; Z='20250819_000747'
    PL=[(0,B,0,1,1),(11.6,A,.4,1,1.06),(23.0,A,12,1,1.05),(33.9,B,18.6,1,1.05),(39.5,N,0,1,1.04),(45.7,A,18.2,1,1.05),(47.7,U,0,1,1.04),(53.2,U,5.6,1,1.04),(59.5,U,9.0,1.5,1.62),(63.2,U,9.0,1.9,2.0),(65.2,Z,3.2,1,1.05),(80,'',0,1,1)]
    o=pisat('evak.mp4','k/tt.mp4'); i=0
    for (t0,f,ss,z0,z1),nx in zip(PL,PL[1:]):
        n=round(nx[0]*30)-round(t0*30); p=chitat(f'k/{f}.mp4',ss,vf=''); last=None
        for q in range(n):
            g=kadr(p); last=g if g is not None else last; z=z0+(z1-z0)*q/n; cx,cy=(W*.62,H*.42) if z0>1.3 else (W/2,H*.5)
            o.stdin.write(cv2.warpAffine(last,np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).tobytes()); i+=1
        p.kill()
    o.stdin.close(); o.wait(); print('evak',i)
    for n,(f,ss) in {'evak1':(A,6),'evak2':(A,20),'evak3':(B,20)}.items(): subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',f'k/{f}.mp4','-frames:v','1','-vf','scale=1080:1920','bank/'+n+'.png'],check=True)
