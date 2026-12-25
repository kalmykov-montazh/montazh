# приводит в порядок комнату: обрезка уже сделана, фон темнее, теплее и мягче, человек как есть
import cv2,numpy as np,sys,subprocess
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
import mediapipe as mp
cv2.setNumThreads(1)
M='/home/claude/montazh/scripts/narezka_longa/selfie_segmentation.tflite'
seg=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=P.BaseOptions(model_asset_path=M),output_confidence_masks=True))
a,b,out,SRCF=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3],sys.argv[4]
c=cv2.VideoCapture(SRCF);c.set(cv2.CAP_PROP_POS_FRAMES,int(a*30));W,H=1388,778;w,h=W//2,H//2
yy,xx=np.mgrid[0:h,0:w].astype(np.float32);g=np.exp(-(((xx-w*.80)/(w*.30))**2+((yy-h*.30)/(h*.42))**2))[...,None]*np.float32([4,26,48])
el=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7));pm=None
ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p {out}'.split(),stdin=subprocess.PIPE)
lut=np.clip((np.arange(256)-128)*1.06+130,0,255)
for n in range(int((b-a)*30)):
    k,im=c.read()
    if not k:break
    s=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(s,cv2.COLOR_BGR2RGB)))
    m=cv2.resize(r.confidence_masks[-1].numpy_view().squeeze().astype(np.float32),(w,h))
    m=cv2.ximgproc.guidedFilter(s,m,8,65.)
    if pm is not None:                      # меньше дрожания края, быстрые руки не тянутся
        d=np.abs(m-pm);k2=np.clip(.35+d*2.2,0,1);m=pm+(m-pm)*k2
    pm=m;m=np.clip((m-.35)/.55,0,1)
    q=1-cv2.dilate(m,el);qb=cv2.blur(cv2.blur(q,(13,13)),(13,13))[...,None]
    bg=cv2.blur(cv2.blur(s.astype(np.float32)*q[...,None],(13,13)),(13,13))/(qb+1e-3);bg=np.where(qb>.12,bg,cv2.blur(s,(41,41)))
    bg=bg*np.float32([.66,.75,.82])+g
    bg=cv2.resize(np.clip(bg,0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_LINEAR)
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
    f=cv2.LUT(im,np.stack([np.clip(lut*z,0,255) for z in(.97,1.,1.03)],-1).astype(np.uint8)[None])
    o=cv2.blendLinear(f,bg,m,1-m)
    ff.stdin.write(o.tobytes())
ff.stdin.close();ff.wait();print('готово',out,n+1)
