import subprocess,cv2,numpy as np,os,sys
from PIL import Image,ImageDraw,ImageFont
SRC="/mnt/user-data/uploads/Монтаж!/Брокер/Сырые/Шортсы/20261212_220256.mp4"
FT="/home/claude/montazh/fonts/montserrat-800.ttf"
W,H=1080,1920
def run(*a): subprocess.run(["ffmpeg","-v","error","-y",*map(str,a)],check=True)
# имя: начало, длина, увеличение, сдвиг x (0 лево..1 право), сдвиг y
C={"a":(0,4.9,1,0,0),"b":(2.1,2.1,1,0,0),"c":(6.0,4.6,1,0,0),"d":(24.3,5.6,1,0,0),
"e":(30.2,2.4,1,0,0),"f":(35.4,4.6,1.18,1,.35)}
K=[(2.0,84,150),(2.2,102,148),(2.4,88,148),(2.6,67,157),(2.8,43,165),(3.0,18,170),(3.2,14,177),(3.4,8,176),(3.8,1,163),(3.95,-10,163)]
for n,(s,d,z,x,y) in C.items():
    out=n+".mp4"
    if os.path.exists(out): continue
    cw,ch=int(2160/z)//2*2,int(3840/z)//2*2
    vf=f"crop={cw}:{ch}:{int((2160-cw)*x)}:{int((3840-ch)*y)},scale=1080:1920:flags=area,fps=30,format=yuv420p"
    run("-ss",s,"-t",d,"-i",SRC,"-an","-vf",vf,"-c:v","libx264","-preset","veryfast","-crf",12,"_"+out if n in "ab" else out)
    if n in "ab":   # размыть лицо прохожего
        cap=cv2.VideoCapture("_"+out)
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","12","-pix_fmt","yuv420p","-colorspace","bt709","-vf","scale=out_color_matrix=bt709",out],stdin=subprocess.PIPE)
        i=0
        while True:
            ok,f=cap.read()
            if not ok: break
            t=s+i/30;i+=1
            if 2.12<=t<=3.95:
                cx=int(np.interp(t,[k[0] for k in K],[k[1] for k in K])*3.673)+27;cy=int(np.interp(t,[k[0] for k in K],[k[2] for k in K])*3.673)+18
                r=92;x0,x1,y0,y1=max(0,cx-125),min(W,cx+125),cy-145,cy+145
                if x1>x0:
                    roi=f[y0:y1,x0:x1]; sm=cv2.resize(roi,(max(1,(x1-x0)//4),72),interpolation=cv2.INTER_AREA)
                    bl=cv2.resize(cv2.GaussianBlur(sm,(0,0),6),(x1-x0,y1-y0))
                    m=np.zeros(roi.shape[:2],np.uint8);cv2.ellipse(m,(cx-x0,cy-y0),(r,114),0,0,360,255,-1);m=cv2.GaussianBlur(m,(0,0),7)[...,None].astype(np.float32)/255
                    f[y0:y1,x0:x1]=(roi*(1-m)+bl*m).astype(np.uint8)
            p.stdin.write(cv2.cvtColor(f,cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close();p.wait()
def png(name,blocks):
    im=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    for lines,y,size,kind in blocks:
        f=ImageFont.truetype(FT,size);lh=int(size*1.62)
        for l in lines:
            w=d.textlength(l,font=f);px=int(size*.46);x=(W-w)/2
            assert w+2*px<W-60,(l,w)
            d.rectangle([x-px,y,x+w+px,y+lh],fill=(255,212,0,255) if kind=="y" else (15,15,18,225))
            d.text((W/2,y+lh/2),l,font=f,anchor="mm",fill=(15,15,18) if kind=="y" else (255,255,255));y+=lh
    im.save(name)
